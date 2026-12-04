import json
import shutil
import subprocess
import sys
import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x20
ARCHIVO_MAPA = "matriz_botones.json"

# Registros del MCP23017
IODIRA = 0x00
IODIRB = 0x01
GPPUA  = 0x0C
GPPUB  = 0x0D
GPIOA  = 0x12
GPIOB  = 0x13
OLATA  = 0x14
OLATB  = 0x15

PINES = [
    ("A0", "A", 0), ("A1", "A", 1), ("A2", "A", 2), ("A3", "A", 3),
    ("A4", "A", 4), ("A5", "A", 5), ("A6", "A", 6), ("A7", "A", 7),
    ("B0", "B", 0), ("B1", "B", 1), ("B2", "B", 2), ("B3", "B", 3),
]

def cargar_mapa_botones(ruta):
    """Carga el JSON y crea un diccionario rápido { 'A0-B0': 'NOMBRE_BOTON' }."""
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except FileNotFoundError:
        print(f"Error: No se encuentra '{ruta}'. Ejecuta primero el script de mapeo.")
        sys.exit(1)

    mapa_inverso = {}
    for nombre_boton, info in datos.items():
        # Asegura orden alfabético en la clave por si el JSON se editó a mano
        pines_ordenados = sorted(info["pines"])
        clave = f"{pines_ordenados[0]}-{pines_ordenados[1]}"
        mapa_inverso[clave] = nombre_boton

    return mapa_inverso

def configurar_todo_entradas_pullup(bus):
    """Configura todos los pines como entrada con pull-up interno activado."""
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, GPPUA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, GPPUB, 0xFF)

def escanear_matriz(bus):
    """Escanea los 12 pines y devuelve un conjunto (set) con las claves activas ('A0-B0')."""
    claves_activas = set()

    for nombre_drv, puerto_drv, bit_drv in PINES:
        # Restablecer entradas antes de cambiar el pin activo
        bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
        bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)

        # Poner el pin actual como salida en LOW (0)
        if puerto_drv == "A":
            bus.write_byte_data(DEVICE_ADDR, OLATA, ~(1 << bit_drv) & 0xFF)
            bus.write_byte_data(DEVICE_ADDR, IODIRA, ~(1 << bit_drv) & 0xFF)
        else:
            bus.write_byte_data(DEVICE_ADDR, OLATB, ~(1 << bit_drv) & 0xFF)
            bus.write_byte_data(DEVICE_ADDR, IODIRB, ~(1 << bit_drv) & 0xFF)

        estado_a = bus.read_byte_data(DEVICE_ADDR, GPIOA)
        estado_b = bus.read_byte_data(DEVICE_ADDR, GPIOB)

        for nombre_sens, puerto_sens, bit_sens in PINES:
            if nombre_drv == nombre_sens:
                continue

            valor = (estado_a >> bit_sens) & 1 if puerto_sens == "A" else (estado_b >> bit_sens) & 1
            if valor == 0:
                par = sorted([nombre_drv, nombre_sens])
                claves_activas.add(f"{par[0]}-{par[1]}")

    # Restaurar entradas al terminar el barrido
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)
    return claves_activas

# Configuración de voz TTS. Ajusta estos valores según los motores instalados.
# spd-say: tipos de voz como male1, female1, female2, child_female, etc.
# espeak-ng/espeak: voces como es+f3, es+f4, en+f3; ver `espeak-ng --voices`.
VOZ_SPD_SAY = "female1"
VOZ_ESPEAK = "en+f3"


def obtener_comando_tts():
    """Devuelve el comando TTS disponible en el sistema, o None si no hay ninguno."""
    for cmd in ("spd-say", "espeak-ng", "espeak"):
        if shutil.which(cmd):
            return cmd
    return None

COMANDO_TTS = obtener_comando_tts()

def decir(texto):
    """Dice el texto por TTS sin bloquear el bucle principal."""
    if COMANDO_TTS is None:
        return

    try:
        if COMANDO_TTS == "spd-say":
            cmd = ["spd-say", "-t", VOZ_SPD_SAY, "--", texto]
        else:
            cmd = [COMANDO_TTS, "-v", VOZ_ESPEAK, texto]

        subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError as e:
        print(f"Error al ejecutar TTS: {e}")

def al_pulsar_boton(nombre_boton):
    """Dice el nombre del botón pulsado."""
    print(f"[PULSADO]  -> {nombre_boton}")
    decir(nombre_boton)

def main():
    mapa_botones = cargar_mapa_botones(ARCHIVO_MAPA)
    print(f"Cargados {len(mapa_botones)} botones desde '{ARCHIVO_MAPA}'.")

    if COMANDO_TTS is None:
        print("Aviso: no se encontró un comando TTS (spd-say/espeak-ng/espeak). Solo se mostrará texto.")
    else:
        print(f"Usando TTS: {COMANDO_TTS}")

    botones_pulsados_anterior = set()

    with SMBus(I2C_BUS) as bus:
        configurar_todo_entradas_pullup(bus)
        print("Escuchando pulsaciones... (Ctrl+C para salir)\n")

        try:
            while True:
                claves_actuales = escanear_matriz(bus)

                # Detectar botones recién pulsados
                nuevos_pulsados = claves_actuales - botones_pulsados_anterior
                for clave in nuevos_pulsados:
                    nombre = mapa_botones.get(clave, f"DESCONOCIDO ({clave})")
                    al_pulsar_boton(nombre)

                # Se ignoran las solturas: solo se anuncia la pulsación.

                botones_pulsados_anterior = claves_actuales
                time.sleep(0.02)  # Pausa de 20 ms como antirrebote (debounce)

        except KeyboardInterrupt:
            configurar_todo_entradas_pullup(bus)
            print("\nLectura detenida.")

if __name__ == "__main__":
    main()
