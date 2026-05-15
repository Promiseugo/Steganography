FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY README.md .
COPY src ./src

RUN pip install --upgrade pip && pip install -e .

ENTRYPOINT ["python", "-m", "stegano_platform.cli"]
