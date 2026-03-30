# 流体热物性文献数据库

**Fluid Thermophysical Property Literature Database (FTPLD)**

系统收集已发表文献中的流体热物性实验数据，支持比热、黏度、导热系数、密度、PVT 等性质的规范化存储与后续分析。

---

## 目录结构

```
fluid-thermoprop-db/
├── README.md
├── LICENSE
│
├── docs/                          # 项目文档
│   ├── data_model.md              # 数据模型详解
│   ├── curation_protocol.md        # 录入规范与质量分级
│   └── property_dictionary.md      # 物性代码字典
│
├── db/                            # 数据库相关
│   ├── schema.sql                 # PostgreSQL 建表脚本
│   ├── seed_property_definitions.sql  # 预置物性定义
│   └── migrations/                # 增量迁移脚本
│
├── templates/                      # 数据录入模板
│   ├── literature_entry_template.csv   # 文献元数据
│   ├── series_template.csv            # 实验系列
│   ├── data_point_template.csv        # 普通数据点
│   └── pvt_template.csv               # PVT专用
│
├── src/                           # Python 脚本
│   ├── __init__.py
│   ├── config.py                  # 配置管理
│   ├── unit_converter.py          # 单位换算
│   ├── validator.py                # 数据校验
│   ├── importer.py                 # 模板导入数据库
│   └── database.py                # 数据库连接工具
│
├── examples/                       # 示例数据
│   ├── literature_examples/       # 文献录入示例
│   └── README.md                  # 示例说明
│
├── config/
│   └── database.ini.example        # 数据库配置示例
│
├── docker-compose.yml              # Docker 一键部署
├── Makefile                       # 常用命令
├── requirements.txt               # Python 依赖
└── tests/                         # 单元测试
    ├── test_unit_converter.py
    └── test_validator.py
```

---

## 支持的物性

| 代码 | 名称 | 默认 SI 单位 |
|------|------|-------------|
| `Cp_mass` | 比热（质量基） | J/(kg·K) |
| `Cp_molar` | 比热（摩尔基） | J/(mol·K) |
| `Cv_mass` | 定容比热（质量基） | J/(kg·K) |
| `Cv_molar` | 定容比热（摩尔基） | J/(mol·K) |
| `viscosity_dynamic` | 动力黏度 | Pa·s |
| `viscosity_kinematic` | 运动黏度 | m²/s |
| `thermal_conductivity` | 导热系数 | W/(m·K) |
| `density` | 密度 | kg/m³ |
| `PVT` | PVT 数据 | T,P,ρ 三元组 |

可扩展至：VLE/LLE/SLE、表面张力、扩散系数等。

---

## 快速开始

### 1. 初始化数据库

```bash
# 使用 Docker
docker-compose up -d postgres

# 执行建表
psql -h localhost -U postgres -d thermoprop -f db/schema.sql
psql -h localhost -U postgres -d thermoprop -f db/seed_property_definitions.sql
```

### 2. 配置连接

```bash
cp config/database.ini.example config/database.ini
# 编辑 database.ini 填入用户名密码
```

### 3. 导入示例数据

```bash
python src/importer.py examples/literature_examples/sample_literature.csv
```

### 4. 查询示例

```sql
-- 查询某物质的密度数据
SELECT r.title, r.year, sp.temperature, sp.pressure, mv.normalized_value, mv.quality_grade
FROM measurement_value mv
JOIN experiment_series es ON mv.series_id = es.id
JOIN state_point sp ON mv.state_point_id = sp.id
JOIN system_definition sd ON es.system_id = sd.id
JOIN reference r ON es.reference_id = r.id
JOIN substance s ON sd.primary_substance_id = s.id
WHERE s.standard_name = 'water' AND mv.property_id = 'density'
ORDER BY sp.temperature;
```

---

## 数据流程

```
文献调研
    ↓
人工录入文献元数据 (literature_entry_template.csv)
    ↓
抽取实验系列 (series_template.csv)
    ↓
提取状态点与数据点 (data_point_template.csv / pvt_template.csv)
    ↓
Python 脚本校验 & 单位换算
    ↓
导入 PostgreSQL 数据库
    ↓
质量分级标记 & curation_task 记录
    ↓
可用于数据分析、EOS 拟合、关联式开发
```

---

## 质量分级

- **A**：信息完整，样品/方法/不确定度齐全
- **B**：基本完整，少量元数据缺失
- **C**：多个关键元数据缺失，仅参考
- **D**：来源不清，不用于拟合

详见 `docs/curation_protocol.md`

---

## 技术栈

- **数据库**：PostgreSQL 14+
- **Python**：3.9+
- **依赖**：psycopg2, pandas, openpyxl（见 requirements.txt）
