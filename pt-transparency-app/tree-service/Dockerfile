FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN pip install --no-cache-dir --retries 10 --timeout 60 --upgrade pip

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --retries 10 --timeout 60 -r /app/requirements.txt

COPY src /app/src

EXPOSE 8002

CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8002"]
