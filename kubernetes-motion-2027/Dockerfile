FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 STATE_DIR=/state
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates tzdata  && rm -rf /var/lib/apt/lists/* && mkdir -p /state /app/motion
WORKDIR /app
COPY app.py calendar_plan.py buffer_api.py results.py test_motion.py ./
ENTRYPOINT ["python","app.py"]
CMD ["loop"]
