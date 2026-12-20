#!/usr/bin/env python3
"""Makes the protobuf bytes that tests/otlp_test.sur compares the encoder with, using the
reference implementation (the `protobuf` and `opentelemetry-proto` packages):

    python3 -m venv venv && venv/bin/pip install opentelemetry-proto && venv/bin/python golden.py

Prints one `name = hex` line per case; paste them into tests/otlp_test.sur.
"""
from opentelemetry.proto.collector.metrics.v1 import metrics_service_pb2 as ms
from opentelemetry.proto.collector.trace.v1 import trace_service_pb2 as ts
from opentelemetry.proto.common.v1 import common_pb2 as cm
from opentelemetry.proto.metrics.v1 import metrics_pb2 as mm
from opentelemetry.proto.trace.v1 import trace_pb2 as tr


def kv(key, **v):
    return cm.KeyValue(key=key, value=cm.AnyValue(**v))


TRACE = bytes(range(1, 17))
SPAN = bytes(range(0x11, 0x19))
PARENT = bytes(range(0x21, 0x29))


def traces():
    req = ts.ExportTraceServiceRequest()
    rs = req.resource_spans.add()
    rs.resource.attributes.append(kv("service.name", string_value="svc"))
    ss = rs.scope_spans.add()
    ss.scope.name = "lib"
    ss.scope.version = "1.0"
    s = ss.spans.add()
    s.trace_id, s.span_id, s.parent_span_id = TRACE, SPAN, PARENT
    s.trace_state = "a=b"
    s.name = "GET /x"
    s.kind = tr.Span.SPAN_KIND_SERVER
    s.start_time_unix_nano = 1700000000000000001
    s.end_time_unix_nano = 1700000000000000999
    s.attributes.append(kv("k", string_value="v"))
    s.attributes.append(kv("n", int_value=-5))
    s.attributes.append(kv("d", double_value=1.5))
    s.attributes.append(kv("b", bool_value=True))
    s.attributes.append(kv("l", array_value=cm.ArrayValue(values=[cm.AnyValue(int_value=1), cm.AnyValue(int_value=2)])))
    s.dropped_attributes_count = 3
    e = s.events.add()
    e.time_unix_nano = 1700000000000000100
    e.name = "e"
    e.attributes.append(kv("x", string_value="y"))
    s.dropped_events_count = 1
    ln = s.links.add()
    ln.trace_id, ln.span_id = bytes(range(0x31, 0x41)), bytes(range(0x41, 0x49))
    ln.attributes.append(kv("why", string_value="z"))
    s.dropped_links_count = 2
    s.status.code = tr.Status.STATUS_CODE_ERROR
    s.status.message = "bad"
    t = ss.spans.add()
    t.trace_id, t.span_id = TRACE, bytes(range(0x51, 0x59))
    t.name = "a" * 200
    t.kind = tr.Span.SPAN_KIND_INTERNAL
    t.start_time_unix_nano = 5
    t.end_time_unix_nano = 6
    t.status.code = tr.Status.STATUS_CODE_OK
    return req.SerializeToString(deterministic=True)


def metrics():
    req = ms.ExportMetricsServiceRequest()
    rm = req.resource_metrics.add()
    rm.resource.attributes.append(kv("service.name", string_value="svc"))
    sm = rm.scope_metrics.add()
    sm.scope.name = "lib"
    m = sm.metrics.add()
    m.name, m.description, m.unit = "c", "d", "1"
    m.sum.aggregation_temporality = mm.AGGREGATION_TEMPORALITY_CUMULATIVE
    m.sum.is_monotonic = True
    p = m.sum.data_points.add()
    p.attributes.append(kv("a", string_value="b"))
    p.start_time_unix_nano, p.time_unix_nano, p.as_int = 1, 2, 7
    m = sm.metrics.add()
    m.name = "u"
    m.sum.aggregation_temporality = mm.AGGREGATION_TEMPORALITY_CUMULATIVE
    p = m.sum.data_points.add()
    p.start_time_unix_nano, p.time_unix_nano, p.as_double = 1, 2, 2.5
    m = sm.metrics.add()
    m.name = "g"
    p = m.gauge.data_points.add()
    p.start_time_unix_nano, p.time_unix_nano, p.as_double = 1, 2, -0.5
    m = sm.metrics.add()
    m.name, m.unit = "h", "ms"
    m.histogram.aggregation_temporality = mm.AGGREGATION_TEMPORALITY_CUMULATIVE
    p = m.histogram.data_points.add()
    p.attributes.append(kv("a", string_value="b"))
    p.start_time_unix_nano, p.time_unix_nano = 1, 2
    p.count, p.sum = 6, 55.5
    p.bucket_counts.extend([1, 2, 3])
    p.explicit_bounds.extend([1.0, 10.0])
    p.min, p.max = 0.5, 99.0
    return req.SerializeToString(deterministic=True)


print("traces =", traces().hex())
print("metrics =", metrics().hex())
