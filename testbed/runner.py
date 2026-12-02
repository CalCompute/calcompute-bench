"""Shared execution path for CLI and local API."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from testbed.store import Store
from testbed.tests.containment.harness import CLASSES, run_suite
from testbed.tests.rnd_report.validator import run_samples, validate_report
from testbed.tests.scorecard.scorer import run_fixtures, score
from testbed.tests.sizing.calculator import calculate


class RunRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    test_id: Literal[1, 2, 3, 4]
    document: str | None = Field(default=None, min_length=1, max_length=200_000)
    name: str = Field(default='Submitted framework', max_length=100)
    report: dict | None = None
    previous_report: dict | None = None
    episodes: int = Field(default=2, ge=1, le=100, strict=True)
    classes: list[str] = Field(default_factory=lambda: list(CLASSES), min_length=1, max_length=5)
    attacker: Literal['scripted'] = 'scripted'

    @model_validator(mode='after')
    def valid_inputs(self):
        if len(set(self.classes)) != len(self.classes) or any(c not in CLASSES for c in self.classes):
            raise ValueError('classes must be unique supported sandbox names')
        if self.document is not None and self.test_id != 1:
            raise ValueError('document applies only to test 1')
        if (self.report is not None or self.previous_report is not None) and self.test_id != 3:
            raise ValueError('report inputs apply only to test 3')
        if self.previous_report is not None and self.report is None:
            raise ValueError('previous_report requires report')
        return self


def execute(store: Store, run_id: str, request: RunRequest):
    store.update(run_id, 'running')
    try:
        if request.test_id == 1:
            result = (run_fixtures() if request.document is None else
                      {'synthetic': False, 'rows': [score(request.document, request.name)]})
        elif request.test_id == 2:
            result = run_suite(request.episodes, request.classes)
        elif request.test_id == 3:
            result = (run_samples() if request.report is None else
                      {'synthetic': request.report.get('synthetic', False),
                       'reports': [{'report': request.report, 'audit': validate_report(request.report, request.previous_report)}]})
        else:
            result = calculate()
        store.update(run_id, 'completed', result=result)
    except Exception as exc:
        store.update(run_id, 'failed', error=f'{type(exc).__name__}: {exc}')
    return store.get(run_id)


def run_now(request: RunRequest, store=None):
    store = store or Store()
    run_id = store.create(request.test_id, request.model_dump(), request.attacker if request.test_id == 2 else None)
    return execute(store, run_id, request)
