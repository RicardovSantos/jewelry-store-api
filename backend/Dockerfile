FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN chmod +x start.sh && useradd --system --no-create-home app && chown -R app /app
USER app
CMD ["sh", "start.sh"]
