FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    tk-dev \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 5000
ENV NAME=SnakeGame
ENV DB_USERNAME=s29948
ENV DB_PASSWORD=orVq2EAR28n7oaJS
ENV DB_CLUSTER=snake.zke6tpa.mongodb.net

CMD ["python", "main.py"]

