############################################
# COMMON IMPORTS (used by all labs)
############################################
import time
import random
from flask import Flask

############################################
# LAB 1 – NO TRACING (Baseline)
############################################
"""
from flask import Flask
import time
import random

app = Flask(__name__)

@app.route("/pay")
def pay():
    time.sleep(random.uniform(0.1, 0.6))
    return {"result": "paid"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
"""
############################################


############################################
# LAB 2 – OpenTelemetry + Jaeger (Auto)
############################################
"""
from flask import Flask
import time
import random
import os

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor


resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "payment")
})
# --- Tracing setup ---
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)

otlp_exporter = OTLPSpanExporter(
    endpoint="otel-collector:4317",
    insecure=True,
)

trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(otlp_exporter)
)

RequestsInstrumentor().instrument()

# --- Flask app ---
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.route("/pay")
def pay():
    time.sleep(random.uniform(0.1, 0.6))
    return {"result": "paid"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
"""
############################################


############################################
# LAB 3 – Manual Spans (Business Visibility)
############################################
"""
from flask import Flask
import time
import random
import os

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor

resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "payment")
})
# --- Tracing setup ---
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)

otlp_exporter = OTLPSpanExporter(
    endpoint="otel-collector:4317",
    insecure=True,
)

trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(otlp_exporter)
)

# --- Flask app ---
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.route("/pay")
def pay():
    with tracer.start_as_current_span("payment-processing"):
        time.sleep(random.uniform(0.3, 1.2))
        return {"result": "paid"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
"""
############################################


############################################
# LAB 4 – Traces + Metrics (Grafana Linking)
############################################
from flask import Flask
import time
import random
import os
import atexit
import logging
import json

from prometheus_client import Histogram, start_http_server

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor

# =========================
# Logging with Trace ID
# =========================
class TraceIdFilter(logging.Filter):
    def filter(self, record):
        span = trace.get_current_span()
        ctx = span.get_span_context()
        record.trace_id = (
            format(ctx.trace_id, "032x") if ctx and ctx.trace_id else None
        )
        return True


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "trace_id": getattr(record, "trace_id", None),
            "service": os.getenv("SERVICE_NAME", "payment"),
        })


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
handler.addFilter(TraceIdFilter())

root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.handlers = [handler]

# =========================
# OpenTelemetry Setup
# =========================
resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "payment")
})

provider = TracerProvider(resource=resource)
trace.set_tracer_provider(provider)

otlp_exporter = OTLPSpanExporter(
    endpoint="otel-collector:4317",
    insecure=True,
)

provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
atexit.register(provider.shutdown)

tracer = trace.get_tracer(__name__)

# =========================
# Prometheus Metrics
# =========================
REQUEST_LATENCY = Histogram(
    "payment_request_latency_seconds",
    "Payment request latency"
)

start_http_server(8002)

# =========================
# Flask App
# =========================
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.route("/pay")
def pay():
    with tracer.start_as_current_span("payment-processing"):
        app.logger.info("payment started")

        with REQUEST_LATENCY.time():
            time.sleep(random.uniform(0.3, 1.2))

        app.logger.info("payment finished")
        return {"result": "paid"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)

############################################
