FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /work
COPY requirements.txt /tmp/requirements.txt
RUN python -m pip install --no-cache-dir --disable-pip-version-check -r /tmp/requirements.txt && python -c "import imageio_ffmpeg as ff, os; os.symlink(ff.get_ffmpeg_exe(), '/usr/local/bin/ffmpeg')" && ffmpeg -version
CMD ["python", "studio/render.py", "--jobs", "4"]
