# -*- coding: utf-8 -*-
"""单位换算测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from unit_converter import UnitConverter


class TestTemperature:
    def test_k_to_c(self):
        assert abs(UnitConverter.temperature(298.15, 'K', '°C') - 25.0) < 1e-6

    def test_c_to_k(self):
        assert abs(UnitConverter.temperature(25, '°C', 'K') - 298.15) < 1e-6

    def test_f_to_k(self):
        assert abs(UnitConverter.temperature(77, '°F', 'K') - 298.15) < 1e-3

    def test_round_trip(self):
        original = 350.0
        k = UnitConverter.temperature(original, 'K', 'K')
        assert abs(k - original) < 1e-9


class TestPressure:
    def test_mpa_to_pa(self):
        assert abs(UnitConverter.pressure(1.0, 'MPa', 'Pa') - 1e6) < 1e-6

    def test_bar_to_kpa(self):
        assert abs(UnitConverter.pressure(1.0, 'bar', 'kPa') - 100.0) < 1e-6

    def test_atm_to_pa(self):
        assert abs(UnitConverter.pressure(1.0, 'atm', 'Pa') - 101325.0) < 1e-3


class TestDensity:
    def test_g_cm3_to_kg_m3(self):
        assert abs(UnitConverter.density(1.0, 'g/cm³', 'kg/m³') - 1000.0) < 1e-6

    def test_lb_ft3_to_kg_m3(self):
        result = UnitConverter.density(62.428, 'lb/ft³', 'kg/m³')
        assert abs(result - 1000.0) < 0.1  # 水的密度


class TestViscosity:
    def test_cp_to_pas(self):
        assert abs(UnitConverter.viscosity_dynamic(1.0, 'cP', 'Pa·s') - 0.001) < 1e-9

    def test_mpas_to_pas(self):
        assert abs(UnitConverter.viscosity_dynamic(1.0, 'mPa·s', 'Pa·s') - 0.001) < 1e-9


class TestSpecificHeat:
    def test_kj_kgk_to_j_kgk(self):
        assert abs(UnitConverter.specific_heat(4.2, 'kJ/(kg·K)', 'J/(kg·K)') - 4200.0) < 1e-3


class TestThermalConductivity:
    def test_mw_to_w(self):
        result = UnitConverter.thermal_conductivity(100.0, 'mW/(m·K)', 'W/(m·K)')
        assert abs(result - 0.1) < 1e-9


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
