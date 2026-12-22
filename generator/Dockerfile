FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv

COPY generator/requirements.txt /tmp/requirements.txt
RUN uv pip install --system --no-cache -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

COPY generator/generate.py .

CMD ["python", "generate.py"]
