FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

# Compilar bytecode y copiar en vez de enlazar
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# 1) Solo dependencias (capa cacheable)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# 2) Código y proyecto
COPY . /app
RUN uv sync --frozen --no-dev

# 3) Usuario sin privilegios
RUN useradd -m -u 1000 appuser
ENV PATH="/app/.venv/bin:$PATH"
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]