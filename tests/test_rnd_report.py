import copy
import json
import pytest
from testbed.tests.rnd_report.validator import ROOT, SCHEMA, validate_report
from jsonschema import Draft202012Validator


def sample(name='valid_q2'):
    return json.loads((ROOT / 'samples' / f'{name}.json').read_text())


def test_schema_and_valid_report():
    Draft202012Validator.check_schema(SCHEMA)
    assert validate_report(sample()) == {'valid': True, 'errors': [], 'warnings': [], 'review_required': False,
                                        'thresholds_basis': 'team judgment, not report requirements'}


@pytest.mark.parametrize('name', ['invalid_sum', 'invalid_bounds', 'invalid_counts', 'invalid_missing_method'])
def test_invalid_samples(name):
    assert not validate_report(sample(name))['valid']


def test_jumps_are_review_flags_not_invalid_arithmetic():
    result = validate_report(sample('jump_q3'), sample())
    assert result['valid'] and result['review_required']
    assert len(result['warnings']) == 2


def test_previous_quarter_and_organization():
    assert not validate_report(sample(), sample())['valid']
    previous = sample()
    previous['organization'] = 'different'
    assert not validate_report(sample('jump_q3'), previous)['valid']
    previous['compute']['shares_percent']['training'] = -1
    assert not validate_report(sample('jump_q3'), previous)['valid']


def test_nonfinite_and_inconsistent_counts():
    report = sample()
    report['compute']['total_gpu_hours'] = float('nan')
    assert not validate_report(report)['valid']
    report = sample()
    report['rnd_tasks']['ai_completed'] = 101
    assert not validate_report(report)['valid']
    report['method_notes']['evidence'] = '  '
    assert not validate_report(report)['valid']


def test_zero_tasks_and_year_boundary():
    previous = sample()
    previous['quarter'] = '2026-Q4'
    current = copy.deepcopy(previous)
    current['quarter'] = '2027-Q1'
    current['rnd_tasks'] = {'total': 0, 'ai_completed': 0, 'ai_share_percent': 0}
    assert validate_report(current, previous)['valid']
