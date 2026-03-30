# 数据模型详解

## 设计原则

1. **完整可追溯**：每个数据点必须能回答六个问题（物性、体系、状态、方法、不确定度、来源）
2. **原始值与规范化值分层**：原始值保留文献原貌，规范化值统一 SI 单位
3. **PVT 独立建模**：PVT 数据不混入普通物性表，预留独立变量结构
4. **样品信息一级公民**：纯度、预处理、供应商信息不可省略
5. **组成基准明确**：区分 mole fraction / mass fraction / volume fraction

---

## 实体关系概览

```
reference ────────────────< curation_task
   │                          (谁、何时、版本)
   │
   └───< experiment_series ────< measurement_value
              │                       │
              │                  (raw + normalized)
              │
              ├──< state_point ──────────measurement_value
              │         │
              ├── sample (experiment_series → sample)
              │
              └── system_definition ──── substance (M:N)
                              │
                              └──< pvt_series ────< pvt_point
```

---

## 核心表说明

### 1. `reference` — 文献信息

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| doi | VARCHAR(255) | UNIQUE | DOI |
| title | TEXT | NOT NULL | 文献标题 |
| authors | TEXT | | 作者列表，逗号分隔 |
| journal | VARCHAR(255) | | 期刊名 |
| year | INTEGER | | 发表年份 |
| volume | VARCHAR(20) | | 卷 |
| issue | VARCHAR(20) | | 期 |
| pages | VARCHAR(50) | | 页码 |
| document_type | VARCHAR(20) | | 'experimental' / 'review' / 'assessment' / 'reanalysis' |
| pdf_path | TEXT | | PDF 文件本地路径 |
| is_extracted | BOOLEAN | DEFAULT false | 是否已抽取数据 |
| notes | TEXT | | 备注 |
| created_at | TIMESTAMP | DEFAULT now() | |
| updated_at | TIMESTAMP | | |

**索引**：`doi` (unique), `journal`, `year`, `document_type`

---

### 2. `substance` — 纯物质

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| standard_name | VARCHAR(255) | NOT NULL, UNIQUE | 标准名称（如 'water'） |
| aliases | TEXT | | 别名，逗号分隔 |
| cas | VARCHAR(20) | UNIQUE | CAS 号 |
| formula | VARCHAR(100) | | 化学式 |
| inchi_key | VARCHAR(30) | UNIQUE | InChI Key |
| smiles | VARCHAR(255) | | SMILES |
| category | VARCHAR(50) | | 'refrigerant' / 'lubricant' / 'oil' / 'solvent' / ... |
| molecular_weight | DECIMAL(10,6) | | 分子量 g/mol |
| created_at | TIMESTAMP | | |

**索引**：`cas`, `standard_name`, `formula`, `inchi_key`

---

### 3. `system_definition` — 体系定义

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| system_name | VARCHAR(255) | | 可读名称如 "R1234yf + R134a (50/50 mole)" |
| system_type | VARCHAR(20) | NOT NULL | 'pure' / 'binary' / 'ternary' / 'quaternary' / 'solution' |
| primary_substance_id | INTEGER | FK → substance(id) | 主物质（纯物质时即该物质） |
| composition_description | TEXT | | 组成描述 |
| composition_json | JSONB | | 完整组成 JSON |
| nominal_mole_fraction | JSONB | | 名义摩尔分数 |
| measured_mole_fraction | JSONB | | 实测摩尔分数 |
| is_azeotropic | BOOLEAN | DEFAULT false | 是否共沸 |
| notes | TEXT | | |
| created_at | TIMESTAMP | | |

**composition_json 示例**：
```json
[{"substance_id": 1, "mole_fraction": 0.5, "mass_fraction": 0.4, "source": "nominal"}]
```

**索引**：`primary_substance_id`, `system_type`

---

### 4. `sample` — 样品信息

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| system_id | INTEGER | FK → system_definition(id) | |
| sample_name | VARCHAR(255) | | 如 "R1234yf + R134a (mass 50/50)" |
| purity | DECIMAL(6,4) | | 主物质纯度（质量分数或摩尔分数） |
| purity_type | VARCHAR(20) | | 'mass_fraction' / 'mole_fraction' |
| supplier | VARCHAR(255) | | 供应商 |
| water_content | DECIMAL(10,6) | | 水分 ppm |
| impurity_note | TEXT | | 杂质说明 |
| pretreatment | TEXT | | 预处理方式 |
| degassing | TEXT | | 脱气方式 |
| drying | TEXT | | 干燥方式 |
| notes | TEXT | | |
| created_at | TIMESTAMP | | |

**索引**：`system_id`

---

