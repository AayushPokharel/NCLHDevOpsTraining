FROM python:3.10-slim

WORKDIR /app

COPY payment_app.py .

RUN pip install fastapi uvicorn prometheus_client

CMD ["uvicorn", "payment_app:app", "--host", "0.0.0.0", "--port", "8000"]
