ARG PYTHON_BASE=python:3.12-slim
FROM ${PYTHON_BASE} AS api

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY key_value_store ./key_value_store

USER 10001
EXPOSE 8000
CMD ["uvicorn", "key_value_store.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
