FROM kubernetes-motion-2027-writer:latest
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4"
ENTRYPOINT ["python","/app/control.py"]
