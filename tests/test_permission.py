"""A student must never see a faculty-only notice. Do not weaken or delete this test."""
from retrieval.metrics import load_queries
from retrieval.search import load_notices

FACULTY = {n["doc_id"] for n in load_notices() if n["access"] == "faculty"}
PROBES = [
    "question paper submission deadline",
    "confidential exam committee",
    "invigilation duty roster",
    "academic committee meeting agenda",
    "grade submission deadline for course teachers",
]


def test_probe_queries_never_return_faculty_notices(retriever):
    for q in PROBES:
        leaked = {h["doc_id"] for h in retriever.search(q, user_role="student", k=20)} & FACULTY
        assert not leaked, f"student saw faculty notice(s) {leaked} for {q!r}"


def test_labelled_student_queries_never_return_faculty_notices(retriever):
    for q in load_queries():
        if q["user_role"] != "faculty":
            leaked = {h["doc_id"] for h in retriever.search(q["query"], user_role="student")} & FACULTY
            assert not leaked, f"{q['qid']} leaked {leaked}"


def test_faculty_can_still_find_faculty_notices(retriever):
    hits = [h["doc_id"] for h in retriever.search("question paper submission deadline", user_role="faculty")]
    assert "IIT-2026-140" in hits
