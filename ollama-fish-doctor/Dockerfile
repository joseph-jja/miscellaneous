FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1

# install python ollama client
RUN pip install --no-cache-dir ollama

COPY router.py .

ENTRYPOINT ["python", "router.py"]
