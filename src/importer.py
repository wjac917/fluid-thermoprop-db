# -*- coding: utf-8 -*-
"""
数据导入模块 (Importer Module)

从 CSV 模板文件导入数据到 PostgreSQL 数据库。
支持：
- 文献元数据 (literature_entry_template.csv)
- 实验系列 (series_template.csv)
- 状态点 (state_point_template.csv)
- 数据点 (data_point_template.csv)
- PVT 数据 (pvt_template.csv)

用法示例：
    python importer.py templates/sample_literature.csv
    python importer.py --all  # 导入目录下所有模板
"""

import os
import sys
import csv
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

from database import get_db, init_schema, seed_property_definitions
from unit_converter import UnitConverter, convert_to_si
from validator import Validator, ValidationResult


class Importer:
    """数据导入器"""

    def __init__(self, dry_run: bool = False, verbose: bool = False):
        self.db = get_db()
        self.dry_run = dry_run
        self.verbose = verbose
        self.curator = 'system'
        self._id_cache: Dict[str, int] = {}  # 缓存已插入记录的 ID

    def log(self, msg: str):
        if self.verbose:
            print(f"  {msg}")

    # ==================== 文献导入 ====================

    def import_literature(self, csv_path: str) -> int:
        """导入文献元数据，返回 reference_id"""
        self.log(f"\n导入文献: {csv_path}")

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if not rows:
            print("  ⚠️  文件为空")
            return None

        # 校验
        for i, row in enumerate(rows, 1):
            vr = Validator.validate_literature_entry(row, i)
            if vr.errors:
                print(f"  ❌ Row {i} 校验失败:")
                for e in vr.errors:
                    print(f"    - {e.field}: {e.message}")
                continue

        # 插入
        row = rows[0]
        if self.dry_run:
            print(f"  [DRY RUN] 将插入文献: {row.get('title','')[:50]}")
            return 999

        # 检查是否已存在
        doi = row.get('doi', '').strip()
        if doi:
            existing = self.db.fetch_one(
                "SELECT id FROM reference WHERE doi = %s", (doi,))
            if existing:
                print(f"  ⚠️  DOI 已存在，reference_id = {existing[0]}")
                return existing[0]

        query = """
            INSERT INTO reference (
                doi, title, authors, journal, year, volume, issue, pages,
                document_type, pdf_path, is_extracted, notes,
                created_at, updated_at
            ) VALUES (
                %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
            ) RETURNING id
        """
        params = (
            row.get('doi') or None,
            row['title'],
            row.get('authors'),
            row.get('journal'),
            int(row['year']) if row.get('year') else None,
            row.get('volume'),
            row.get('issue'),
            row.get('pages'),
            row.get('document_type') or 'experimental',
            row.get('pdf_path'),
            row.get('is_extracted', 'false').lower() == 'true',
            row.get('notes'),
            datetime.now(),
            None,
        )

        ref_id = self.db.fetch_one(query, params)[0]
        self._id_cache[f'ref:{csv_path}'] = ref_id
        print(f"  ✅ 文献已插入，reference_id = {ref_id}")
        return ref_id

    # ==================== 物质导入 ====================

    def import_substance(self, data: Dict[str, Any]) -> int:
        """导入或获取物质 ID"""
        standard_name = data.get('standard_name', '').strip()
        if not standard_name:
            raise ValueError("standard_name 不能为空")

        # 查找是否存在
        existing = self.db.fetch_one(
            "SELECT id FROM substance WHERE standard_name = %s",
            (standard_name,))
        if existing:
            return existing[0]

        query = """
            INSERT INTO substance (
                standard_name, aliases, cas, formula, inchi_key,
                smiles, category, molecular_weight, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            standard_name,
            data.get('aliases'),
            data.get('cas'),
            data.get('formula'),
            data.get('inchi_key'),
            data.get('smiles'),
            data.get('category'),
            float(data['molecular_weight']) if data.get('molecular_weight') else None,
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== 体系导入 ====================

    def import_system(self, data: Dict[str, Any], primary_substance_id: int) -> int:
        """导入体系定义"""
        query = """
            INSERT INTO system_definition (
                system_name, system_type, primary_substance_id,
                composition_description, composition_json,
                nominal_mole_fraction, measured_mole_fraction,
                is_azeotropic, notes, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        # 处理 JSON 字段
        comp_json = data.get('composition_json')
        if isinstance(comp_json, str):
            comp_json = json.loads(comp_json) if comp_json else None

        nom_json = data.get('nominal_mole_fraction')
        if isinstance(nom_json, str):
            nom_json = json.loads(nom_json) if nom_json else None

        params = (
            data.get('system_name'),
            data.get('system_type', 'pure'),
            primary_substance_id,
            data.get('composition_description'),
            json.dumps(comp_json) if comp_json else None,
            json.dumps(nom_json) if nom_json else None,
            data.get('measured_mole_fraction'),
            data.get('is_azeotropic', 'false').lower() == 'true',
            data.get('notes'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== 样品导入 ====================

    def import_sample(self, data: Dict[str, Any], system_id: int) -> int:
        """导入样品"""
        query = """
            INSERT INTO sample (
                system_id, sample_name, purity, purity_type,
                supplier, water_content, impurity_note,
                pretreatment, degassing, drying, notes, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            system_id,
            data.get('sample_name'),
            float(data['purity']) if data.get('purity') else None,
            data.get('purity_type'),
            data.get('supplier'),
            float(data['water_content']) if data.get('water_content') else None,
            data.get('impurity_note'),
            data.get('pretreatment'),
            data.get('degassing'),
            data.get('drying'),
            data.get('notes'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== 实验系列导入 ====================

    def import_series(self, data: Dict[str, Any]) -> int:
        """导入实验系列"""
        query = """
            INSERT INTO experiment_series (
                reference_id, system_id, sample_id, property_id,
                series_description, method_name, apparatus,
                source_type, source_locator, phase_region,
                temperature_range, pressure_range, notes,
                is_pvt_series, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            int(data['reference_id']),
            int(data['system_id']) if data.get('system_id') else None,
            int(data['sample_id']) if data.get('sample_id') else None,
            data['property_id'],
            data.get('series_description'),
            data.get('method_name'),
            data.get('apparatus'),
            data['source_type'],
            data.get('source_locator'),
            data.get('phase_region'),
            data.get('temperature_range'),
            data.get('pressure_range'),
            data.get('notes'),
            data.get('is_pvt_series', 'false').lower() == 'true',
            datetime.now(),
        )
        series_id = self.db.fetch_one(query, params)[0]
        self.log(f"  ✅ 实验系列已插入，series_id = {series_id}")
        return series_id

    # ==================== 状态点导入 ====================

    def import_state_point(self, data: Dict[str, Any], series_id: int) -> int:
        """导入状态点"""
        # 处理组成 JSON
        comp_json = data.get('composition_json')
        if isinstance(comp_json, str):
            comp_json = json.loads(comp_json) if comp_json else None

        query = """
            INSERT INTO state_point (
                series_id, temperature, temperature_original, temperature_unit,
                pressure, pressure_original, pressure_unit,
                density, density_original, density_unit,
                phase_label, composition_basis, composition_json,
                along_saturation_line, equilibrium_flag, notes, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            series_id,
            float(data['temperature']) if data.get('temperature') else None,
            float(data.get('temperature_original')) if data.get('temperature_original') else None,
            data.get('temperature_unit'),
            float(data['pressure']) if data.get('pressure') else None,
            float(data.get('pressure_original')) if data.get('pressure_original') else None,
            data.get('pressure_unit'),
            float(data['density']) if data.get('density') else None,
            float(data.get('density_original')) if data.get('density_original') else None,
            data.get('density_unit'),
            data.get('phase_label'),
            data.get('composition_basis'),
            json.dumps(comp_json) if comp_json else None,
            data.get('along_saturation_line', 'false').lower() == 'true',
            data.get('equilibrium_flag'),
            data.get('notes'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== 数据点导入 ====================

    def import_data_point(self, data: Dict[str, Any], series_id: int,
                          state_point_id: Optional[int] = None) -> int:
        """导入单个数据点"""
        prop_id = data['property_id']
        raw_val = float(data['raw_value'])
        raw_unit = data['raw_unit']

        # 自动换算到 SI
        try:
            si_value, si_unit = convert_to_si(raw_val, raw_unit, prop_id)
        except ValueError:
            si_value = None
            si_unit = None
            self.log(f"  ⚠️  无法换算 {prop_id} 单位 {raw_unit}，保留原始值")

        query = """
            INSERT INTO measurement_value (
                series_id, state_point_id, property_id,
                raw_value, raw_unit, normalized_value, normalized_unit,
                uncertainty_abs, uncertainty_rel, uncertainty_unit,
                coverage_factor, reported_by_author, derived_by_curator,
                quality_grade, outlier_flag, curation_note,
                source_page, source_table, source_figure, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            int(series_id),
            int(state_point_id) if state_point_id else None,
            prop_id,
            raw_val,
            raw_unit,
            si_value,
            si_unit,
            float(data['uncertainty_abs']) if data.get('uncertainty_abs') else None,
            float(data['uncertainty_rel']) if data.get('uncertainty_rel') else None,
            data.get('uncertainty_unit'),
            float(data['coverage_factor']) if data.get('coverage_factor') else None,
            data.get('reported_by_author', 'true').lower() == 'true',
            data.get('derived_by_curator', 'false').lower() == 'true',
            data.get('quality_grade', 'B').upper(),
            data.get('outlier_flag', 'false').lower() in ('true', '1', 'yes'),
            data.get('curation_note'),
            data.get('source_page'),
            data.get('source_table'),
            data.get('source_figure'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== PVT 导入 ====================

    def import_pvt_series(self, header_data: Dict[str, Any], series_id: int) -> int:
        """导入 PVT 系列"""
        query = """
            INSERT INTO pvt_series (
                experiment_series_id, variable_format,
                temperature_unit, pressure_unit, density_unit,
                notes, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            series_id,
            header_data.get('variable_format', 'T_P_rho'),
            header_data.get('temperature_unit', 'K'),
            header_data.get('pressure_unit', 'MPa'),
            header_data.get('density_unit', 'kg/m³'),
            header_data.get('notes'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    def import_pvt_point(self, data: Dict[str, Any], pvt_series_id: int) -> int:
        """导入 PVT 数据点"""
        query = """
            INSERT INTO pvt_point (
                pvt_series_id, temperature, pressure, density,
                quality_grade, uncertainty_t, uncertainty_p, uncertainty_rho,
                source_locator, curation_note, created_at
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
        """
        params = (
            pvt_series_id,
            float(data['temperature']),
            float(data['pressure']) if data.get('pressure') else None,
            float(data['density']) if data.get('density') else None,
            data.get('quality_grade', 'B').upper(),
            float(data['uncertainty_t']) if data.get('uncertainty_t') else None,
            float(data['uncertainty_p']) if data.get('uncertainty_p') else None,
            float(data['uncertainty_rho']) if data.get('uncertainty_rho') else None,
            data.get('source_locator'),
            data.get('curation_note'),
            datetime.now(),
        )
        return self.db.fetch_one(query, params)[0]

    # ==================== CSV 文件批量导入 ====================

    def import_csv(self, csv_path: str) -> None:
        """根据 CSV 文件类型自动选择导入方法"""
        filename = os.path.basename(csv_path).lower()

        if 'literature' in filename:
            self.import_literature(csv_path)
        elif 'series' in filename:
            self.import_series_from_csv(csv_path)
        elif 'data_point' in filename:
            self.import_data_points_from_csv(csv_path)
        elif 'pvt' in filename:
            self.import_pvt_from_csv(csv_path)
        else:
            print(f"  ⚠️  无法识别文件类型: {filename}")

    def import_series_from_csv(self, csv_path: str) -> None:
        """批量导入实验系列"""
        self.log(f"\n导入实验系列: {csv_path}")
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        count = 0
        for i, row in enumerate(rows, 1):
            vr = Validator.validate_series(row, i)
            if vr.errors:
                print(f"  ❌ Row {i} 校验失败: {vr.errors[0].message}")
                continue

            if not self.dry_run:
                self.import_series(row)
            count += 1

        print(f"  ✅ 已导入 {count} 个实验系列")

    def import_data_points_from_csv(self, csv_path: str) -> None:
        """批量导入数据点"""
        self.log(f"\n导入数据点: {csv_path}")
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        count = 0
        for i, row in enumerate(rows, 1):
            vr = Validator.validate_data_point(row, i)
            if vr.errors:
                print(f"  ❌ Row {i} 校验失败: {vr.errors[0].message}")
                continue

            if not self.dry_run:
                series_id = int(row['series_id'])
                state_id = int(row['state_point_id']) if row.get('state_point_id') else None
                self.import_data_point(row, series_id, state_id)
            count += 1

        print(f"  ✅ 已导入 {count} 个数据点")

    def import_pvt_from_csv(self, csv_path: str) -> None:
        """导入 PVT 数据"""
        self.log(f"\n导入 PVT: {csv_path}")
        with open(csv_path, 'r', encoding='utf-8') as f:
            content = f.read()

        sections = content.strip().split('\n\n')
        if len(sections) < 2:
            print("  ⚠️  PVT 文件格式错误，需要标题行和数据行")
            return

        import csv
        from io import StringIO

        # 解析标题行（pvt_series 信息）
        header_reader = csv.DictReader(StringIO(sections[0]))
        header = list(header_reader)[0]

        # 解析数据行
        data_reader = csv.DictReader(StringIO(sections[1]))
        points = list(data_reader)

        if not self.dry_run:
            # 先创建一个占位 series（需要 reference_id）
            print("  ⚠️  PVT 导入需要先有 experiment_series，请通过 series_template.csv 先创建")
            return

        print(f"  [DRY RUN] 将导入 {len(points)} 个 PVT 数据点")


# ==================== 主入口 ====================

def main():
    parser = argparse.ArgumentParser(description='导入数据到 FTPLD 数据库')
    parser.add_argument('files', nargs='*', help='CSV 文件路径')
    parser.add_argument('--all', action='store_true', help='导入 templates/ 下所有文件')
    parser.add_argument('--dry-run', action='store_true', help='仅校验不插入')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    parser.add_argument('--init-db', action='store_true', help='初始化数据库 schema')
    parser.add_argument('--seed', action='store_true', help='预置物性定义')
    args = parser.parse_args()

    if args.init_db:
        print("初始化数据库 schema...")
        init_schema()
        return

    if args.seed:
        print("预置物性定义...")
        seed_property_definitions()
        return

    if not args.files and not args.all:
        parser.print_help()
        return

    importer = Importer(dry_run=args.dry_run, verbose=args.verbose)

    files = args.files
    if args.all:
        templates_dir = Path(__file__).parent.parent / 'templates'
        files = list(templates_dir.glob('*.csv'))

    for f in files:
        try:
            importer.import_csv(str(f))
        except Exception as e:
            print(f"  ❌ 导入失败: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()


if __name__ == '__main__':
    main()
