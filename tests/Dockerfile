FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY history.sh /history.sh
ENTRYPOINT ["sh","/history.sh"]
