import math

from retrieval.metrics import ndcg_at_k, recall_at_k, reciprocal_rank


def test_recall_counts_relevant_in_top_k():
    assert recall_at_k(["a", "b", "c"], ["b", "z"], k=2) == 0.5
    assert recall_at_k(["a", "b", "c"], ["c"], k=2) == 0.0


def test_reciprocal_rank_uses_first_relevant():
    assert reciprocal_rank(["a", "b", "c"], ["b", "c"], k=10) == 0.5
    assert reciprocal_rank(["a"], ["z"], k=10) == 0.0


def test_ndcg_is_one_for_perfect_order_and_lower_otherwise():
    assert ndcg_at_k(["b", "a"], ["b"], k=10) == 1.0
    assert math.isclose(ndcg_at_k(["a", "b"], ["b"], k=10), 1 / math.log2(3))
