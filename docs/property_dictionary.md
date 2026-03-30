# 物性代码字典

## 预置物性定义

### 热容（Thermal Capacity）

| code | symbol | chinese_name | english_name | property_group | default_si_unit | is_molar | notes |
|------|--------|-------------|--------------|----------------|-----------------|----------|-------|
| `Cp_mass` | C_p | 比热（质量基） | Specific heat capacity (mass basis) | thermal | J/(kg·K) | false | 等压比热 |
| `Cp_molar` | C_{p,m} | 比热（摩尔基） | Molar heat capacity at constant pressure | thermal | J/(mol·K) | true | 等压摩尔比热 |
| `Cv_mass` | C_v | 定容比热（质量基） | Specific heat capacity at constant volume (mass) | thermal | J/(kg·K) | false | |
| `Cv_molar` | C_{v,m} | 定容比热（摩尔基） | Molar heat capacity at constant volume | thermal | J/(mol·K) | true | |
| `Cp_over_Cv` | γ | 比热比 | Heat capacity ratio | thermal | dimensionless | false | Cp/Cv |
| `heat_capacity_ratio_molar` | γ_m | 摩尔比热比 | Molar heat capacity ratio | thermal | dimensionless | true | |

---

### 黏度（Viscosity）

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `viscosity_dynamic` | μ | 动力黏度 | Dynamic viscosity | transport | Pa·s | 首选记录此项 |
| `viscosity_kinematic` | ν | 运动黏度 | Kinematic viscosity | transport | m²/s | 由 μ/ρ 计算得出 |
| `viscosity_zero_shear` | μ_0 | 零剪切黏度 | Zero-shear viscosity | transport | Pa·s | 非牛顿流体 |
| `viscosity_pressure_dependent` | μ(P) | 压力依赖黏度 | Pressure-dependent viscosity | transport | Pa·s | 注明参考温度 |

---

### 导热系数（Thermal Conductivity）

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `thermal_conductivity` | λ | 导热系数 | Thermal conductivity | transport | W/(m·K) | 首选 |
| `thermal_diffusivity` | α | 热扩散系数 | Thermal diffusivity | transport | m²/s | λ/(ρ·Cp) |

---

### 密度（Density）

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `density` | ρ | 密度 | Mass density | thermo | kg/m³ | 首选 |
| `molar_density` | ρ_m | 摩尔密度 | Molar density | thermo | mol/m³ | |
| `specific_volume` | v | 比容 | Specific volume | thermo | m³/kg | 1/ρ |
| `excess_volume` | V^E | 超额体积 | Excess molar volume | thermo | m³/mol | 混合物体积行为 |

---

### PVT 数据

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `PVT` | — | PVT 数据 | PVT data | pvt | (T,P,ρ) | 独立建模，见 pvt_series/pvt_point |
| `compressibility_isothermal` | κ_T | 等温压缩系数 | Isothermal compressibility | thermo | 1/Pa | -(1/V)(∂V/∂P)_T |
| `compressibility_adiabatic` | κ_S | 绝热压缩系数 | Adiabatic compressibility | thermo | 1/Pa | |
| `thermal_expansion` | α_P | 热膨胀系数 | Isobaric thermal expansion coefficient | thermo | 1/K | (1/V)(∂V/∂T)_P |

---

### 表面性质

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `surface_tension` | γ | 表面张力 | Surface tension | interfacial | N/m | |
| `interfacial_tension` | γ | 界面张力 | Interfacial tension | interfacial | N/m | |

---

### 输运性质（预留）

| code | symbol | chinese_name | english_name | property_group | default_si_unit | notes |
|------|--------|-------------|--------------|----------------|-----------------|-------|
| `diffusion_coefficient` | D | 扩散系数 | Diffusion coefficient | transport | m²/s | |
| `thermal_diffusivity` | α | 热扩散系数 | Thermal diffusivity | transport | m²/s | |

---

## 相态代码

| code | chinese_name | 说明 |
|------|-------------|------|
| `liquid` | 液相 | 液相区 |
| `vapor` | 蒸汽/气相 | 气相区 |
| `gas` | 气体 | 理想气体区 |
| `supercritical` | 超临界 | 超临界区 |
| `supercritical_fluid` | 超临界流体 | |
| `two_phase` | 两相区 | 气液两相区 |
| `saturated_liquid` | 饱和液体 | 沿饱和线液相 |
| `saturated_vapor` | 饱和蒸汽 | 沿饱和线气相 |
| `subcooled_liquid` | 过冷液体 | 低于饱和温度的液相 |
| `superheated_vapor` | 过热蒸汽 | 高于饱和温度的气相 |
| `solid` | 固体 | 固相 |
| `melting_line` | 熔化线 | 固液平衡 |
| `sublimation_line` | 升华线 | 固气平衡 |

---

## 组成基准代码

| code | 说明 | 备注 |
|------|------|------|
| `mole_fraction` | 摩尔分数 | 优先使用 |
| `mass_fraction` | 质量分数 | 注意与 mole 区分 |
| `volume_fraction` | 体积分数 | 需注明温度条件 |
| `mole_percent` | 摩尔百分数 | = mole_fraction × 100 |
| `mass_percent` | 质量百分数 | = mass_fraction × 100 |

---

## 实验方法参考词汇

### 密度测量
- vibrating tube densitometer
- Archimedes principle
- hydrostatic weighing
- pycnometer
- X-ray densitometry

### 黏度测量
- capillary viscometer (Ubbelohde, Cannon-Fenske)
- rotational viscometer (Couette, Searle)
- falling ball viscometer
- oscillating disc viscometer
- vibro-viscometer

### 比热测量
- differential scanning calorimetry (DSC)
- adiabatic calorimetry
- drop calorimetry
- relaxation calorimetry

### 导热系数测量
- transient hot wire
- steady-state plate method
- laser flash analysis (LFA)
- 3ω method

### PVT 测量
- isothermal PVT measurements
- variable volume PVT cell
- Burnett method
- magnetic suspension densimeter
