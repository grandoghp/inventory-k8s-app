# ==============================================================================
# Dockerfile multi-stage para la aplicación FastAPI + Jinja2
# Produce una imagen liviana basada en python:3.12-slim y ejecuta como non-root.
# ==============================================================================

# Etapa 1: Construcción de dependencias en un virtualenv aislado
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Etapa 2: Imagen final de ejecución (sin herramientas de compilación ni caches)
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Crear grupo y usuario sin privilegios (UID/GID 1000)
RUN groupadd --gid 1000 appuser && \
    useradd --uid 1000 --gid 1000 --create-home --shell /usr/sbin/nologin appuser

WORKDIR /app

# Copiar únicamente el entorno virtual ya compilado y el código de la app
COPY --from=builder /opt/venv /opt/venv
COPY --chown=appuser:appuser app ./app

USER 1000:1000

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
