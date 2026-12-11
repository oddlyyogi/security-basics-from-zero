FROM python:3.14-slim
RUN useradd --create-home --uid 10001 corkboard
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY corkboard corkboard
USER corkboard
CMD ["python", "-c", "import corkboard.app; print('corkboard ok')"]
