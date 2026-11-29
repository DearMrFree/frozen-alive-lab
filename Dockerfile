# Frozen Alive Lab — the site, the models over REST, the research engine and the database proxy.
#   docker build -t frozen-alive-lab .
#   docker run -p 8000:8000 frozen-alive-lab      ->  http://localhost:8000  (API docs at /docs)
FROM python:3.12-slim
WORKDIR /lab
COPY . .
RUN pip install --no-cache-dir -e ".[server,engines,dev]" \
 && python scripts/make_schemas.py \
 && python -m pytest tests -q \
 && python scripts/build.py --quiet
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "8000"]
