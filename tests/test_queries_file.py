"""Checks the labelled query file, including the 10 queries you add."""
from retrieval.metrics import load_queries
from retrieval.search import load_notices

DOC_IDS = {n["doc_id"] for n in load_notices()}
ROLES = {"student", "faculty"}


def test_queries_are_well_formed():
    qs = load_queries()
    qids = [q["qid"] for q in qs]
    assert len(qids) == len(set(qids)), "duplicate qid"
    for q in qs:
        assert q["query"].strip(), q["qid"]
        assert q["user_role"] in ROLES, q["qid"]
        assert isinstance(q["relevant"], list), q["qid"]
        assert set(q["relevant"]) <= DOC_IDS, f"{q['qid']} labels a notice that does not exist"
        assert q.get("slice"), q["qid"]

