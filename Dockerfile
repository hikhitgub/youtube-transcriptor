FROM python:3.10-slim

# Instalar FFmpeg en el sistema Linux de Render
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copiar e instalar las librerías de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto de los archivos (main.py, etc.)
COPY . .

# Ejecutar el servidor usando el puerto que nos asigne Render
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port $PORT"]