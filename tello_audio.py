import time
import queue
import json
import sounddevice as sd
import vosk
import pyttsx3
from djitellopy import tello

# -------------------------
# Inicializar voz
# -------------------------
engine = pyttsx3.init()

def falar(texto):
    engine.say(texto)
    engine.runAndWait()

# -------------------------
# Inicializar reconhecimento de voz
# -------------------------
q = queue.Queue()
model = vosk.Model("vosk-model-small-pt-0.3")  # caminho para o modelo Vosk.

device = 5
device_info = sd.query_devices(device, 'input')
samplerate = int(device_info['default_samplerate'])

def callback(indata, frames, time_, status):
    if status:
        print("⚠️", status)
    q.put(bytes(indata))

def ouvir_comando(timeout=7):
    """
    Escuta a voz e retorna o comando reconhecido em texto.
    timeout: tempo máximo de escuta em segundos.
    """
    rec = vosk.KaldiRecognizer(model, samplerate)
    inicio = time.time()
    print("🎤 Ouvindo comando...")

    with sd.RawInputStream(
        device=device,
        samplerate=samplerate,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=callback
    ):
        while True:
            if not q.empty():
                data = q.get()
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    texto = result.get("text", "").strip()
                    if texto:
                        print("✅ Comando reconhecido:", texto)
                        return texto.lower()
                else:
                    # Mostra reconhecimento parcial enquanto escuta
                    partial = json.loads(rec.PartialResult())
                    if partial.get("partial", ""):
                        print("🔹 Reconhecimento parcial:", partial["partial"])

            if time.time() - inicio > timeout:
                print("⏰ Tempo de escuta esgotado")
                return ""

# -------------------------
# Conectar ao Drone
# -------------------------
drone = tello.Tello()
print("Conectando ao Tello...")
drone.connect()
bateria = drone.get_battery()
print(f"Bateria: {bateria}%")

print("\nPROJETO TELLO - Controle por Voz\n")

# -------------------------
# Loop principal
# -------------------------
try:
    while True:
        falar("Informe a ação desejada para seu Drone: quadrado ou sair")
        msg = ouvir_comando()
        if not msg:
            continue

        if 'sair' in msg:
            falar("Encerrando sistema. Até logo!")
            break

        if 'quadrado' in msg:
            falar("Executando voo em quadrado")
            print("Decolando...")
            try:
                drone.takeoff()
                time.sleep(2)

                for i in range(4):
                    print(f"Face {i+1} - avançando 40cm")
                    drone.move_forward(40)
                    time.sleep(1)
                    
                    print(f"Vértice {i+1} - girando 90°")
                    drone.rotate_clockwise(90)
                    time.sleep(1)

                print("Pousando...")
                drone.land()
                falar("Voo finalizado com sucesso")
                print("FINALIZADO - Obrigado!")

            except Exception as e:
                print(f"Erro durante o voo: {e}")
                try:
                    drone.land()
                except:
                    pass
                break

except KeyboardInterrupt:
    print("\nInterrompido pelo usuário")
    try:
        drone.land()
    except:
        pass