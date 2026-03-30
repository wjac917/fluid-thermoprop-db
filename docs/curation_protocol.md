# 数据录入规范（Curation Protocol）

## 总则

每个数据点必须能追溯到具体的文献来源。录入前请先通读文献，确认：
1. 数据来源是原始表格、数字化图、计算值还是补充材料
2. 样品来源、纯度、预处理方式
3. 实验方法及不确定度报告方式

---

## 质量分级规则

### A 级 — 优秀
- 原始表格数据，非数字化
- 样品信息完整（纯度 ≥ 99.5%，来源明确）
- 实验方法清晰（仪器型号、测量原理）
- 不确定度完整报告（扩展不确定度 U 或相对不确定度 ±%）
- 状态点信息完整（温度、压力、密度、相态）
- 无需推算可直接使用

**适用场景**：EOS 拟合、标准数据参考、关联式验证

### B 级 — 良好
- 信息基本完整
- 少量关键元数据缺失（如：水含量未报告）
- 高质量图谱数字化数据（Digitized from published figures）
- 样品纯度 ≥ 99%
- 不确定度有报告但不完整

**适用场景**：初步筛选、趋势分析

### C 级 — 可参考
- 缺失多个关键元数据（样品来源不清、纯度 < 99% 或未知）
- 仅报告了部分状态点信息
- 不确定度未报告
- 来源为补充材料（Supplementary）

**适用场景**：定性参考、不用于拟合

### D 级 — 剔除
- 综述文章转引，无原始数据
- 来源完全不清
- 条件无法确认（如：压力范围不明确）
- 数据明显异常（与其他来源矛盾）

**适用场景**：不用于任何分析，仅保留记录

---

## 字段填写规范

### 文献元数据

| 字段 | 填写规则 |
|------|---------|
| doi | 优先填 DOI，无 DOI 填 ISBN 或留空 |
| title | 逐字照录，不要翻译 |
| authors | 按原文顺序，用逗号分隔，可截断超长列表 |
| journal | 全称或通用缩写（保持一致） |
| year | 论文在线发表年份 |
| document_type | experimental / review / assessment / reanalysis |
| is_extracted | 初录 false，完成后改为 true |

### 体系定义

| 字段 | 填写规则 |
|------|---------|
| system_type | pure / binary / ternary / quaternary / solution |
| primary_substance_id | 纯物质时为该物质；二元混合物时为第一种（字母序或作者列出顺序） |
| composition_json | 严格按 substance_id + mole_fraction 格式 |

### 样品信息

| 字段 | 填写规则 |
|------|---------|
| purity | 质量分数或摩尔分数，明确标注 type |
| water_content | 单位 ppm（mg/kg） |
| supplier | 商业产品填供应商；自制填 "in-house" |
| pretreatment | 如 "degassed by freezing and pumping" |

### 实验系列

| 字段 | 填写规则 |
|------|---------|
| method_name | 标准方法名，如 "vibrating tube densitometer" |
| apparatus | 仪器型号，如 "Anton Paar DMA 5000" |
| source_type | table / figure_digitized / calculated / supplementary |
| source_locator | 精确来源，如 "Table 3" / "Fig. 5b" / "p. 234, col. 2" |
| phase_region | liquid / vapor / gas / supercritical / two_phase / saturated / subcooled |

### 数据点

| 字段 | 填写规则 |
|------|---------|
| raw_value | 按文献原值填写，不做任何换算 |
| raw_unit | 文献使用什么单位就填什么单位 |
| normalized_value | 换算为 SI 单位后的值 |
| normalized_unit | 统一用 SI 单位符号 |
| uncertainty_abs | 如果文献给出绝对不确定度，填此字段 |
| uncertainty_rel | 如果文献给出相对不确定度（%），填此字段 |
| coverage_factor | 如果报告了 k 值，填此字段 |
| quality_grade | 按 A/B/C/D 规则评定 |
| derived_by_curator | 仅当需要计算 normalized_value 时为 true |

---

## 单位换算规范

### 温度
| 原始单位 | 换算公式（→ K） |
|---------|----------------|
| K | 不变 |
| °C | + 273.15 |
| °F | (°F - 32) × 5/9 + 273.15 |
| °R | °R × 5/9 |

