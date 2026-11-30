FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LEGAL_MCP_CACHE_DIR=/tmp
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY skills/ ./skills/
COPY resources/ ./resources/
RUN pip install --no-cache-dir . && useradd --uid 10001 --create-home toolkit
USER toolkit
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
CMD ["python", "-m", "legal_compliance_mcp.http_server"]
