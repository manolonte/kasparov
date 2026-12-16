#!/usr/bin/env python3
"""
Test básico de pantalla OLED I2C (SSD1306) en la dirección 0x3C.

Esta pantalla es bicolor por hardware (128x64):
- Zona superior (aprox. 16 px): amarillo
- Zona inferior: azul

La librería dibuja en monocromo; el color se ve según la región física.

Dependencias (instalar en la Raspberry Pi si hace falta):
    pip install luma.oled pillow

Uso:
    python3 tests/test_oled.py
"""

import time

from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306


I2C_PORT = 1
I2C_ADDRESS = 0x3C
WIDTH = 128
HEIGHT = 64

# Región superior amarilla (habitual en módulos SSD1306 128x64 bicolor)
YELLOW_HEIGHT = 16


def draw_screen(device, header: str, lines: list[str]) -> None:
    """Dibuja cabecera en la zona amarilla y texto en la zona azul."""
    with canvas(device) as draw:
        # Marco exterior
        draw.rectangle(device.bounding_box, outline="white", fill="black")

        # Cabecera (zona amarilla)
        draw.text((4, 2), header, fill="white")

        # Separador entre zona amarilla y azul
        draw.line((0, YELLOW_HEIGHT, WIDTH - 1, YELLOW_HEIGHT), fill="white")

        # Texto principal (zona azul)
        y = YELLOW_HEIGHT + 4
        for line in lines:
            draw.text((4, y), line, fill="white")
            y += 12


def main() -> None:
    serial = i2c(port=I2C_PORT, address=I2C_ADDRESS)
    device = ssd1306(serial, width=WIDTH, height=HEIGHT)

    print(f"OLED detectada en I2C puerto {I2C_PORT}, dirección 0x{I2C_ADDRESS:02X}")
    print("Mostrando texto de prueba. Pulsa Ctrl+C para salir.")

    try:
        # Pantalla de bienvenida
        draw_screen(
            device,
            header="Kasparov Board",
            lines=[
                "OLED OK",
                f"I2C: 0x{I2C_ADDRESS:02X}",
                "Zona azul",
            ],
        )
        time.sleep(3)

        # Contador simple para confirmar refresco
        for i in range(1, 21):
            draw_screen(
                device,
                header="TEST OLED (amarillo)",
                lines=[
                    f"Contador: {i}/20",
                    "Texto en azul",
                    time.strftime("Hora: %H:%M:%S"),
                ],
            )
            time.sleep(1)

        # Mensaje final
        draw_screen(device, header="Prueba finalizada", lines=["Pantalla OK", "Saliendo..."])
        time.sleep(2)

    except KeyboardInterrupt:
        print("\nPrueba interrumpida por el usuario.")
    finally:
        # Limpia la pantalla al salir
        device.clear()
        device.hide()
        print("Pantalla limpiada.")


if __name__ == "__main__":
    main()
