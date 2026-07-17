# Image unique partagee par les trois roles backend : api, worker, bootstrap.
# La commande a executer est fournie par docker-compose (voir docker-compose.yml).
FROM python:3.11-slim

# Sorties non bufferisees + pas de fichiers .pyc : logs propres en conteneur.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# curl sert au healthcheck HTTP de l'API.
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Dependances d'abord (cache Docker efficace).
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Code source (le contexte de build est le dossier backend/).
COPY . /app

EXPOSE 5000

# Role par defaut : l'API. Surcharge dans docker-compose pour worker/bootstrap.
CMD ["python", "-m", "entrypoints.api"]
