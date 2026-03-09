# ──────────────────────────────────────────────────────────────────────────────
# Hellobooks AI Bookkeeping Assistant — Dockerfile
# ──────────────────────────────────────────────────────────────────────────────

# Use an official slim Python 3.11 image as the base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install OS-level dependencies required by faiss-cpu
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency list first to leverage Docker layer cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose no ports (CLI app), but document that interactive mode is supported
# Default command: interactive mode
ENTRYPOINT ["python", "main.py"]
CMD []

# ──────────────────────────────────────────────────────────────────────────────
# Build:  docker build -t hellobooks .
#
# Run (interactive):
#   docker run -it --env-file .env hellobooks
#
# Run (single query):
#   docker run --env-file .env hellobooks --query "What is a balance sheet?"
#
# Rebuild index:
#   docker run -it --env-file .env hellobooks --rebuild
# ──────────────────────────────────────────────────────────────────────────────
