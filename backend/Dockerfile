FROM python:3.11-slim

WORKDIR /app

# Install uv
RUN pip install uv --no-cache-dir

# Copy lockfile and pyproject first for layer caching
COPY uv.lock pyproject.toml ./

# Install all dependencies (frozen = uses lockfile exactly)
RUN uv sync --frozen --no-dev

# Copy all source code
COPY . .

EXPOSE 8000

CMD ["uv", "run", "fastapi", "run", "backend/main.py", "--host", "0.0.0.0", "--port", "8000"]
