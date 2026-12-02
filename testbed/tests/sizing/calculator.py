import json
import math
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from testbed.registry import TESTS


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    episodes: int = Field(ge=0, strict=True)
    gpu_hours_per_episode: float = Field(ge=0)
    reruns: int = Field(ge=0, strict=True)


class Assumption(BaseModel):
    model_config = ConfigDict(extra="forbid")
    test_id: int = Field(ge=1, le=10)
    model_size_class: str = Field(min_length=1)
    notes: str
    basis: Literal["measured", "assumed"]
    evidence: str = Field(min_length=1)
    scenarios: dict[Literal["low", "base", "high"], Scenario]

    @model_validator(mode="after")
    def ordered_scenarios(self):
        if set(self.scenarios) != {"low", "base", "high"}:
            raise ValueError("Each test requires low, base and high assumptions")
        for field in ("episodes", "gpu_hours_per_episode", "reruns"):
            values = [getattr(self.scenarios[s], field) for s in ("low", "base", "high")]
            if values != sorted(values):
                raise ValueError(f"{field} must be ordered low <= base <= high")
        return self


QUARTER_HOURS = 24 * 365 / 4  # 2,190


class Prices(BaseModel):
    model_config = ConfigDict(extra="allow", allow_inf_nan=False)
    as_of: str
    gpu_per_hour: dict[str, float]
    cpu_server: dict

    @model_validator(mode="after")
    def positive(self):
        if not self.gpu_per_hour or any(not (0 < v < 1000) for v in self.gpu_per_hour.values()):
            raise ValueError("GPU prices must be positive and plausible")
        if not 0 < float(self.cpu_server.get("per_hour", 0)) < 100:
            raise ValueError("CPU server price must be positive and plausible")
        return self


def load_assumptions():
    return json.loads(Path(__file__).with_name("assumptions.json").read_text())


def calculate(assumptions=None):
    raw = assumptions if assumptions is not None else load_assumptions()
    entries = [Assumption.model_validate(t) for t in raw["tests"]]
    if sorted(e.test_id for e in entries) != list(range(1, 11)):
        raise ValueError("Assumptions must include each of the ten tests exactly once")
    rows = []
    for entry in entries:
        hours = {key: s.episodes * s.gpu_hours_per_episode * (1 + s.reruns)
                 for key, s in entry.scenarios.items()}
        if not all(math.isfinite(value) for value in hours.values()):
            raise ValueError("Calculated GPU-hours must be finite")
        rows.append({"test_id": entry.test_id, "name": TESTS[entry.test_id - 1]["name"],
                     "basis": entry.basis, "evidence": entry.evidence,
                     "gpu_hours": hours, "assumptions": entry.model_dump()})
    scenarios = ("low", "base", "high")
    total = {s: sum(r["gpu_hours"][s] for r in rows) for s in scenarios}
    by_basis = {b: {s: sum(r["gpu_hours"][s] for r in rows if r["basis"] == b) for s in scenarios}
                for b in ("measured", "assumed")}
    out = {"basis": "Tests marked measured use measured rates; tests marked assumed are planning estimates. Not funded capacity",
           "formula": "episodes per quarter * GPU-hours per episode * (1 + reruns)",
           "reference_gpu": raw["reference_gpu"], "input": raw, "rows": rows,
           "total_gpu_hours": total, "gpu_hours_by_basis": by_basis,
           "measured_tests": [r["test_id"] for r in rows if r["basis"] == "measured"]}
    if "prices" in raw:
        prices = Prices.model_validate(raw["prices"])
        cpu = float(prices.cpu_server["per_hour"]) * QUARTER_HOURS
        out["cost_per_quarter"] = {
            "as_of": prices.as_of, "currency": raw["prices"].get("currency", "USD"),
            "gpu": {name: {s: round(total[s] * rate, 2) for s in scenarios} for name, rate in prices.gpu_per_hour.items()},
            "cpu_server_always_on": round(cpu, 2), "cpu_server": prices.cpu_server.get("name"),
            "total_with_server": {name: {s: round(total[s] * rate + cpu, 2) for s in scenarios}
                                  for name, rate in prices.gpu_per_hour.items()}}
        out["request"] = (f"Reserve {total['base']:,.1f} GPU-hours per quarter (range {total['low']:,.1f} to {total['high']:,.1f}) "
                          f"plus one always-on CPU server. {by_basis['measured']['base']:,.1f} of the base hours are measured; "
                          f"{by_basis['assumed']['base']:,.1f} are planning assumptions for tests not yet built.")
    return out
