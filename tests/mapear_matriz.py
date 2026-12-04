import json
import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x20
ARCHIVO_SALIDA = "matriz_botones.json"

# Registros del MCP23017
IODIRA = 0x00  # Dirección Port A (1 = Entrada, 0 = Salida)
IODIRB = 0x01  # Dirección Port B
GPPUA  = 0x0C  # Pull-up interno Port A (1 = Activado)
GPPUB  = 0x0D  # Pull-up interno Port B
GPIOA  = 0x12  # Lectura Port A
GPIOB  = 0x13  # Lectura Port B
OLATA  = 0x14  # Salida Port A
OLATB  = 0x15  # Salida Port B

# Definición de los 12 pines activos: (Nombre, Puerto, Bit 0-7)
PINES = [
    ("A0", "A", 0), ("A1", "A", 1), ("A2", "A", 2), ("A3", "A", 3),
    ("A4", "A", 4), ("A5", "A", 5), ("A6", "A", 6), ("A7", "A", 7),
    ("B0", "B", 0), ("B1", "B", 1), ("B2", "B", 2), ("B3", "B", 3),
]

def configurar_todo_entradas_pullup(bus):
    """Pone los 16 pines como entrada y activa las resistencias pull-up internas."""
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, GPPUA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, GPPUB, 0xFF)

def detectar_par_activo(bus):
    """Barre los 12 pines poniendo uno a LOW cada vez y devuelve el par conectado."""
    for nombre_drv, puerto_drv, bit_drv in PINES:
        # 1. Configurar todos como entrada antes de cambiar el pin activo
        bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
        bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)

        # 2. Poner el pin excitador (driver) como salida en estado LOW (0)
        if puerto_drv == "A":
            bus.write_byte_data(DEVICE_ADDR, OLATA, ~(1 << bit_drv) & 0xFF)
            bus.write_byte_data(DEVICE_ADDR, IODIRA, ~(1 << bit_drv) & 0xFF)
        else:
            bus.write_byte_data(DEVICE_ADDR, OLATB, ~(1 << bit_drv) & 0xFF)
            bus.write_byte_data(DEVICE_ADDR, IODIRB, ~(1 << bit_drv) & 0xFF)

        # 3. Leer el estado de ambos puertos
        estado_a = bus.read_byte_data(DEVICE_ADDR, GPIOA)
        estado_b = bus.read_byte_data(DEVICE_ADDR, GPIOB)

        # 4. Comprobar si alguno de los otros 11 pines ha caído a LOW (0)
        for nombre_sens, puerto_sens, bit_sens in PINES:
            if nombre_drv == nombre_sens:
                continue

            valor = (estado_a >> bit_sens) & 1 if puerto_sens == "A" else (estado_b >> bit_sens) & 1
            if valor == 0:
                # Restaurar entradas y devolver el par ordenado alfabéticamente
                bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
                bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)
                return tuple(sorted([nombre_drv, nombre_sens]))

    # Restaurar entradas si no hay pulsación
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
    bus.write_byte_data(DEVICE_ADDR, IODIRB, 0xFF)
    return None

def main():
    mapa_botones = {}
    contador = 1

    with SMBus(I2C_BUS) as bus:
        configurar_todo_entradas_pullup(bus)
        print("=== ESCÁNER DE MATRIZ DE BOTONES (MCP23017 @ 0x20) ===")
        print("Pulsa los botones uno a uno. Pulsa Ctrl+C cuando termines.\n")

        try:
            while True:
                par = detectar_par_activo(bus)
                if par:
                    clave_pines = f"{par[0]}-{par[1]}"
                    print(f"\n[Detectado] Pines conectados: {par[0]} y {par[1]}")

                    # Esperar a que sueltes el botón (antirrebote / evitar lecturas dobles)
                    print("Suelta el botón...")
                    while detectar_par_activo(bus) is not None:
                        time.sleep(0.05)

                    # Pedir nombre o asignar uno automático
                    nombre = input(f"Nombre para este botón (Enter para 'BTN_{contador:02d}'): ").strip()
                    if not nombre:
                        nombre = f"BTN_{contador:02d}"

                    mapa_botones[nombre] = {
                        "pines": list(par),
                        "clave": clave_pines
                    }
                    contador += 1

                    # Guardar inmediatamente en el JSON por seguridad
                    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
                        json.dump(mapa_botones, f, indent=4, ensure_ascii=False)

                    print(f"Guardado '{nombre}' -> {list(par)} en {ARCHIVO_SALIDA}\n")
                    print("Listo para el siguiente botón...")

                time.sleep(0.05)

        except KeyboardInterrupt:
            configurar_todo_entradas_pullup(bus)
            print(f"\nEscaneo finalizado. Total botones guardados: {len(mapa_botones)}")
            print(f"Archivo generado: {ARCHIVO_SALIDA}")

if __name__ == "__main__":
    main()

