############################################
# COMMON IMPORTS (used by all labs)
############################################
import time
import requests
from flask import Flask


############################################
# LAB 1 – Baseline API (No Tracing)
############################################
"""
from flask import Flask
import time
import requests

app = Flask(__name__)

@app.route("/checkout")
def checkout():
    time.sleep(0.1)
    r = requests.get("http://payment:8001/pay")
    return {"status": "ok", "payment": r.json()}

@app.route("/")
def health():
    return "API OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
"""
############################################


############################################
# LAB 2 – OpenTelemetry + Jaeger (Auto Spans)
############################################
"""
from flask import Flask
import time
import requests
import os

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "api")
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

@app.route("/checkout")
def checkout():
    time.sleep(0.1)
    r = requests.get("http://payment:8001/pay")
    return {"status": "ok", "payment": r.json()}

@app.route("/")
def health():
    return "API OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
"""
############################################


############################################
# LAB 3 – Manual Spans (Transaction Visibility)
############################################
"""
from flask import Flask
import time
import requests
import os

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "api")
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

@app.route("/checkout")
def checkout():
    with tracer.start_as_current_span("checkout-flow"):
        time.sleep(0.1)

        with tracer.start_as_current_span("call-payment-service"):
            r = requests.get("http://payment:8001/pay")

        return {"status": "ok", "payment": r.json()}

@app.route("/")
def health():
    return "API OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
"""
############################################


############################################
# LAB 4 – Traces + Metrics (Grafana Correlation)
############################################
"""
from flask import Flask
import time
import requests
import os

from prometheus_client import Histogram, start_http_server

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

resource = Resource.create({
    "service.name": os.getenv("SERVICE_NAME", "api")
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

# --- Metrics ---
CHECKOUT_LATENCY = Histogram(
    "checkout_latency_seconds",
    "Checkout request latency"
)

# --- Flask app ---
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

@app.before_first_request
def start_metrics():
    start_http_server(8002)

@app.route("/checkout")
def checkout():
    with tracer.start_as_current_span("checkout-flow"):
        with CHECKOUT_LATENCY.time():
            time.sleep(0.1)
            r = requests.get("http://payment:8001/pay")
            return {"status": "ok", "payment": r.json()}

@app.route("/")
def health():
    return "API OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
"""
############################################
