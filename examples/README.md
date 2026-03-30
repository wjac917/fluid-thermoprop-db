# 示例数据说明

本目录包含一组完整的示例数据，演示如何录入一篇文献及其数据。

## 示例文献

**文献信息**：
- DOI: 10.1016/j.fluid.2020.112345
- 标题: Density and viscosity of R1234yf in the liquid phase
- 作者: Wang, J.; Li, X.; Zhang, Y.
- 期刊: Fluid Phase Equilibria
- 年份: 2020
- 类型: experimental

**物性数据**：
- 物质: R1234yf (2,3,3,3-Tetrafluoropropene)
- 性质: 密度 (density)、动力黏度 (viscosity_dynamic)
- 温度范围: 293.15 K - 353.15 K
- 压力范围: 0.1 MPa - 10 MPa
- 相态: liquid

## 文件说明

1. `01_literature.csv` — 文献元数据
2. `02_substance_r1234yf.csv` — 物质定义
3. `03_system_pure.csv` — 体系定义（纯物质）
4. `04_sample.csv` — 样品信息
5. `05_series.csv` — 实验系列（密度和黏度各一个 series）
6. `06_state_points.csv` — 状态点
7. `07_measurement_values.csv` — 数据点
8. `08_pvt_series.csv` + `09_pvt_points.csv` — PVT 数据示例

## 使用方法

```bash
# 初始化数据库
python src/importer.py --init-db --seed

# 导入文献
python src/importer.py 01_literature.csv

# 导入数据（按顺序）
python src/importer.py 02_substance_r1234yf.csv
python src/importer.py 03_system_pure.csv
python src/importer.py 04_sample.csv
python src/importer.py 05_series.csv
python src/importer.py 06_state_points.csv
python src/importer.py 07_measurement_values.csv
python src/importer.py 08_pvt_series.csv
python src/importer.py 09_pvt_points.csv

# 或使用 --all 导入全部（需先确保数据库 ID 正确）
```
