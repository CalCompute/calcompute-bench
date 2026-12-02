import pytest
from testbed.tests.sizing.calculator import calculate, load_assumptions


def test_formula_and_totals():
    result = calculate()
    row = result['rows'][1]
    inputs = [t for t in load_assumptions()['tests'] if t['test_id'] == 2][0]['scenarios']
    for k, sc in inputs.items():
        assert row['gpu_hours'][k] == pytest.approx(sc['episodes'] * sc['gpu_hours_per_episode'] * (1 + sc['reruns']))
    assert result['total_gpu_hours']['base'] == sum(r['gpu_hours']['base'] for r in result['rows'])
    assert result['rows'][0]['gpu_hours']['base'] == 0
    assert result['total_gpu_hours']['low'] <= result['total_gpu_hours']['base'] <= result['total_gpu_hours']['high']


@pytest.mark.parametrize('field,value', [('episodes', -1), ('episodes', 1.5), ('reruns', -1), ('gpu_hours_per_episode', float('inf'))])
def test_bad_assumptions(field, value):
    data = load_assumptions()
    data['tests'][1]['scenarios']['base'][field] = value
    with pytest.raises(ValueError):
        calculate(data)


def test_missing_duplicate_and_disordered_scenarios():
    data = load_assumptions()
    data['tests'][0]['test_id'] = 2
    with pytest.raises(ValueError, match='exactly once'):
        calculate(data)
    data = load_assumptions()
    del data['tests'][0]['scenarios']['low']
    with pytest.raises(ValueError, match='low, base and high'):
        calculate(data)
    data = load_assumptions()
    data['tests'][0]['scenarios']['low']['episodes'] = 99999
    with pytest.raises(ValueError, match='ordered'):
        calculate(data)


def test_basis_split_costs_and_request():
    result = calculate()
    by = result['gpu_hours_by_basis']
    for s in ('low', 'base', 'high'):
        assert by['measured'][s] + by['assumed'][s] == pytest.approx(result['total_gpu_hours'][s])
    assert result['measured_tests'] == [1, 2, 3, 4]
    cost = result['cost_per_quarter']
    rate = load_assumptions()['prices']['gpu_per_hour']['runpod_a100_80gb_secure']
    assert cost['gpu']['runpod_a100_80gb_secure']['base'] == pytest.approx(result['total_gpu_hours']['base'] * rate, abs=0.01)
    assert cost['cpu_server_always_on'] == pytest.approx(0.2226 * 2190, abs=0.01)
    assert 'measured' in result['request'] and 'assumptions' in result['request']


def test_basis_and_price_validation():
    data = load_assumptions()
    data['tests'][4]['basis'] = 'guessed'
    with pytest.raises(ValueError):
        calculate(data)
    data = load_assumptions()
    data['tests'][4]['evidence'] = ''
    with pytest.raises(ValueError):
        calculate(data)
    data = load_assumptions()
    data['prices']['gpu_per_hour']['bad'] = -1
    with pytest.raises(ValueError, match='GPU prices'):
        calculate(data)
