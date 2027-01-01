FROM mag-kubernetes-motion:2027
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN python -m pip install --no-cache-dir piper-tts && mkdir -p /voices && (python -m piper_tts.download_voices en_US-ljspeech-medium --data-dir /voices || python -m piper.download_voices en_US-ljspeech-medium --data-dir /voices)
WORKDIR /work
