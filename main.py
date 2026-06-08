from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
from faster_whisper import WhisperModel
from pathlib import Path
import os

app = FastAPI()

# IMPORTANTE: Esto permite que tu archivo HTML (incluso desde GitHub Pages)
# pueda hacerle preguntas a este servidor sin bloqueos de seguridad.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Definimos que el servidor espera recibir un JSON con la estructura {"url": "texto"}
class PeticionVideo(BaseModel):
    url: str

@app.post("/transcribir")
def transcribir_api(datos: PeticionVideo):
    # 1. Crear carpeta temporal y descargar el audio en MP3
    Path("audio_temp").mkdir(exist_ok=True)
    
    # Configuración corregida para intentar evitar el bloqueo de YouTube
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "audio_temp/%(title)s.%(ext)s",
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}],
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "quiet": False
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([datos.url])

    # 2. Buscar el archivo MP3 recién descargado
    archivo_mp3 = str(max(Path("audio_temp").glob("*.mp3"), key=os.path.getctime))

    # 3. Transcribir el audio usando Whisper (modelo base)
    modelo = WhisperModel("base", device="cpu", compute_type="int8")
    segmentos, info = modelo.transcribe(archivo_mp3, vad_filter=True)
    
    # Unir todos los fragmentos de texto en un solo texto largo
    texto_completo = " ".join([s.text.strip() for s in segmentos])

    # 4. Limpieza: Eliminar el archivo de audio para no llenar el disco del servidor
    if os.path.exists(archivo_mp3):
        os.remove(archivo_mp3)

    # 5. Responderle a la página web con la transcripción
    return {"transcripcion": texto_completo}

    # 4. Limpieza: Eliminar el archivo de audio para no llenar el disco del servidor
    if os.path.exists(archivo_mp3):
        os.remove(archivo_mp3)

    # 5. Responderle a la página web con la transcripción
    return {"transcripcion": texto_completo}
