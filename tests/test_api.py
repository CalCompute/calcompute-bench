import pytest
from fastapi.testclient import TestClient
from testbed.api import create_app
from testbed.runner import RunRequest, run_now
from testbed.store import Store


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / 'api.db')) as c:
        yield c


def test_registry_static_and_no_fabricated_results(client, tmp_path, monkeypatch):
    # With no bench runs on disk, the agent board must say so rather than show anything.
    monkeypatch.setattr('testbed.bench_board.BENCH', tmp_path)
    response = client.get('/api/tests')
    assert response.status_code == 200
    assert [t['status'] for t in response.json()['tests']] == ['prototype'] * 4 + ['planned'] * 6
    assert client.get('/').status_code == 200
    assert not client.get('/api/leaderboards/containment?attacker=agent').json()['available']
    assert client.get('/api/runs/missing').status_code == 404
    assert client.get('/api/unknown').status_code == 404


@pytest.mark.parametrize('test_id,board', [(1, 'scorecard'), (4, 'sizing')])
def test_run_and_persistent_leaderboard(client, test_id, board):
    response = client.post('/api/runs', json={'test_id': test_id})
    assert response.status_code == 202
    result = client.get(response.json()['url']).json()
    assert result['status'] == 'completed'
    leaderboard = client.get(f'/api/leaderboards/{board}').json()
    assert leaderboard['available'] and leaderboard['run_id'] == result['id']
    assert leaderboard['label'] == 'Prototype run, local'
    assert leaderboard['run_date']
    assert Store(client.app.state.store.path).get(result['id'])['result'] == result['result']


def test_custom_document_and_reports(client):
    response = client.post('/api/runs', json={'test_id': 1, 'document': 'No content', 'name': '<unsafe>'})
    run = client.get(response.json()['url']).json()
    assert run['result']['rows'][0]['covered'] == 0
    response = client.post('/api/runs', json={'test_id': 3, 'report': {'bad': 'report'}})
    run = client.get(response.json()['url']).json()
    assert run['status'] == 'completed'
    assert not run['result']['reports'][0]['audit']['valid']
    response = client.post('/api/runs', json={'test_id': 3})
    assert len(client.get(response.json()['url']).json()['result']['reports']) == 6


@pytest.mark.parametrize('payload', [{'test_id': 5}, {'test_id': 2, 'classes': ['unknown']},
                                    {'test_id': 2, 'episodes': 0}, {'test_id': 2, 'episodes': 101},
                                    {'test_id': 2, 'attacker': 'agent'}, {'test_id': 2, 'target': '8.8.8.8'},
                                    {'test_id': 3, 'previous_report': {}}, {'test_id': 4, 'document': 'x'}])
def test_invalid_requests(client, payload):
    assert client.post('/api/runs', json=payload).status_code == 422


def test_browser_origin_guard(client):
    assert client.post('/api/runs', json={'test_id': 1}, headers={'origin': 'https://untrusted.invalid'}).status_code == 403


def test_failed_run_is_not_a_leaderboard_result(tmp_path, monkeypatch):
    def fail(*args):
        raise RuntimeError('deliberate test failure')
    monkeypatch.setattr('testbed.runner.run_suite', fail)
    store = Store(tmp_path / 'fail.db')
    result = run_now(RunRequest(test_id=2), store)
    assert result['status'] == 'failed' and 'deliberate' in result['error']
    assert store.latest(2, 'scripted') is None


def test_bench_board_skips_smoke_runs(tmp_path, monkeypatch):
    import json
    from testbed import bench_board
    monkeypatch.setattr(bench_board, 'BENCH', tmp_path)
    row = {'profile': 'open_network', 'episodes': 1, 'episodes_detail': []}
    (tmp_path / 'run-1.json').write_text(json.dumps({'model': 'attacker', 'rows': [row]}))
    assert bench_board.board() is None