### 5. `property_definition` — 物性定义

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| code | VARCHAR(50) | NOT NULL, UNIQUE | 物性代码如 'Cp_mass' |
| symbol | VARCHAR(20) | | 符号如 'Cp' |
| chinese_name | VARCHAR(100) | | 中文名 |
| english_name | VARCHAR(100) | | 英文名 |
| property_group | VARCHAR(50) | | 'thermal' / 'transport' / 'thermo' / 'pvt' |
| default_si_unit | VARCHAR(50) | | 默认 SI 单位 |
| default_si_unit_symbol | VARCHAR(30) | | SI 单位符号 |
| is_extensive | BOOLEAN | | 是否广延量 |
| is_molar | BOOLEAN | | 是否摩尔基 |
| notes | TEXT | | |

**预置值示例**：
| code | symbol | chinese_name | property_group | default_si_unit |
|------|--------|-------------|----------------|-----------------|
| Cp_mass | C_p | 比热（质量基） | thermal | J/(kg·K) |
| Cp_molar | C_p,m | 比热（摩尔基） | thermal | J/(mol·K) |
| viscosity_dynamic | μ | 动力黏度 | transport | Pa·s |
| viscosity_kinematic | ν | 运动黏度 | transport | m²/s |
| thermal_conductivity | λ | 导热系数 | transport | W/(m·K) |
| density | ρ | 密度 | thermo | kg/m³ |

---

### 6. `experiment_series` — 实验系列

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| reference_id | INTEGER | FK → reference(id), NOT NULL | |
| system_id | INTEGER | FK → system_definition(id) | |
| sample_id | INTEGER | FK → sample(id) | |
| property_id | VARCHAR(50) | FK → property_definition(code) | |
| series_description | TEXT | | 系列描述 |
| method_name | VARCHAR(100) | | 实验方法名 |
| apparatus | VARCHAR(255) | | 实验装置 |
| source_type | VARCHAR(30) | NOT NULL | 'table' / 'figure_digitized' / 'calculated' / 'supplementary' |
| source_locator | VARCHAR(255) | | 来源定位：表号/图号/页码 |
| phase_region | VARCHAR(50) | | 'liquid' / 'vapor' / 'supercritical' / 'two_phase' / 'solid' |
| temperature_range | VARCHAR(100) | | 温度范围描述 |
| pressure_range | VARCHAR(100) | | 压力范围描述 |
| notes | TEXT | | |
| is_pvt_series | BOOLEAN | DEFAULT false | 是否为 PVT 系列 |
| created_at | TIMESTAMP | | |

**source_locator 示例**：`Table 3`, `Fig. 5b`, `p. 234`, `Supplementary material, S2`

**索引**：`reference_id`, `system_id`, `property_id`, `phase_region`

---

### 7. `state_point` — 状态点

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| series_id | INTEGER | FK → experiment_series(id) | |
| temperature | DECIMAL(14,6) | | 温度（K），原始值 |
| temperature_original | DECIMAL(14,6) | | 原始值（可能非K） |
| temperature_unit | VARCHAR(20) | | 原始单位 |
| pressure | DECIMAL(14,6) | | 压力（Pa），规范化 |
| pressure_original | DECIMAL(14,6) | | 原始值 |
| pressure_unit | VARCHAR(20) | | 原始单位 |
| density | DECIMAL(14,6) | | 密度（kg/m³），规范化 |
| density_original | DECIMAL(14,6) | | 原始值 |
| density_unit | VARCHAR(30) | | 原始单位 |
| phase_label | VARCHAR(30) | | 相态标签 |
| composition_basis | VARCHAR(20) | | 组成基准：mole/mass/volume |
| composition_json | JSONB | | 各组分组成 |
| along_saturation_line | BOOLEAN | DEFAULT false | 是否沿饱和线 |
| equilibrium_flag | VARCHAR(20) | | 'saturation' / 'bubble' / 'dew' / 'none' |
| notes | TEXT | | |
| created_at | TIMESTAMP | | |

**composition_json 示例**：
```json
[{"substance_id": 1, "mole_fraction": 0.5000}, {"substance_id": 2, "mole_fraction": 0.5000}]
```

**索引**：`series_id`, `phase_label`, `along_saturation_line`

---

### 8. `measurement_value` — 测量值

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| series_id | INTEGER | FK → experiment_series(id), NOT NULL | |
| state_point_id | INTEGER | FK → state_point(id) | |
| property_id | VARCHAR(50) | FK → property_definition(code) | |
| raw_value | DECIMAL(16,8) | NOT NULL | 文献原始数值 |
| raw_unit | VARCHAR(30) | NOT NULL | 原始单位 |
| normalized_value | DECIMAL(16,8) | | 规范化值（SI） |
| normalized_unit | VARCHAR(30) | | 规范化单位 |
| uncertainty_abs | DECIMAL(12,6) | | 绝对不确定度 |
| uncertainty_rel | DECIMAL(8,6) | | 相对不确定度（%） |
| uncertainty_unit | VARCHAR(30) | | 不确定度单位 |
| coverage_factor | DECIMAL(4,2) | | 包含因子 k |
| reported_by_author | BOOLEAN | | 是否为作者直接报告 |
| derived_by_curator | BOOLEAN | DEFAULT false | 是否由 curators 计算 |
| quality_grade | VARCHAR(1) | CHECK (A/B/C/D) | 质量等级 |
| outlier_flag | BOOLEAN | DEFAULT false | 异常值标记 |
| curation_note | TEXT | | 清洗/换算备注 |
| source_page | VARCHAR(50) | | 具体页码 |
| source_table | VARCHAR(50) | | 表号 |
| source_figure | VARCHAR(50) | | 图号 |
| created_at | TIMESTAMP | | |

