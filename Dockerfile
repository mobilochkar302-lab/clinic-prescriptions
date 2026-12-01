FROM python:3-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY prescriptions/ ./prescriptions/
COPY main.py ./

CMD ["python", "main.py"]
