from prometheus_client import Counter, Gauge, Histogram, make_asgi_app

CALLS_TOTAL = Counter(
    "voice_calls_total", "Total calls processed",
    ["tenant", "status", "direction"]
)
CALLS_ACTIVE = Gauge(
    "voice_calls_active", "Currently active calls",
    ["tenant"]
)
CALL_DURATION = Histogram(
    "voice_call_duration_seconds", "Call duration",
    ["tenant"],
    buckets=[5, 10, 15, 30, 45, 60, 90, 120]
)
CALL_ERRORS = Counter(
    "voice_call_errors_total", "Call errors",
    ["tenant", "error_type"]
)


def get_metrics_app():
    return make_asgi_app()
