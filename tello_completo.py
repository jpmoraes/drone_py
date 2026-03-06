import time
import queue
import json
import sounddevice as sd
import vosk
import pyttsx3
from djitellopy import Tello

# -------------------------
# VOZ (FALAR)
# -------------------------

engine = pyttsx3.init()

def falar(texto):
    print("Assistente:", texto)
    engine.say(texto)
    engine.runAndWait()

# -------------------------
# RECONHECIMENTO DE VOZ
# -------------------------

q = queue.Queue()

model = vosk.Model("vosk-model-small-pt-0.3")
samplerate = 16000

def callback(indata, frames, time_, status):
    q.put(bytes(indata))

def ouvir_comando():

    rec = vosk.KaldiRecognizer(model, samplerate)

    with sd.RawInputStream(
        samplerate=samplerate,
        blocksize=8000,
        dtype="int16",
        channels=1,
        device=18,
        callback=callback
    ):

        print("🎤 Ouvindo comando...")
        inicio = time.time()

        while time.time() - inicio < 4:

            if not q.empty():

                data = q.get()

                if rec.AcceptWaveform(data):

                    resultado = json.loads(rec.Result())
                    texto = resultado.get("text", "")

                    print("Comando reconhecido:", texto)

                    return texto.lower()

    return ""

# -------------------------
# CONECTAR AO TELLO
# -------------------------

print("Conectando ao drone...")

drone = Tello()

try:

    drone.connect()

except Exception as e:

    print("Erro de conexão:", e)
    exit()

bateria = drone.get_battery()

print(f"Bateria: {bateria}%")

if bateria < 20:

    print("⚠️ Bateria muito baixa para voo")
    falar("Bateria muito baixa para voo")
    exit()

falar("Drone conectado com sucesso")

# -------------------------
# FUNÇÕES DE MOVIMENTO
# -------------------------

def voo_quadrado():

    falar("Executando voo em quadrado")

    for i in range(4):

        print(f"Face {i+1}")
        drone.move_forward(40)

        time.sleep(1)

        print(f"Giro {i+1}")
        drone.rotate_clockwise(90)

        time.sleep(1)

# -------------------------
# LOOP PRINCIPAL
# -------------------------

print("\n🚁 Sistema pronto\n")

while True:

    try:

        falar("Aguardando comando")

        comando = ouvir_comando()

        if comando == "":
            continue

        # -------------------------
        # SAIR
        # -------------------------

        if "sair" in comando:

            falar("Encerrando sistema")

            try:
                drone.land()
            except:
                pass

            drone.end()

            break

        # -------------------------
        # DECOLAR
        # -------------------------

        elif "decolar" in comando:

            falar("Decolando")

            drone.takeoff()

        # -------------------------
        # POUSAR
        # -------------------------

        elif "pousar" in comando:

            falar("Pousando")

            drone.land()

        # -------------------------
        # FRENTE
        # -------------------------

        elif "frente" in comando:

            falar("Movendo para frente")

            drone.move_forward(40)

        # -------------------------
        # DIREITA
        # -------------------------

        elif "direita" in comando:

            falar("Girando para direita")

            drone.rotate_clockwise(90)

        # -------------------------
        # QUADRADO
        # -------------------------

        elif "quadrado" in comando:

            falar("Iniciando missão quadrado")

            drone.takeoff()

            time.sleep(2)

            voo_quadrado()

            drone.land()

        else:

            falar("Comando não reconhecido")

    except KeyboardInterrupt:

        print("\nInterrompido pelo usuário")

        try:
            drone.land()
        except:
            pass

        drone.end()

        break

    except Exception as e:

        print("Erro:", e)

        try:
            drone.land()
        except:
            pass