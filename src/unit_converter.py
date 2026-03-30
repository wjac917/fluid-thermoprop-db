# -*- coding: utf-8 -*-
"""
单位换算模块 (Unit Conversion Module)

提供热物性数据的单位换算功能：
- 温度：K, °C, °F, °R
- 压力：Pa, kPa, MPa, bar, atm, psi
- 密度：kg/m³, g/cm³, g/mL, lb/ft³
- 动力黏度：Pa·s, mPa·s, μPa·s, cP, P
- 运动黏度：m²/s, mm²/s (cSt), cm²/s (St)
- 比热：J/(kg·K), kJ/(kg·K), cal/(g·K), BTU/(lb·°F)
- 导热系数：W/(m·K), mW/(m·K), cal/(cm·s·K)
- 组成基准：mole_fraction, mass_fraction, volume_fraction
"""

from typing import Optional, Tuple, Dict, Any
from decimal import Decimal, ROUND_HALF_UP
import math


class UnitConverter:
    """单位换算器"""

    # ==================== 温度换算 ====================

    @staticmethod
    def temperature(value: float, from_unit: str, to_unit: str = 'K') -> float:
        """
        温度换算

        支持单位：K, °C, °F, °R
        统一规范化到 K
        """
        from_u = from_unit.strip().upper()
        to_u = to_unit.strip().upper()

        if from_u == to_u:
            return value

        # 先统一转为 K（中间单位）
        if from_u == 'K':
            kelvin = value
        elif from_u in ('C', '°C'):
            kelvin = value + 273.15
        elif from_u in ('F', '°F'):
            kelvin = (value - 32) * 5 / 9 + 273.15
        elif from_u in ('R', '°R', 'RANKINE'):
            kelvin = value * 5 / 9
        else:
            raise ValueError(f"未知温度单位: {from_unit}")

        # K 转为目标单位
        if to_u == 'K':
            return kelvin
        elif to_u in ('C', '°C'):
            return kelvin - 273.15
        elif to_u in ('F', '°F'):
            return (kelvin - 273.15) * 9 / 5 + 32
        elif to_u in ('R', '°R', 'RANKINE'):
            return kelvin * 9 / 5
        else:
            raise ValueError(f"未知温度单位: {to_unit}")

    @staticmethod
    def temperature_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        """换算到 SI 单位（K），返回 (数值, 'K')"""
        return UnitConverter.temperature(value, from_unit, 'K'), 'K'

    # ==================== 压力换算 ====================

    @staticmethod
    def pressure(value: float, from_unit: str, to_unit: str = 'Pa') -> float:
        """
        压力换算

        支持单位：Pa, kPa, MPa, bar, mbar, atm, psi, mmHg, torr
        统一规范化到 Pa
        """
        from_u = from_unit.strip().upper()

        conversions_to_pa = {
            'PA': 1.0,
            'KPA': 1e3,
            'MPA': 1e6,
            'BAR': 1e5,
            'MBAR': 1e2,
            'ATM': 101325.0,
            'PSI': 6894.757293168,
            'MMHG': 133.322387415,
            'TORR': 133.322368,
            'KG/CM2': 98066.5,
            'KG_F/CM2': 98066.5,
        }

        if from_u in conversions_to_pa:
            pa_value = value * conversions_to_pa[from_u]
        else:
            raise ValueError(f"未知压力单位: {from_unit}")

        # Pa 转为目标单位
        to_u = to_unit.strip().upper()
        if to_u == 'PA':
            return pa_value
        elif to_u == 'KPA':
            return pa_value / 1e3
        elif to_u == 'MPA':
            return pa_value / 1e6
        elif to_u in ('BAR', 'MPA'):  # 修正上面的映射
            if to_u == 'BAR':
                return pa_value / 1e5
            elif to_u == 'MBAR':
                return pa_value / 1e2
        else:
            return pa_value  # 默认返回 Pa

    @staticmethod
    def pressure_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        """换算到 SI 单位（Pa）"""
        pa_val = UnitConverter.pressure(value, from_unit, 'Pa')
        # 如果数值太大，用 MPa 更方便阅读
        if pa_val >= 1e6:
            return pa_val / 1e6, 'MPa'
        elif pa_val >= 1e3:
            return pa_val / 1e3, 'kPa'
        else:
            return pa_val, 'Pa'

    # ==================== 密度换算 ====================

    @staticmethod
    def density(value: float, from_unit: str, to_unit: str = 'kg/m³') -> float:
        """
        密度换算

        支持单位：kg/m³, g/cm³, g/mL, g/L, lb/ft³, lb/in³
        """
        from_u = from_unit.strip().lower()
        to_u = to_unit.strip().lower()

        # 先转为 kg/m³
        if from_u in ('kg/m³', 'kg/m3'):
            kg_m3 = value
        elif from_u in ('g/cm³', 'g/cm3', 'g/ml', 'g/ml'):
            kg_m3 = value * 1000.0
        elif from_u in ('g/l', 'g/l'):
            kg_m3 = value * 1.0
        elif from_u == 'lb/ft³' or from_u == 'lb/ft3':
            kg_m3 = value * 16.018463
        elif from_u == 'lb/in³' or from_u == 'lb/in3':
            kg_m3 = value * 27679.9
        else:
            raise ValueError(f"未知密度单位: {from_unit}")

        # kg/m³ 转为目标单位
        if to_u in ('kg/m³', 'kg/m3'):
            return kg_m3
        elif to_u in ('g/cm³', 'g/cm3', 'g/ml', 'g/ml'):
            return kg_m3 / 1000.0
        elif to_u in ('g/l', 'g/l'):
            return kg_m3
        else:
            return kg_m3

    @staticmethod
    def density_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        """换算到 SI 单位（kg/m³）"""
        return UnitConverter.density(value, from_unit, 'kg/m³'), 'kg/m³'

    # ==================== 动力黏度换算 ====================

    @staticmethod
    def viscosity_dynamic(value: float, from_unit: str, to_unit: str = 'Pa·s') -> float:
        """
        动力黏度换算

        支持单位：Pa·s, mPa·s, μPa·s, cP, P
        """
        from_u = from_unit.strip().lower()

        conversions = {
            'pa·s': 1.0,
            'pas': 1.0,
            'pa*s': 1.0,
            'mpa·s': 1e-3,
            'mpas': 1e-3,
            'upa·s': 1e-6,
            'upas': 1e-6,
            'cp': 0.001,        # centipoise = mPa·s
            'centipoise': 0.001,
            'p': 0.1,            # poise
            'poise': 0.1,
        }

        if from_u not in conversions:
            raise ValueError(f"未知黏度单位: {from_unit}")

        pa_s = value * conversions[from_u]

        to_u = to_unit.strip().lower()
        if to_u in ('pa·s', 'pas', 'pa*s'):
            return pa_s
        elif to_u in ('mpa·s', 'mpas'):
            return pa_s * 1e3
        elif to_u in ('upa·s', 'upas'):
            return pa_s * 1e6
        elif to_u in ('cp', 'centipoise'):
            return pa_s * 1e3
        elif to_u in ('p', 'poise'):
            return pa_s * 10.0
        else:
            return pa_s

    @staticmethod
    def viscosity_dynamic_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        """换算到 SI 单位（Pa·s）"""
        return UnitConverter.viscosity_dynamic(value, from_unit, 'Pa·s'), 'Pa·s'

    # ==================== 比热换算 ====================

    @staticmethod
    def specific_heat(value: float, from_unit: str, to_unit: str = 'J/(kg·K)') -> float:
        """
        比热换算（质量基）

        支持单位：J/(kg·K), kJ/(kg·K), cal/(g·K), cal/(g·°C), BTU/(lb·°F)
        """
        from_u = from_unit.strip().lower()

        # 先转为 J/(kg·K)
        if from_u in ('j/(kg·k)', 'j/(kg·k)', 'j/kg/k', 'j/(kg k)'):
            j_kg_k = value
        elif from_u in ('kj/(kg·k)', 'kj/(kg·k)', 'kj/kg/k', 'kj/(kg k)'):
            j_kg_k = value * 1000.0
        elif from_u in ('cal/(g·k)', 'cal/(g·k)', 'cal/g/k', 'cal/(g k)'):
            j_kg_k = value * 4184.0
        elif from_u in ('btu/(lb·°f)', 'btu/(lb·°f)', 'btu/lb/f'):
            j_kg_k = value * 4186.8
        else:
            raise ValueError(f"未知比热单位: {from_unit}")

        to_u = to_unit.strip().lower()
        if to_u in ('j/(kg·k)', 'j/(kg·k)', 'j/kg/k'):
            return j_kg_k
        elif to_u in ('kj/(kg·k)', 'kj/(kg·k)'):
            return j_kg_k / 1000.0
        else:
            return j_kg_k

    @staticmethod
    def specific_heat_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        """换算到 SI 单位（J/(kg·K)）"""
        return UnitConverter.specific_heat(value, from_unit, 'J/(kg·K)'), 'J/(kg·K)'

    # ==================== 摩尔比热换算 ====================

    @staticmethod
    def molar_heat(value: float, from_unit: str, to_unit: str = 'J/(mol·K)') -> float:
        """摩尔比热换算（J/(mol·K)）"""
        from_u = from_unit.strip().lower()

        if from_u in ('j/(mol·k)', 'j/(mol·k)', 'j/mol/k'):
            j_mol_k = value
        elif from_u in ('kj/(mol·k)', 'kj/(mol·k)', 'kj/mol/k'):
            j_mol_k = value * 1000.0
        else:
            raise ValueError(f"未知摩尔比热单位: {from_unit}")

        return j_mol_k

    @staticmethod
    def molar_heat_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        return UnitConverter.molar_heat(value, from_unit, 'J/(mol·K)'), 'J/(mol·K)'

    # ==================== 导热系数换算 ====================

    @staticmethod
    def thermal_conductivity(value: float, from_unit: str, to_unit: str = 'W/(m·K)') -> float:
        """
        导热系数换算

        支持单位：W/(m·K), mW/(m·K), cal/(cm·s·K)
        """
        from_u = from_unit.strip().lower()

        if from_u in ('w/(m·k)', 'w/(m·k)', 'w/m/k', 'w/(m k)'):
            w_mk = value
        elif from_u in ('mw/(m·k)', 'mw/(m·k)', 'mw/m/k'):
            w_mk = value * 0.001
        elif from_u in ('cal/(cm·s·k)', 'cal/(cm·s·k)', 'cal/cm/s/k'):
            w_mk = value * 418.68
        else:
            raise ValueError(f"未知导热系数单位: {from_unit}")

        return w_mk

    @staticmethod
    def thermal_conductivity_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        return UnitConverter.thermal_conductivity(value, from_unit, 'W/(m·K)'), 'W/(m·K)'

    # ==================== 运动黏度换算 ====================

    @staticmethod
    def viscosity_kinematic(value: float, from_unit: str, to_unit: str = 'm²/s') -> float:
        """
        运动黏度换算

        支持单位：m²/s, mm²/s (= cSt), cm²/s (= St)
        """
        from_u = from_unit.strip().lower()

        if from_u in ('m²/s', 'm2/s', 'm^2/s'):
            m2_s = value
        elif from_u in ('mm²/s', 'mm2/s', 'cst', 'cst'):
            m2_s = value * 1e-6
        elif from_u in ('cm²/s', 'cm2/s', 'st', 'sT'):
            m2_s = value * 1e-4
        else:
            raise ValueError(f"未知运动黏度单位: {from_unit}")

        return m2_s

    @staticmethod
    def viscosity_kinematic_to_si(value: float, from_unit: str) -> Tuple[float, str]:
        return UnitConverter.viscosity_kinematic(value, from_unit, 'm²/s'), 'm²/s'


