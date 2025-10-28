import whisper
import tkinter as tk
from tkinter import filedialog
import os
import time
from datetime import datetime, timedelta
import re
from collections import Counter

# 🔧 Garante que o ffmpeg está acessível
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\bin"

# ⏱️ Função para formatar tempo em hh:mm:ss
def formatar_tempo(segundos):
    return str(timedelta(seconds=int(segundos)))

# 📂 Seleção do arquivo
print("📂 Abrindo janela para seleção do arquivo de áudio...")
root = tk.Tk()
root.withdraw()
audio_file = filedialog.askopenfilename(
    title="Selecione o arquivo de áudio",
    filetypes=[("Arquivos de áudio", "*.mp3 *.wav *.m4a *.flac *.aac *.ogg")]
)

# ✅ Validação
extensoes_validas = (".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg")
if not audio_file or not audio_file.lower().endswith(extensoes_validas):
    raise ValueError("⚠️ Nenhum arquivo válido foi selecionado.")
print(f"✅ Arquivo selecionado: {audio_file}")

# 🔄 Carregando modelo
print("🔄 Carregando modelo Whisper 'medium'...")
start_model = time.time()
model = whisper.load_model("medium")  # pode usar "small", "medium", "large"
tempo_modelo = time.time() - start_model
print(f"✅ Modelo carregado em {formatar_tempo(tempo_modelo)}")

# 📝 Transcrição com idioma forçado para PT-BR
print("📝 Iniciando transcrição em português (Brasil)...")
start_transcribe = time.time()
print("⏳ Processando áudio, isso pode levar alguns minutos...")

# 👇 Aqui está a linha que força o idioma PT-BR
result = model.transcribe(
    audio_file,
    fp16=False,
    verbose=True,
    language="pt",  # força idioma português
    condition_on_previous_text=False  # evita erro de contexto
)

tempo_transcricao = time.time() - start_transcribe
print(f"✅ Transcrição concluída em {formatar_tempo(tempo_transcricao)}")

# 🗣️ Texto transcrito
texto = result["text"].strip()

# 🔤 Limpeza e formatação do texto
frases = re.split(r'(?<=[.!?]) +', texto)
frases_unicas = list(dict.fromkeys([f.strip() for f in frases if f.strip()]))
texto_formatado = "\n".join(frases_unicas)

# 🕒 Timestamp de exportação
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 💾 Salva transcrição em .txt
nome_base = os.path.splitext(os.path.basename(audio_file))[0]
nome_txt = f"transcricao_{nome_base}.txt"
with open(nome_txt, "w", encoding="utf-8") as f:
    f.write("📄 Transcrição do Áudio (PT-BR)\n\n")
    f.write(texto_formatado + "\n\n")
    f.write(f"🕒 Exportado em: {timestamp}")
print(f"\n✅ Transcrição salva em: {nome_txt}")

# 📚 Geração de resumo geral
print("\n📚 Gerando resumo geral...")

# Remove palavras comuns para análise
palavras = re.findall(r'\b\w+\b', texto.lower())
stopwords = set([
    "de", "da", "do", "a", "o", "e", "que", "em", "para", "com", "não", "sim",
    "os", "as", "um", "uma", "é", "foi", "na", "no", "se", "já", "mas", "como",
    "eu", "você", "tá", "então", "isso", "tem", "porque", "pra", "né", "tô"
])
palavras_filtradas = [p for p in palavras if p not in stopwords and len(p) > 2]
mais_frequentes = [p for p, _ in Counter(palavras_filtradas).most_common(10)]

# Gera resumo geral com base nas frases mais relevantes
resumo_frases = []
for palavra in mais_frequentes:
    for frase in frases_unicas:
        if palavra in frase.lower() and frase not in resumo_frases:
            resumo_frases.append(frase)
            break

resumo_geral = "📌 Resumo Geral da Transcrição\n\n"
resumo_geral += "Este áudio aborda os seguintes pontos principais:\n\n"
for frase in resumo_frases:
    resumo_geral += f"- {frase.strip()}\n"
resumo_geral += f"\n🕒 Exportado em: {timestamp}"

# 💾 Salva resumo em .txt
nome_resumo = f"resumo_{nome_base}.txt"
with open(nome_resumo, "w", encoding="utf-8") as f:
    f.write(resumo_geral)
print(f"✅ Resumo salvo em: {nome_resumo}")
