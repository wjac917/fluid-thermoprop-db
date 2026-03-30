# -*- coding: utf-8 -*-
"""
数据校验模块 (Validator Module)

对录入数据进行校验：
- 必填字段检查
- 数值范围合理性检查
- 物性代码合法性检查
- 质量分级一致性检查
- 单位格式检查
- 组成基准检查
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass, field


@dataclass
class ValidationError:
    """校验错误"""
    field: str
    message: str
    severity: str = 'error'  # error, warning, info
    row: Optional[int] = None


@dataclass
class ValidationResult:
    """校验结果"""
    passed: bool
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[ValidationError] = field(default_factory=list)

    def add_error(self, field: str, message: str, row: int = None):
        self.errors.append(ValidationError(field, message, 'error', row))
        self.passed = False

    def add_warning(self, field: str, message: str, row: int = None):
        self.warnings.append(ValidationError(field, message, 'warning', row))


class Validator:
    """数据校验器"""

    # 有效物性代码（从 property_definition 表）
    VALID_PROPERTY_CODES = {
        'Cp_mass', 'Cp_molar', 'Cv_mass', 'Cv_molar',
        'Cp_over_Cv', 'heat_capacity_ratio_molar',
        'viscosity_dynamic', 'viscosity_kinematic',
        'viscosity_zero_shear', 'viscosity_pressure_dependent',
        'thermal_conductivity', 'thermal_diffusivity',
        'density', 'molar_density', 'specific_volume', 'excess_volume',
        'PVT', 'compressibility_isothermal', 'compressibility_adiabatic',
        'thermal_expansion', 'internal_energy_mass', 'enthalpy_mass', 'entropy_mass',
        'surface_tension', 'interfacial_tension', 'diffusion_coefficient'
    }

    VALID_PHASE_LABELS = {
        'liquid', 'vapor', 'gas', 'supercritical', 'supercritical_fluid',
        'two_phase', 'saturated_liquid', 'saturated_vapor',
        'subcooled_liquid', 'superheated_vapor', 'solid',
        'melting_line', 'sublimation_line'
    }

    VALID_QUALITY_GRADES = {'A', 'B', 'C', 'D'}
    VALID_SOURCE_TYPES = {'table', 'figure_digitized', 'calculated', 'supplementary', 'text'}
    VALID_DOCUMENT_TYPES = {'experimental', 'review', 'assessment', 'reanalysis'}
    VALID_COMPOSITION_BASIS = {'mole', 'mass', 'volume'}

    # 温度合理范围 (K)
    TEMP_MIN = 50.0      # ~-223°C
    TEMP_MAX = 2000.0    # ~1727°C
    # 压力合理范围 (Pa)
    PRESSURE_MIN = 0.0
    PRESSURE_MAX = 1e9   # 1000 GPa
    # 密度合理范围 (kg/m³)
    DENSITY_MIN = 0.0
    DENSITY_MAX = 50000.0  # 50 g/cm³

    @classmethod
    def validate_literature_entry(cls, row: Dict[str, Any], row_num: int = None) -> ValidationResult:
        """校验文献录入数据"""
        result = ValidationResult(passed=True)

        # 必填字段
        if not row.get('title'):
            result.add_error('title', '标题不能为空', row_num)
        elif len(row.get('title', '')) < 5:
            result.add_warning('title', '标题过短，请确认', row_num)

        # DOI 格式（如果提供）
        doi = row.get('doi', '').strip()
        if doi and not doi.startswith('10.'):
            result.add_warning('doi', f'DOI 格式可能不正确: {doi}', row_num)

        # 年份范围
        year = row.get('year')
        if year:
            try:
                year = int(year)
                if year < 1900 or year > 2100:
                    result.add_error('year', f'年份超出合理范围: {year}', row_num)
            except (ValueError, TypeError):
                result.add_error('year', f'年份格式错误: {year}', row_num)

        # document_type
        doc_type = row.get('document_type', '').strip()
        if doc_type and doc_type not in cls.VALID_DOCUMENT_TYPES:
            result.add_warning('document_type', f'未知文档类型: {doc_type}', row_num)

        return result

    @classmethod
    def validate_data_point(cls, row: Dict[str, Any], row_num: int = None) -> ValidationResult:
        """校验数据点"""
        result = ValidationResult(passed=True)

        # 必填字段
        if not row.get('raw_value'):
            result.add_error('raw_value', '原始值不能为空', row_num)

        if not row.get('raw_unit'):
            result.add_error('raw_unit', '原始单位不能为空', row_num)

        # 物性代码
        prop_id = str(row.get('property_id', '')).strip()
        if prop_id and prop_id not in cls.VALID_PROPERTY_CODES:
            result.add_warning('property_id', f'物性代码可能不存在: {prop_id}', row_num)

        # 质量分级
        grade = str(row.get('quality_grade', '')).strip().upper()
        if grade and grade not in cls.VALID_QUALITY_GRADES:
            result.add_error('quality_grade', f'质量分级必须为 A/B/C/D，实际: {grade}', row_num)

        # 不确定度一致性检查
        has_abs = row.get('uncertainty_abs') not in (None, '', 'None')
        has_rel = row.get('uncertainty_rel') not in (None, '', 'None')

        if has_abs and has_rel:
            result.add_warning('uncertainty',
                '同时提供了绝对和相对不确定度，请确认是否重复', row_num)

        # 相对不确定度合理性
        if has_rel:
            try:
                rel = abs(float(row.get('uncertainty_rel')))
                if rel > 50:
                    result.add_warning('uncertainty_rel',
                        f'相对不确定度异常大 ({rel}%)，请确认', row_num)
                if rel == 0:
                    result.add_warning('uncertainty_rel',
                        '相对不确定度为 0，请确认', row_num)
            except (ValueError, TypeError):
                pass

        # 异常值标记
        if row.get('outlier_flag') in (True, 'true', 'True', '1', 1):
            if not row.get('curation_note'):
                result.add_warning('curation_note',
                    '标记为异常值但未填写备注', row_num)

        # 数值合理性检查
        try:
            raw_val = float(row.get('raw_value', 0))
            if raw_val == 0:
                result.add_warning('raw_value', '原始值为 0，请确认', row_num)
            if raw_val < 0:
                # 某些物性可以为负（如超额性质）
                prop = str(row.get('property_id', ''))
                if prop not in ('excess_volume', 'entropy_mass'):
                    result.add_warning('raw_value', f'原始值为负数: {raw_val}，请确认', row_num)
        except (ValueError, TypeError):
            pass

        return result

    @classmethod
    def validate_state_point(cls, row: Dict[str, Any], row_num: int = None) -> ValidationResult:
        """校验状态点"""
        result = ValidationResult(passed=True)

        # 温度范围检查
        temp = row.get('temperature')
        if temp:
            try:
                temp_val = float(temp)
                if temp_val < cls.TEMP_MIN or temp_val > cls.TEMP_MAX:
                    result.add_warning('temperature',
                        f'温度值 {temp_val} K 超出常规范围 [{cls.TEMP_MIN}, {cls.TEMP_MAX}]', row_num)
            except (ValueError, TypeError):
                result.add_warning('temperature', f'温度格式错误: {temp}', row_num)

        # 压力范围检查
        pressure = row.get('pressure')
        if pressure:
            try:
                p_val = float(pressure)
                if p_val < cls.PRESSURE_MIN or p_val > cls.PRESSURE_MAX:
                    result.add_warning('pressure',
                        f'压力值 {p_val} Pa 超出常规范围 [{cls.PRESSURE_MIN}, {cls.PRESSURE_MAX}]', row_num)
            except (ValueError, TypeError):
                result.add_warning('pressure', f'压力格式错误: {pressure}', row_num)

        # 密度范围检查
        density = row.get('density')
        if density:
            try:
                d_val = float(density)
                if d_val < cls.DENSITY_MIN or d_val > cls.DENSITY_MAX:
                    result.add_warning('density',
                        f'密度值 {d_val} kg/m³ 超出常规范围', row_num)
            except (ValueError, TypeError):
                result.add_warning('density', f'密度格式错误: {density}', row_num)

        # 相态标签
        phase = str(row.get('phase_label', '')).strip()
        if phase and phase not in cls.VALID_PHASE_LABELS:
            result.add_warning('phase_label', f'未知相态标签: {phase}', row_num)

        # 组成基准
        basis = str(row.get('composition_basis', '')).strip()
        if basis and basis not in cls.VALID_COMPOSITION_BASIS:
            result.add_warning('composition_basis', f'未知组成基准: {basis}', row_num)

        return result

    @classmethod
    def validate_series(cls, row: Dict[str, Any], row_num: int = None) -> ValidationResult:
        """校验实验系列"""
        result = ValidationResult(passed=True)

        # 必填字段
        required = ['reference_id', 'property_id', 'source_type']
        for field in required:
            if not row.get(field):
                result.add_error(field, f'必填字段不能为空: {field}', row_num)

        # source_type
        source_type = str(row.get('source_type', '')).strip()
        if source_type and source_type not in cls.VALID_SOURCE_TYPES:
            result.add_error('source_type',
                f'source_type 必须是: {cls.VALID_SOURCE_TYPES}，实际: {source_type}', row_num)

        # 物性代码
        prop_id = str(row.get('property_id', '')).strip()
        if prop_id and prop_id not in cls.VALID_PROPERTY_CODES:
            result.add_warning('property_id', f'物性代码可能不存在: {prop_id}', row_num)

        return result

    @classmethod
    def validate_pvt_point(cls, row: Dict[str, Any], row_num: int = None) -> ValidationResult:
        """校验 PVT 数据点"""
        result = ValidationResult(passed=True)

        # PVT 必须有温度
        if not row.get('temperature'):
            result.add_error('temperature', 'PVT 数据点必须提供温度', row_num)

        # 质量分级
        grade = str(row.get('quality_grade', '')).strip().upper()
        if grade and grade not in cls.VALID_QUALITY_GRADES:
            result.add_error('quality_grade', f'质量分级必须为 A/B/C/D: {grade}', row_num)

        return result

    @staticmethod
    def format_validation_report(result: ValidationResult) -> str:
        """格式化校验报告"""
        lines = []
        if result.errors:
            lines.append(f"\n❌ Errors ({len(result.errors)}):")
            for e in result.errors:
                row_info = f"[Row {e.row}] " if e.row else ""
                lines.append(f"  - {row_info}{e.field}: {e.message}")

        if result.warnings:
            lines.append(f"\n⚠️  Warnings ({len(result.warnings)}):")
            for w in result.warnings:
                row_info = f"[Row {w.row}] " if w.row else ""
                lines.append(f"  - {row_info}{w.field}: {w.message}")

        if not result.errors and not result.warnings:
            lines.append("\n✅ 校验通过，无错误或警告")

        return "\n".join(lines)