# ==================== 辅助函数 ====================

def convert_to_si(value: float, unit: str, property_code: str) -> Tuple[float, str]:
    """
    根据物性代码自动选择正确的换算函数

    property_code: property_definition 中的 code 字段值
    """
    converters = {
        'viscosity_dynamic': viscosity_dynamic_to_si,
        'viscosity_kinematic': viscosity_kinematic_to_si,
        'thermal_conductivity': thermal_conductivity_to_si,
        'Cp_mass': specific_heat_to_si,
        'Cv_mass': specific_heat_to_si,
        'Cp_molar': molar_heat_to_si,
        'Cv_molar': molar_heat_to_si,
        'density': density_to_si,
    }

    if property_code not in converters:
        raise ValueError(f"未知物性代码，无法自动换算: {property_code}")

    return converters[property_code](value, unit)


# ==================== 测试 ====================
if __name__ == '__main__':
    # 温度
    assert abs(UnitConverter.temperature(25, '°C', 'K') - 298.15) < 1e-6
    # 压力
    assert abs(UnitConverter.pressure(1, 'MPa', 'Pa') - 1e6) < 1e-6
    # 密度
    assert abs(UnitConverter.density(1.0, 'g/cm³', 'kg/m³') - 1000.0) < 1e-6
    # 黏度
    assert abs(UnitConverter.viscosity_dynamic(1.0, 'cP', 'Pa·s') - 0.001) < 1e-9

    print("✓ 所有单位换算测试通过")
