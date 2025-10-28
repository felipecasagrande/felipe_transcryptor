import os
import time
import tkinter as tk
from tkinter import filedialog
from datetime import timedelta
from ffmpeg_progress_yield import FfmpegProgress
from tqdm import tqdm

# ======================================================
# 🔧 Garante que o FFmpeg está acessível
# ======================================================
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\bin"

# ======================================================
# 🎬 Seleção do vídeo
# ======================================================
print("🎥 Abrindo janela para seleção do arquivo de vídeo...")
root = tk.Tk()
root.withdraw()

video_file = filedialog.askopenfilename(
    title="Selecione o vídeo a ser convertido",
    filetypes=[("Arquivos de vídeo", "*.mp4 *.mov *.avi *.mkv *.wmv *.flv *.webm")]
)

# ======================================================
# ✅ Validação
# ======================================================
extensoes_validas = (".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm")
if not video_file or not video_file.lower().endswith(extensoes_validas):
    raise ValueError("⚠️ Nenhum arquivo de vídeo válido foi selecionado.")

print(f"✅ Vídeo selecionado: {video_file}")

# ======================================================
# 📁 Saída e comando FFmpeg
# ======================================================
saida_mp3 = os.path.join(
    r"C:\Python\transcrever_whisper_large\convertidos_mp3",
    os.path.basename(os.path.splitext(video_file)[0]) + ".mp3"
)

# Cria a pasta se não existir
os.makedirs(os.path.dirname(saida_mp3), exist_ok=True)

cmd = [
    "ffmpeg",
    "-y",                    # Sobrescreve se existir
    "-i", video_file,        # Entrada
    "-vn",                   # Remove vídeo
    "-ac", "1",              # Mono
    "-ar", "44100",          # 44.1 kHz
    "-b:a", "192k",          # Bitrate
    "-filter:a", "loudnorm", # Normaliza volume
    saida_mp3
]

# ======================================================
# ⏳ Conversão com progresso real e cálculo de tempo
# ======================================================
print("\n🎧 Iniciando conversão para MP3...\n")

inicio = time.time()
tamanho_inicial = os.path.getsize(video_file)

ff = FfmpegProgress(cmd)
with tqdm(total=100, desc="Convertendo", ncols=80) as pbar:
    for progress in ff.run_command_with_progress():
        pbar.n = progress
        pbar.refresh()

fim = time.time()
tempo_gasto = fim - inicio
tamanho_final = os.path.getsize(saida_mp3)

# ======================================================
# 📊 Gera relatório
# ======================================================
proporcao = (tamanho_final / tamanho_inicial) * 100 if tamanho_inicial > 0 else 0

print("\n✅ Conversão concluída com sucesso!")
print(f"📁 Arquivo gerado: {saida_mp3}")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print(f"⏱️ Tempo total gasto: {tempo_gasto:.2f} segundos ({str(timedelta(seconds=int(tempo_gasto)))})")
print(f"💾 Tamanho original: {tamanho_inicial / (1024 * 1024):.2f} MB")
print(f"🎧 Tamanho final (MP3): {tamanho_final / (1024 * 1024):.2f} MB")
print(f"📉 Proporção final/inicial: {proporcao:.2f}%")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
