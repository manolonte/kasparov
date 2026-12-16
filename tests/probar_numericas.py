#!/usr/bin/env python3
import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x21  # MCP23017 (A0=VCC, A1=GND, A2=GND)

IODIRA = 0x00  # Dirección Puerto A (0 = salida, 1 = entrada)
IODIRB = 0x01  # Dirección Puerto B
OLATA = 0x14   # Latch de salida Puerto A
OLATB = 0x15   # Latch de salida Puerto B

# Ajusta si tu cableado es activo en alto
ACTIVE_LOW = True

RANKS = [
    ("1", 0),
    ("2", 1),
    ("3", 2),
    ("4", 3),
    ("5", 4),
    ("6", 5),
    ("7", 6),
    ("8", 7),
]  # Verticales (números) en Puerto B

DELAY = 0.5


def all_off_value():
    return 0xFF if ACTIVE_LOW else 0x00


def one_on_value(pin):
    """Valor para encender un solo bit del puerto."""
    if ACTIVE_LOW:
        return ~(1 << pin) & 0xFF
    return (1 << pin) & 0xFF


def set_port(bus, olat, pin_or_none):
    """Escribe un puerto: pin_or_none=None apaga todos."""
    if pin_or_none is None:
        bus.write_byte_data(DEVICE_ADDR, olat, all_off_value())
    else:
        bus.write_byte_data(DEVICE_ADDR, olat, one_on_value(pin_or_none))


def apagar_todo(bus):
    bus.write_byte_data(DEVICE_ADDR, OLATA, all_off_value())
    bus.write_byte_data(DEVICE_ADDR, OLATB, all_off_value())


def main():
    with SMBus(I2C_BUS) as bus:
        # Apagar antes de configurar como salidas (evita parpadeos)
        apagar_todo(bus)
        bus.write_byte_data(DEVICE_ADDR, IODIRA, 0x00)  # Puerto A como salida
        bus.write_byte_data(DEVICE_ADDR, IODIRB, 0x00)  # Puerto B como salida

        print(f"MCP23017 en 0x{DEVICE_ADDR:02X} - prueba de numéricas (Puerto B)")
        print("Ctrl+C para detener.\n")

        try:
            ciclo = 0
            while True:
                ciclo += 1
                print(f"=== Ciclo {ciclo} ===")
                for name, pin in RANKS:
                    set_port(bus, OLATB, pin)
                    print(f"   B{pin} -> {name}  (OLATB={one_on_value(pin):08b})")
                    time.sleep(DELAY)
                set_port(bus, OLATB, None)
                print()
                time.sleep(0.3)

        except KeyboardInterrupt:
            apagar_todo(bus)
            print("\nInterrumpido. Todos los LEDs apagados.")


if __name__ == "__main__":
    main()
