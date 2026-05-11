FROM python:3.12-slim
WORKDIR /app
COPY . /app
ENV HOST=0.0.0.0 PORT=8000 AUDIT_DB=/app/data/audit.sqlite3
EXPOSE 8000
CMD ["python", "app.py"]
