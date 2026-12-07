# AI Optimizer in a container. Data lives in the /data volume, so rebuilding the image keeps history.
#   docker build -t ai-optimizer .
#   docker run --rm -p 8512:8512 -v ai-optimizer-data:/data ai-optimizer
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    ROUTER_DATA_DIR=/data

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install -r requirements.txt

COPY . .
RUN useradd --create-home --uid 1000 app && mkdir -p /data && chown app:app /data
USER app
VOLUME ["/data"]
EXPOSE 8512

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8512/_stcore/health', timeout=4)"

# 0.0.0.0 so the published port is reachable from the host. Set ROUTER_HOSTED=1 when the
# container is shared with other people.
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address", "0.0.0.0", "--server.port", "8512", \
     "--server.headless", "true", "--browser.gatherUsageStats", "false"]
