FROM mcr.microsoft.com/playwright/python:v1.56.0-noble
RUN pip install --no-cache-dir playwright==1.56.0 "psycopg[binary]>=3.2,<4"
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends x11vnc novnc websockify xauth && rm -rf /var/lib/apt/lists/*
RUN install -d -o pwuser -g pwuser -m 700 /profile
WORKDIR /service
USER pwuser
ENTRYPOINT ["python","-u","main.py"]
