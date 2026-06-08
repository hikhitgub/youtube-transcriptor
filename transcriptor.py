import yt_dlp
from faster_whisper import WhisperModel
from pathlib import Path
import os
url = input("🔗 Pega el enlace de YouTube: ").strip()
# Descargar audio
Path("audio_temp").mkdir(exist_ok=True)
with yt_dlp.YoutubeDL({"format": "bestaudio/best", "outtmpl": "audio_temp/%(title)s.%(ext)s",
    "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]}) as ydl:
    ydl.download([url])
# Buscar el MP3 descargado
audio = str(max(Path("audio_temp").glob("*.mp3"), key=os.path.getctime))
# Transcribir
modelo = WhisperModel("base", device="cpu", compute_type="int8")
segmentos, info = modelo.transcribe(audio, vad_filter=True)
print(f"\n📝 Transcripción ({info.language}):\n")
# --- NUEVO: Creamos una lista para guardar el texto ---
lineas = []
for s in segmentos:
    texto = s.text.strip()
    print(texto)
    lineas.append(texto)
# --- NUEVO: Guardar en archivo .txt en la misma carpeta del script ---
nombre_txt = Path(__file__).parent / f"{Path(audio).stem}.txt"
with open(nombre_txt, "w", encoding="utf-8") as f:
    f.write(" ".join(lineas))
print(f"\n💾 Guardado con éxito en: {nombre_txt.name}")