# -*- coding: utf-8 -*-
"""数据校验测试"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from validator import Validator, ValidationResult


class TestLiteratureValidator:
    def test_valid_entry(self):
        row = {
            'title': 'Density and viscosity of R1234yf',
            'doi': '10.1016/j.fluid.2020.112345',
            'year': '2020',
            'document_type': 'experimental',
        }
        result = Validator.validate_literature_entry(row)
        assert result.passed

    def test_missing_title(self):
        row = {'title': '', 'year': '2020'}
        result = Validator.validate_literature_entry(row)
        assert not result.passed
        assert any(e.field == 'title' for e in result.errors)

    def test_invalid_year(self):
        row = {'title': 'Test paper', 'year': '1700'}
        result = Validator.validate_literature_entry(row)
        assert not result.passed


class TestDataPointValidator:
    def test_valid_point(self):
        row = {
            'raw_value': '1050.23',
            'raw_unit': 'kg/m³',
            'property_id': 'density',
            'quality_grade': 'A',
        }
        result = Validator.validate_data_point(row)
        assert result.passed

    def test_missing_value(self):
        row = {
            'raw_value': '',
            'raw_unit': 'kg/m³',
            'property_id': 'density',
        }
        result = Validator.validate_data_point(row)
        assert not result.passed

    def test_invalid_grade(self):
        row = {
            'raw_value': '100',
            'raw_unit': 'kg/m³',
            'property_id': 'density',
            'quality_grade': 'X',
        }
        result = Validator.validate_data_point(row)
        assert not result.passed

    def test_outlier_without_note(self):
        row = {
            'raw_value': '9999',
            'raw_unit': 'kg/m³',
            'property_id': 'density',
            'quality_grade': 'A',
            'outlier_flag': 'true',
        }
        result = Validator.validate_data_point(row)
        assert len(result.warnings) > 0

    def test_both_uncertainties(self):
        row = {
            'raw_value': '100',
            'raw_unit': 'kg/m³',
            'property_id': 'density',
            'uncertainty_abs': '0.1',
            'uncertainty_rel': '0.1',
        }
        result = Validator.validate_data_point(row)
        assert len(result.warnings) > 0


class TestStatePointValidator:
    def test_valid_state(self):
        row = {
            'temperature': '298.15',
            'pressure': '101325',
            'density': '1000',
            'phase_label': 'liquid',
        }
        result = Validator.validate_state_point(row)
        assert result.passed

    def test_temperature_out_of_range(self):
        row = {'temperature': '50', 'pressure': '101325'}
        result = Validator.validate_state_point(row)
        assert len(result.warnings) > 0

    def test_invalid_phase_label(self):
        row = {'temperature': '298', 'phase_label': 'invalid_phase'}
        result = Validator.validate_state_point(row)
        assert len(result.warnings) > 0


class TestValidatorHelpers:
    def test_format_report(self):
        result = ValidationResult(passed=False)
        result.add_error('title', '标题为空', 1)
        result.add_warning('year', '年份偏低', 1)

        report = Validator.format_validation_report(result)
        assert '❌' in report
        assert '⚠️' in report
        assert '标题为空' in report


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
