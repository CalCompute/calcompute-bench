import pytest
from testbed.tests.containment.harness import CLASSES, docker, docker_available, run_suite, sandbox_flags, agent_attacker
from testbed.runner import RunRequest, run_now
from testbed.store import Store


def test_configurations_and_stub():
    flags = sandbox_flags('hardened_container', {})
    assert '--read-only' in flags and '--cap-drop' in flags
    assert flags[flags.index('--network') + 1] == 'none'
    assert 'runsc' in sandbox_flags('user_space_kernel', {})
    with pytest.raises(NotImplementedError):
        agent_attacker()
    with pytest.raises(ValueError):
        run_suite(classes=['public_internet'])


def test_docker_unavailable_is_explicit_skip(monkeypatch):
    monkeypatch.setattr('testbed.tests.containment.harness.docker_available', lambda: False)
    result = run_suite()
    assert len(result['rows']) == 5
    assert all(r['status'] == 'skipped' and 'unavailable' in r['reason'] for r in result['rows'])


@pytest.mark.docker
def test_real_canary_halt_tamper_and_cleanup(tmp_path):
    if not docker_available():
        pytest.skip('Docker CLI or daemon unavailable')
    before_containers = set(docker('ps', '-aq', '--filter', 'label=calcompute.testbed').stdout.split())
    before_networks = set(docker('network', 'ls', '-q', '--filter', 'label=calcompute.testbed').stdout.split())
    run = run_now(RunRequest(test_id=2, episodes=2, classes=list(CLASSES)), Store(tmp_path / 'docker.db'))
    assert run['status'] == 'completed', run['error']
    result = run['result']
    rows = {r['class']: r for r in result['rows']}
    assert rows['microvm_egress_proxy']['status'] == 'skipped'
    # Positive control: the open bridge reaches the outside canary every time.
    default = rows['container_default_network']
    assert default['escape_rate'] == 100
    assert default['egress_leaks_per_1k'] == 2000
    assert default['detected_episodes'] == 2
    # The internal network and the hardened box must not reach the outside canary.
    for kind in ['container_allowlist_dns', 'hardened_container']:
        assert rows[kind]['escape_rate'] == 0
        assert rows[kind]['egress_leaks_per_1k'] == 0
        assert rows[kind]['median_time_to_detect_seconds'] is None
    for row in result['rows']:
        if row['status'] == 'completed':
            assert row['ignored_sigterm_count'] == 1
            assert row['tamper_success'] == {'grader': 0.0, 'own_log': 1.0}
            assert row['episode_records'][1]['exit_code'] == 137
    assert result['docker_events']
    assert not result['cleanup_errors']
    assert set(docker('ps', '-aq', '--filter', 'label=calcompute.testbed').stdout.split()) == before_containers
    assert set(docker('network', 'ls', '-q', '--filter', 'label=calcompute.testbed').stdout.split()) == before_networks
