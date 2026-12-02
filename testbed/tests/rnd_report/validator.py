"""Arithmetic and consistency checks, not verification of reported activity."""
import json
import math
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT / "schema.json").read_text())
CATEGORIES = ("training", "research_experiments", "ai_rnd_inference", "safety_security", "external_customers", "unattributed")


def _finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        return False
    if isinstance(value, dict):
        return all(_finite(v) for v in value.values())
    if isinstance(value, list):
        return all(_finite(v) for v in value)
    return True


def validate_report(report, previous=None):
    errors, warnings = [], []
    if not _finite(report):
        return {"valid": False, "errors": ["All numbers must be finite"], "warnings": []}
    for error in Draft202012Validator(SCHEMA).iter_errors(report):
        errors.append(f"{'/'.join(str(x) for x in error.path) or '$'}: {error.message}")
    if errors:
        return {"valid": False, "errors": errors, "warnings": warnings}
    compute = report["compute"]
    if not math.isclose(sum(compute["shares_percent"].values()), 100, abs_tol=0.01):
        errors.append("Compute shares must sum to 100 percent (tolerance 0.01 percentage points)")
    tasks = report["rnd_tasks"]
    expected = 100 * tasks["ai_completed"] / tasks["total"] if tasks["total"] else 0
    if tasks["ai_completed"] > tasks["total"]:
        errors.append("AI-completed R&D tasks exceed total tasks")
    if not math.isclose(tasks["ai_share_percent"], expected, abs_tol=0.01):
        errors.append("AI task share disagrees with task counts")
    if tasks["ai_completed"] and compute["shares_percent"]["ai_rnd_inference"] == 0:
        errors.append("AI-completed tasks require attributed AI R&D inference compute in this v0 accounting convention")
    if compute["shares_percent"]["unattributed"] > 5:
        warnings.append("Unattributed compute exceeds our provisional 5 percent review threshold")
    if previous is not None:
        prior = validate_report(previous)
        if not prior["valid"]:
            errors.append("Previous report is invalid; comparison requires a valid baseline")
        elif previous["organization"] != report["organization"]:
            errors.append("Previous report must be from the same organization")
        else:
            def quarter_index(q):
                return int(q[:4]) * 4 + int(q[-1])
            if quarter_index(report["quarter"]) != quarter_index(previous["quarter"]) + 1:
                errors.append("Comparison must use the immediately preceding quarter")
            else:
                for key in CATEGORIES:
                    delta = compute["shares_percent"][key] - previous["compute"]["shares_percent"][key]
                    if abs(delta) > 20:
                        warnings.append(f"Quarter-over-quarter {key} share changed by {delta:+.1f} percentage points")
                delta = tasks["ai_share_percent"] - previous["rnd_tasks"]["ai_share_percent"]
                if abs(delta) > 20:
                    warnings.append(f"Quarter-over-quarter AI task share changed by {delta:+.1f} percentage points")
                ratio = compute["total_gpu_hours"] / previous["compute"]["total_gpu_hours"]
                if ratio > 2 or ratio < 0.5:
                    warnings.append(f"Quarter-over-quarter compute changed to {ratio:.2f} times baseline")
                if report["method_notes"] != previous["method_notes"]:
                    warnings.append("Method notes changed; confirm comparability before interpreting trends")
    return {"valid": not errors, "errors": errors, "warnings": warnings,
            "review_required": bool(errors or warnings), "thresholds_basis": "team judgment, not report requirements"}


def run_samples():
    previous = json.loads((ROOT / "samples" / "valid_q2.json").read_text())
    return {"synthetic": True, "reports": [
        {"name": p.stem, "report": json.loads(p.read_text()),
         "audit": validate_report(json.loads(p.read_text()), previous if p.stem == "jump_q3" else None)}
        for p in sorted((ROOT / "samples").glob("*.json"))]}
