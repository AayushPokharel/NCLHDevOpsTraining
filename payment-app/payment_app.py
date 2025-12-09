from fastapi import FastAPI, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import random
import time

app = FastAPI()

REQUESTS = Counter(
    "payment_requests_total",
    "Total number of payment requests",
    ["status"]
)

LATENCY = Histogram(
    "payment_latency_seconds",
    "Payment request latency"
)

@app.get("/pay")
def pay():
    start = time.time()
    time.sleep(random.uniform(0.1, 1.2))

    status = "success" if random.random() > 0.2 else "failed"
    REQUESTS.labels(status=status).inc()
    LATENCY.observe(time.time() - start)

    return {"status": status}

@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
