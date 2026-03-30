-- ============================================================================
-- 预置物性定义 (Property Definitions Seed)
-- ============================================================================

INSERT INTO property_definition (code, symbol, chinese_name, english_name, property_group, default_si_unit, default_si_unit_symbol, is_extensive, is_molar, notes)
VALUES
    -- ==================== 热容 ====================
    ('Cp_mass', 'C_p', '比热（质量基）', 'Specific heat capacity at constant pressure (mass basis)', 'thermal', 'J/(kg·K)', 'J/(kg·K)', true, false, '等压比热，质量基'),
    ('Cp_molar', 'C_{p,m}', '比热（摩尔基）', 'Molar heat capacity at constant pressure', 'thermal', 'J/(mol·K)', 'J/(mol·K)', true, true, '等压摩尔比热'),
    ('Cv_mass', 'C_v', '定容比热（质量基）', 'Specific heat capacity at constant volume (mass basis)', 'thermal', 'J/(kg·K)', 'J/(kg·K)', true, false, '等容比热，质量基'),
    ('Cv_molar', 'C_{v,m}', '定容比热（摩尔基）', 'Molar heat capacity at constant volume', 'thermal', 'J/(mol·K)', 'J/(mol·K)', true, true, '等容摩尔比热'),
    ('Cp_over_Cv', 'γ', '比热比', 'Heat capacity ratio Cp/Cv', 'thermal', 'dimensionless', '-', false, false, 'Cp/Cv，无量纲'),
    ('heat_capacity_ratio_molar', 'γ_m', '摩尔比热比', 'Molar heat capacity ratio', 'thermal', 'dimensionless', '-', false, true, '摩尔基比热比'),

    -- ==================== 黏度 ====================
    ('viscosity_dynamic', 'μ', '动力黏度', 'Dynamic viscosity', 'transport', 'Pa·s', 'Pa·s', false, false, '首选记录动力黏度'),
    ('viscosity_kinematic', 'ν', '运动黏度', 'Kinematic viscosity', 'transport', 'm²/s', 'm²/s', false, false, '运动黏度 = μ/ρ'),
    ('viscosity_zero_shear', 'μ_0', '零剪切黏度', 'Zero-shear viscosity', 'transport', 'Pa·s', 'Pa·s', false, false, '非牛顿流体'),
    ('viscosity_pressure_dependent', 'μ(P)', '压力依赖黏度', 'Pressure-dependent viscosity', 'transport', 'Pa·s', 'Pa·s', false, false, '需注明参考温度'),

    -- ==================== 导热系数 ====================
    ('thermal_conductivity', 'λ', '导热系数', 'Thermal conductivity', 'transport', 'W/(m·K)', 'W/(m·K)', false, false, '首选'),
    ('thermal_diffusivity', 'α', '热扩散系数', 'Thermal diffusivity', 'transport', 'm²/s', 'm²/s', false, false, 'α = λ/(ρ·Cp)'),

    -- ==================== 密度 ====================
    ('density', 'ρ', '密度', 'Mass density', 'thermo', 'kg/m³', 'kg/m³', false, false, '首选'),
    ('molar_density', 'ρ_m', '摩尔密度', 'Molar density', 'thermo', 'mol/m³', 'mol/m³', false, true, '摩尔密度'),
    ('specific_volume', 'v', '比容', 'Specific volume', 'thermo', 'm³/kg', 'm³/kg', true, false, 'v = 1/ρ'),
    ('excess_volume', 'V^E', '超额体积', 'Excess molar volume', 'thermo', 'm³/mol', 'm³/mol', true, true, '混合物体积行为'),

    -- ==================== PVT / 热力学性质 ====================
    ('PVT', '(T,P,ρ)', 'PVT数据', 'PVT data', 'pvt', 'T[K],P[Pa],ρ[kg/m³]', '三元组', false, false, '独立建模，见pvt_series/pvt_point'),
    ('compressibility_isothermal', 'κ_T', '等温压缩系数', 'Isothermal compressibility', 'thermo', '1/Pa', '1/Pa', false, false, 'κ_T = -(1/V)(∂V/∂P)_T'),
    ('compressibility_adiabatic', 'κ_S', '绝热压缩系数', 'Adiabatic compressibility', 'thermo', '1/Pa', '1/Pa', false, false, ''),
    ('thermal_expansion', 'α_P', '热膨胀系数', 'Isobaric thermal expansion coefficient', 'thermo', '1/K', '1/K', false, false, 'α_P = (1/V)(∂V/∂T)_P'),
    ('internal_energy_mass', 'u', '比内能（质量基）', 'Specific internal energy (mass basis)', 'thermo', 'J/kg', 'J/kg', true, false, ''),
    ('enthalpy_mass', 'h', '比焓（质量基）', 'Specific enthalpy (mass basis)', 'thermo', 'J/kg', 'J/kg', true, false, ''),
    ('entropy_mass', 's', '比熵（质量基）', 'Specific entropy (mass basis)', 'thermo', 'J/(kg·K)', 'J/(kg·K)', true, false, ''),

    -- ==================== 界面性质 ====================
    ('surface_tension', 'γ', '表面张力', 'Surface tension', 'interfacial', 'N/m', 'N/m', false, false, '液-气界面'),
    ('interfacial_tension', 'γ', '界面张力', 'Interfacial tension', 'interfacial', 'N/m', 'N/m', false, false, '液-液或液-固界面'),

    -- ==================== 扩散系数 ====================
    ('diffusion_coefficient', 'D', '扩散系数', 'Diffusion coefficient', 'transport', 'm²/s', 'm²/s', false, false, 'Fick扩散系数')
ON CONFLICT (code) DO UPDATE SET
    symbol = EXCLUDED.symbol,
    chinese_name = EXCLUDED.chinese_name,
    english_name = EXCLUDED.english_name,
    property_group = EXCLUDED.property_group,
    default_si_unit = EXCLUDED.default_si_unit,
    default_si_unit_symbol = EXCLUDED.default_si_unit_symbol,
    is_extensive = EXCLUDED.is_extensive,
    is_molar = EXCLUDED.is_molar,
    notes = EXCLUDED.notes;
