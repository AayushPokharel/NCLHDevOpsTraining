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
"""
from flask import Flask
import time
import random
import os

from prometheus_client import Histogram, start_http_server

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

# --- Metrics ---
REQUEST_LATENCY = Histogram(
    "payment_request_latency_seconds",
    "Payment request latency"
)

# --- Flask app ---
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.before_first_request
def start_metrics():
    start_http_server(8002)

@app.route("/pay")
def pay():
    with tracer.start_as_current_span("payment-processing"):
        with REQUEST_LATENCY.time():
            time.sleep(random.uniform(0.3, 1.2))
            return {"result": "paid"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
"""
############################################
