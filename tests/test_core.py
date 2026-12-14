import json

import pytest
from obs.core import metrics, span


def test_nested_spans_share_trace():
    out = []
    with span("request", out.append):
        with span("db", out.append):
            pass
    child, parent = map(json.loads, out)
    assert child["trace_id"] == parent["trace_id"]
    assert child["parent_id"] == parent["span_id"]


def test_errors_are_counted():
    before = metrics["job.error"]
    with pytest.raises(ValueError):
        with span("job", lambda _: None):
            raise ValueError("boom")
    assert metrics["job.error"] == before + 1
