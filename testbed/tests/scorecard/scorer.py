"""v0, needs legal review. Textual coverage is not legal compliance or safety."""
import hashlib
import json
import re
from pathlib import Path
from typing import Literal, Protocol
from pydantic import BaseModel

ROOT = Path(__file__).parent
CHECKLIST = json.loads((ROOT / "checklist.json").read_text())


class Grade(BaseModel):
    status: Literal["covered", "partial", "missing"]
    evidence: str | None = None


class Grader(Protocol):
    """Future model graders implement this interface; no network calls are made here."""
    def grade(self, item: dict, document: str) -> Grade: ...


class KeywordGrader:
    def grade(self, item, document):
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", document) if s.strip()]
        best, best_hits = None, 0
        for sentence in sentences:
            hits = sum(bool(re.search(pattern, sentence, re.I)) for pattern in item["patterns"])
            if hits > best_hits:
                best, best_hits = sentence, hits
        if not best_hits:
            return Grade(status="missing")
        # Avoid treating a plain denial or heading as a substantive commitment.
        negative = re.search(r"\b(no|not|never|without|lack|lacks|missing)\b|\b(?:don't|doesn't|won't)\b", best, re.I)
        covered = best_hits == len(item["patterns"]) and len(best.split()) >= 8 and not negative
        return Grade(status="covered" if covered else "partial", evidence=best)


def score(document: str, name="Submitted framework", grader: Grader | None = None):
    grader = grader or KeywordGrader()
    items = []
    for item in CHECKLIST["items"]:
        grade = grader.grade(item, document)
        if grade.evidence is not None and grade.evidence not in document:
            raise ValueError("Grader evidence must be an exact excerpt of the submitted document")
        if grade.status != "missing" and not grade.evidence:
            raise ValueError("Covered and partial grades require evidence")
        items.append({k: v for k, v in item.items() if k != "patterns"} | grade.model_dump())
    covered = sum(i["status"] == "covered" for i in items)
    partial = sum(i["status"] == "partial" for i in items)
    return {"name": name, "checklist_version": CHECKLIST["version"], "label": CHECKLIST["label"],
            "document_sha256": hashlib.sha256(document.encode()).hexdigest(), "items": items,
            "covered": covered, "partial": partial, "missing": len(items) - covered - partial,
            "total": len(items), "coverage_percent": round(100 * covered / len(items), 2),
            "weighted_percent": round(100 * (covered + 0.5 * partial) / len(items), 2),
            "review_ready": covered == len(items), "legal_compliance": "not assessed"}


def run_fixtures():
    return {"synthetic": True, "rows": [score(p.read_text(), f"Framework {p.stem[-1]}")
                                        for p in sorted((ROOT / "fixtures").glob("*.md"))]}
