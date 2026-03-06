import time
from djitellopy import tello

# Criar objeto Tello
drone = tello.Tello()

# Conectar ao drone
print("Conectando ao Tello...")
drone.connect()

# Verificar bateria
bateria = drone.get_battery()
print(f"Bateria: {bateria}%")

print("\nPROJETO TELLO - Quadrado\n")

while True:
    try:
        msg = input("Informe a ação desejada para seu Drone ('quadrado' ou 'sair'): ").strip().lower()
        
        if msg == 'sair':
            print("Saindo...")
            break
        
        if msg == 'quadrado':
            print("Iniciando o voo...")
            drone.takeoff()
            time.sleep(2)
            
            for i in range(4):
                print(f"Face {i+1} - avançando 40cm")
                drone.move_forward(40)  # move 40 cm à frente
                time.sleep(1)
                
                print(f"Vértice {i+1} - girando 90°")
                drone.rotate_clockwise(90)  # gira 90° para formar o quadrado
                time.sleep(1)
            
            print("Pousando...")
            drone.land()
            print("FINALIZADO - Obrigado!")
    
    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário")
        drone.land()
        break
    except Exception as e:
        print(f"Erro: {e}")
        drone.land()
        break