FROM python:3.12-slim-bookworm
WORKDIR /srv/patchsail
COPY sail sail
COPY web web
COPY client client
COPY serve.py ./
ENV SAIL_BIND=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
USER 65534
EXPOSE 8762
CMD ["python3", "serve.py"]
