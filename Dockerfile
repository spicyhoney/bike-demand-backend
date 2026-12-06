FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY pyproject.toml setup.cfg README.md ./
COPY src/ src/
RUN python -m pip install --no-cache-dir .

EXPOSE 8000
ENTRYPOINT ["bike-demand"]