**约束**：`CHECK (quality_grade IN ('A','B','C','D'))`

**索引**：`series_id`, `state_point_id`, `property_id`, `quality_grade`

---

### 9. `pvt_series` — PVT 系列（独立建模）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| experiment_series_id | INTEGER | FK → experiment_series(id) | |
| variable_format | VARCHAR(20) | NOT NULL | 'T_P_rho' / 'T_rho_P' / 'P_T_rho' 等 |
| temperature_unit | VARCHAR(20) | DEFAULT 'K' | 温度单位 |
| pressure_unit | VARCHAR(20) | DEFAULT 'MPa' | 压力单位 |
| density_unit | VARCHAR(20) | DEFAULT 'kg/m3' | 密度单位 |
| notes | TEXT | | |
| created_at | TIMESTAMP | | |

**variable_format 说明**：
- `T_P_rho`：温度为独立变量，压力为独立变量，密度为因变量
- `T_rho_P`：温度为独立变量，密度为独立变量，压力为因变量
- `P_T_rho`：压力为独立变量，温度为因变量，密度为因变量

---

### 10. `pvt_point` — PVT 数据点

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| pvt_series_id | INTEGER | FK → pvt_series(id), NOT NULL | |
| temperature | DECIMAL(14,6) | NOT NULL | 温度值 |
| pressure | DECIMAL(14,6) | | 压力值 |
| density | DECIMAL(14,6) | | 密度值 |
| quality_grade | VARCHAR(1) | CHECK (A/B/C/D) | 质量等级 |
| uncertainty_t | DECIMAL(10,4) | | 温度不确定度 |
| uncertainty_p | DECIMAL(10,4) | | 压力不确定度 |
| uncertainty_rho | DECIMAL(10,4) | | 密度不确定度 |
| source_locator | VARCHAR(255) | | 来源定位 |
| curation_note | TEXT | | |
| created_at | TIMESTAMP | | |

**索引**：`pvt_series_id`

---

### 11. `curation_task` — 录入任务跟踪

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| reference_id | INTEGER | FK → reference(id) | |
| curator | VARCHAR(100) | | 录入人 |
| task_status | VARCHAR(20) | | 'pending' / 'in_progress' / 'completed' / 'verified' |
| version | INTEGER | DEFAULT 1 | 版本号 |
| started_at | TIMESTAMP | | |
| completed_at | TIMESTAMP | | |
| notes | TEXT | | |
| created_at | TIMESTAMP | | |

---

### 12. `audit_log` — 审计日志

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | SERIAL | PK | |
| table_name | VARCHAR(50) | NOT NULL | 操作表名 |
| record_id | INTEGER | | 操作记录 ID |
| operation | VARCHAR(20) | NOT NULL | 'INSERT' / 'UPDATE' / 'DELETE' |
| field_changed | VARCHAR(100) | | 变更字段 |
| old_value | TEXT | | 旧值 |
| new_value | TEXT | | 新值 |
| curator | VARCHAR(100) | | 操作人 |
| operation_time | TIMESTAMP | DEFAULT now() | |
| reason | TEXT | | 变更原因 |

---

## 外键依赖图

```
reference (PK id)
    ↑
    │ (1:N)
    └── curation_task (FK reference_id)
    └── experiment_series (FK reference_id)
              ↑
              │ (1:N)
              ├── state_point (FK series_id)
              │         ↑
              │         │ (1:N)
              │         └── measurement_value (FK state_point_id, series_id)
              │
              ├── pvt_series (FK experiment_series_id)
              │         ↑
              │         │ (1:N)
              │         └── pvt_point (FK pvt_series_id)
              │
              ├── sample (FK system_id)
              └── system_definition (FK primary_substance_id)
                        ↑
                        │ (M:N via system_substance)
                        └── substance (PK id)
```

---

## 设计决策

1. **使用 `VARCHAR(50)` 作为 property_id** 而非 SERIAL，便于代码可读性和跨库引用
2. **composition_json 用 JSONB** 存储灵活的多组分组成
3. **state_point 中 temperature_original/pressure_original 分离** 保留原始值用于核查
4. **measurement_value 不存 state_point_id 的所有字段** 而是通过 series_id 关联，确保结构清晰
5. **pvt_series.variable_format** 支持多种 PVT 独立变量形式的灵活录入
6. **audit_log 用 JSONB 存 old_value/new_value** 便于追溯清洗过程
