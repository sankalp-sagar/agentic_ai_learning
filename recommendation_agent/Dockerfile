FROM python:3.12-slim

WORKDIR /app

COPY recommendation_agent/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY recommendation_agent /app
COPY tools /app/tools

EXPOSE 8003

CMD [
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8003"
]