### 压力
| 原始单位 | 换算公式（→ Pa） |
|---------|----------------|
| Pa | 不变 |
| kPa | × 1000 |
| MPa | × 1,000,000 |
| bar | × 100,000 |
| atm | × 101,325 |
| psi | × 6894.76 |

### 密度
| 原始单位 | 换算公式（→ kg/m³） |
|---------|----------------|
| kg/m³ | 不变 |
| g/cm³ | × 1000 |
| g/mL | × 1000 |
| lb/ft³ | × 16.0185 |

### 动力黏度
| 原始单位 | 换算公式（→ Pa·s） |
|---------|----------------|
| Pa·s | 不变 |
| mPa·s | × 0.001 |
| μPa·s | × 0.000001 |
| cP (厘泊) | × 0.001 |

### 运动黏度
| 原始单位 | 换算公式（→ m²/s） |
|---------|----------------|
| m²/s | 不变 |
| mm²/s (= cSt) | × 0.000001 |
| cm²/s (= St) | × 0.0001 |
| m²/s (其他) | 查表 |

### 比热
| 原始单位 | 换算公式（→ J/(kg·K) 或 J/(mol·K)） |
|---------|-----------------------------------|
| J/(kg·K) | 不变 |
| kJ/(kg·K) | × 1000 |
| cal/(g·K) | × 4184 |
| J/(mol·K) | 注意区分摩尔基，分子量换算 |

### 导热系数
| 原始单位 | 换算公式（→ W/(m·K)） |
|---------|---------------------|
| W/(m·K) | 不变 |
| mW/(m·K) | × 0.001 |
| cal/(cm·s·K) | × 418.68 |

---

## 组成基准规则

1. **优先使用 mole_fraction**（摩尔分数），因为热力学计算最直接
2. **mass_fraction**（质量分数）需在备注中明确标注
3. **volume_fraction**（体积分数）仅在文献明确给出时使用，需注明温度条件
4. **nominal vs measured**：名义组成和实测组成分开记录
5. **溶液**：对于溶液体系，注明溶剂和溶质

---

## 命名规则

### 物质命名
- `standard_name`：英文小写，单数形式
  - water, ethanol, r1234yf, r134a
- `aliases`：逗号分隔的别名
  - water: H2O, pure water
  - ethanol: alcohol, ethyl alcohol

### 物性代码
- `{property}_{basis}` 格式
- mass 基加 `_mass`，molar 基加 `_molar`
- 无下标的为基础量（已明确区分时）
  - Cp_mass, Cp_molar, Cv_mass, Cv_molar

### 相态标签
- `liquid`, `vapor`, `gas`, `supercritical`, `two_phase`
- `saturated_liquid`, `saturated_vapor`（沿饱和线时）
- `subcooled_liquid`, `superheated_vapor`

---

## 异常值处理

1. **标记原则**：当数据点超出文献报道范围、明显偏离趋势、或与其他高质量数据冲突时标记
2. **标记方式**：`outlier_flag = true`，`curation_note` 填写原因
3. **不做删除**：异常值仅标记不删除，保留可追溯性
4. **处理记录**：在 audit_log 中记录异常值发现和标记过程

---

## PVT 数据录入规范

PVT 数据独立于普通物性，按以下步骤录入：

1. 建立 `experiment_series`，设置 `is_pvt_series = true`
2. 建立 `pvt_series`，明确 `variable_format`
3. 逐行录入 `pvt_point`
4. 同一文献中如果同时有 PVT 和其他物性（如 Cp、μ），分别建 series

**variable_format 选择**：
- 如果文献给出等温数据（T 固定，P 和 ρ 变化）→ `T_P_rho`
- 如果文献给出等压数据（P 固定，T 和 ρ 变化）→ `P_T_rho`
- 如果文献给出等密数据（ρ 固定，T 和 P 变化）→ `rho_T_P`

---

## 审核要点

录入完成后自检：
- [ ] 文献 DOI 和来源定位是否准确
- [ ] 样品信息是否完整（纯度、供应商）
- [ ] 原始值是否与文献逐字对照
- [ ] 单位换算是否正确（可用 spot-check）
- [ ] 质量分级是否符合规则
- [ ] composition_json 是否与样品信息一致
- [ ] 异常值是否已标记
- [ ] curation_task 状态是否更新
