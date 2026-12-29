FROM python:3.14-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY web web
USER nobody
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=12s --start-period=10s \
  CMD ["python", "-m", "app.healthcheck"]
CMD ["python", "-m", "app"]
