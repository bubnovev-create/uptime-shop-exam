FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-psycopg python3-flask gunicorn && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY shop.py ./
COPY templates ./templates/
ARG REVISION
LABEL org.opencontainers.image.revision=$REVISION
ENV RELEASE=$REVISION PYTHONDONTWRITEBYTECODE=1
USER 21001:21001
HEALTHCHECK --interval=5s --timeout=4s --retries=5 CMD ["python3","-c","from urllib.request import urlopen; urlopen('http://127.0.0.1:8080/health',timeout=3).read()"]
CMD ["gunicorn","--bind=0.0.0.0:8080","--workers=2","--worker-tmp-dir=/tmp","shop:app"]
