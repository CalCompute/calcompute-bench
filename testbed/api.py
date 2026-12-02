"""Local single-process prototype; start with make run, never bind to a public interface."""
from pathlib import Path
from threading import BoundedSemaphore
from typing import Literal
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from testbed import bench_board
from testbed.registry import TESTS
from testbed.runner import RunRequest, execute
from testbed.store import Store


def create_app(db_path=None):
    app = FastAPI(title='CalCompute Safety Testbed', version='0.1.0')
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=['localhost', '127.0.0.1', '[::1]', 'testserver'])
    store = Store(db_path)
    app.state.store = store
    # At most one local background run. No queue broker or restart recovery yet.
    capacity = BoundedSemaphore(1)

    @app.get('/api/tests')
    def tests():
        return {'tests': TESTS, 'basis': 'Report pages; access, timing and status are team judgment'}

    @app.get('/api/leaderboards/{board}')
    def leaderboard(board: Literal['scorecard', 'containment', 'sizing', 'rnd'],
                    attacker: Literal['scripted', 'agent', 'swarm'] = 'scripted'):
        test_id = {'scorecard': 1, 'containment': 2, 'sizing': 4, 'rnd': 3}[board]
        if board == 'containment' and attacker == 'agent':
            found = bench_board.board()
            if found:
                return found
        run = store.latest(test_id, attacker if test_id == 2 else None)
        if run is None:
            return {'available': False, 'board': board, 'attacker': attacker,
                    'reason': 'No completed local run for this selection. Inline UI examples remain illustrative.'}
        return {'available': True, 'board': board, 'run_id': run['id'], 'attacker': run['attacker'],
                'label': 'Prototype run, local', 'run_date': run['finished_at'], 'result': run['result']}

    @app.post('/api/runs', status_code=202)
    def start(payload: RunRequest, background: BackgroundTasks, request: Request):
        # Reject cross-site browser submissions to this unauthenticated local service.
        origin = request.headers.get('origin')
        if origin and origin != str(request.base_url).rstrip('/'):
            raise HTTPException(403, 'Cross-origin run requests are disabled')
        if not capacity.acquire(blocking=False):
            raise HTTPException(409, 'A local run is already active; wait for completion')
        try:
            run_id = store.create(payload.test_id, payload.model_dump(), payload.attacker if payload.test_id == 2 else None)
        except Exception:
            capacity.release()
            raise

        def work():
            try:
                execute(store, run_id, payload)
            finally:
                capacity.release()

        background.add_task(work)
        return {'id': run_id, 'status': 'queued', 'url': f'/api/runs/{run_id}'}

    @app.get('/api/runs/{run_id}')
    def run(run_id: str):
        found = store.get(run_id)
        if found is None:
            raise HTTPException(404, 'Run not found')
        return found

    @app.get('/api/bench/latest')
    def bench_latest():
        found = bench_board.board()
        if found is None:
            raise HTTPException(404, 'No full bench run yet')
        return found

    @app.get('/api/{unknown:path}', include_in_schema=False)
    def unknown_api(unknown: str):
        raise HTTPException(404, 'API route not found')

    web = Path(__file__).resolve().parent.parent / 'web'
    app.mount('/', StaticFiles(directory=web, html=True), name='web')
    return app


app = create_app()
