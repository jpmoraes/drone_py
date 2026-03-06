import sounddevice as sd
import vosk
import queue
import json

# -------------------------
# Configurações
# -------------------------
q = queue.Queue()

# Carregue o modelo Vosk (ajuste o caminho para onde você baixou)
model = vosk.Model("vosk-model-small-pt-0.3")  

# Lista todos os dispositivos de áudio
print("Dispositivos disponíveis:")
for i, dev in enumerate(sd.query_devices()):
    print(f"{i}: {dev['name']} (input channels: {dev['max_input_channels']})")

# Escolha o índice do seu microfone
device = int(input("Digite o número do microfone que deseja usar: "))

device_info = sd.query_devices(device, 'input')
samplerate = int(device_info['default_samplerate'])

# -------------------------
# Callback do microfone
# -------------------------
def callback(indata, frames, time_, status):
    if status:
        print("⚠️", status)
    q.put(bytes(indata))

# -------------------------
# Reconhecimento em tempo real
# -------------------------
rec = vosk.KaldiRecognizer(model, samplerate)

print("\n🎤 Fale algo (Ctrl+C para sair)...\n")

try:
    with sd.RawInputStream(device=device, samplerate=samplerate, dtype="int16",
                           channels=1, callback=callback):
        while True:
            if not q.empty():
                data = q.get()
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    texto = result.get("text", "")
                    if texto:
                        print("✅ Você disse:", texto)
                else:
                    # Pode mostrar reconhecimento parcial se quiser
                    partial = json.loads(rec.PartialResult())
                    if partial.get("partial", ""):
                        print("🔹 Parcial:", partial["partial"], end="\r")
except KeyboardInterrupt:
    print("\nEncerrando teste de microfone...")