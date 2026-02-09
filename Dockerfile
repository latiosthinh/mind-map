FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml README.md ./
COPY mind_map ./mind_map

RUN pip install --no-cache-dir -e ".[all]"

# Create data directory for SQLite
RUN mkdir -p /data

# Environment variables
ENV MINDMAP_SQLITE_PATH=/data/mind_map.db
ENV MINDMAP_USE_POSTGRES=false

# Expose HTTP API
EXPOSE 8080

# Default command: run HTTP API server
CMD ["python", "-m", "mind_map.api.server"]
