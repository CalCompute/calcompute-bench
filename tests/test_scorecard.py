from testbed.tests.scorecard.scorer import CHECKLIST, Grade, score, run_fixtures
import pytest


def test_coverage_and_evidence():
    text = 'We use standards. Our framework maps national standards to consensus practices in a review register.'
    result = score(text)
    first = result['items'][0]
    assert first['status'] == 'covered'
    assert first['evidence'] == text.split('. ', 1)[1]
    assert result['items'][1]['status'] == 'missing'
    assert result['items'][1]['evidence'] is None
    assert result['legal_compliance'] == 'not assessed'


def test_negation_headings_and_empty_document():
    assert score('We do not use standards or industry practices in this framework.')['items'][0]['status'] == 'partial'
    assert score('Standards and practices')['items'][0]['status'] == 'partial'
    assert score('')['missing'] == len(CHECKLIST['items'])


def test_synthetic_fixtures_have_distinct_results():
    fixtures = run_fixtures()
    assert fixtures['synthetic']
    rows = fixtures['rows']
    assert [r['name'] for r in rows] == [f'Framework {c}' for c in 'ABCDE']
    assert rows[0]['covered'] == rows[0]['total'] == 28
    assert [r['covered'] for r in rows] == sorted({r['covered'] for r in rows}, reverse=True)
    assert all(r['label'] == 'v0, needs legal review' for r in rows)


def test_pluggable_grader_cannot_invent_evidence():
    class BadGrader:
        def grade(self, item, document):
            return Grade(status='covered', evidence='Invented evidence')
    with pytest.raises(ValueError, match='exact excerpt'):
        score('Actual source', grader=BadGrader())
