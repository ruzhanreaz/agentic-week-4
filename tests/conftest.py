import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retrieval.search import load_retriever  # noqa: E402


@pytest.fixture(scope="session")
def retriever():
    """The retriever exactly as config.yaml describes it."""
    return load_retriever()
