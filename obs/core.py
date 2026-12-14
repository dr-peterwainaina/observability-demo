"""Structured logs, counters and trace spans using only the standard library."""
import json
import time
import uuid
from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar

_trace = ContextVar("trace", default=None)
_span = ContextVar("span", default=None)
metrics = Counter()


def log(event, sink=print, **fields):
    record = {"event": event, "trace_id": _trace.get(), "span_id": _span.get(), **fields}
    sink(json.dumps(record))


@contextmanager
def span(name, sink=print):
    """Nested spans share a trace id and record their parent."""
    parent = _span.get()
    trace_token = _trace.set(_trace.get() or uuid.uuid4().hex)
    span_token = _span.set(uuid.uuid4().hex[:16])
    start, status = time.perf_counter(), "ok"
    try:
        yield
    except Exception:
        status = "error"
        raise
    finally:
        metrics[f"{name}.{status}"] += 1
        log("span", sink, name=name, parent_id=parent, status=status,
            ms=round((time.perf_counter() - start) * 1000, 3))
        _span.reset(span_token)
        _trace.reset(trace_token)
