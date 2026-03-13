FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Installa il modello SpaCy italiano tramite URL GitHub diretto (evita problemi
# con `python -m spacy download` che risolve l'URL in modo errato in ambienti
# con pip >= 24). Versione 3.7.0 è compatibile con spacy 3.7.x.
RUN pip install --no-cache-dir \
    "https://github.com/explosion/spacy-models/releases/download/it_core_news_lg-3.7.0/it_core_news_lg-3.7.0-py3-none-any.whl" \
    || pip install --no-cache-dir \
    "https://github.com/explosion/spacy-models/releases/download/it_core_news_sm-3.7.0/it_core_news_sm-3.7.0-py3-none-any.whl"

COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9001", "--workers", "1"]
