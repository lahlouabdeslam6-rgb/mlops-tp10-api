FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements-api.txt .
RUN python -m pip install --no-cache-dir -r requirements-api.txt
COPY api_main.py fraude.py ./
COPY models/model.pkl ./models/model.pkl
USER 10001:10001
EXPOSE 8000
CMD ["python","-m","uvicorn","api_main:app","--host","0.0.0.0","--port","8000","--no-proxy-headers","--no-access-log"]
