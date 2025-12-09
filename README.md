```
for i in {1..50}; do curl http://localhost:8000/pay; done
```

payment_requests_total

rate(payment_requests_total[1m])

payment_requests_total{status="failed"}

histogram_quantile(
  0.95,
  rate(payment_latency_seconds_bucket[1m])
)
