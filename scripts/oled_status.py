#!/usr/bin/env python3
"""
Muestra el estado de red en la pantalla OLED (SSD1306 128x64 bicolor).

- Línea superior (amarilla): Kasparov
- Zona inferior (azul): IP actual o "Not connected"

Pensado para ejecutarse como servicio systemd al arranque.
"""

import argparse
import signal
import socket
import sys
import time

from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306


I2C_PORT = 1
I2C_ADDRESS = 0x3C
WIDTH = 128
HEIGHT = 64
YELLOW_HEIGHT = 16
REFRESH_SECONDS = 10

_shutdown_requested = False


def get_ip_address() -> str | None:
    """Obtiene la IP principal de salida (sin enviar datos)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # No se envía tráfico; se usa para resolver la interfaz de salida.
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        if ip and not ip.startswith("127."):
            return ip
        return None
    except OSError:
        return None
    finally:
        sock.close()


def draw_status(device, ip_address: str | None) -> None:
    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")

        # Cabecera (zona amarilla)
        draw.text((4, 2), "Kasparov Team Mate", fill="white")
        draw.line((0, YELLOW_HEIGHT, WIDTH - 1, YELLOW_HEIGHT), fill="white")

        # Estado (zona azul)
        if ip_address:
            draw.text((4, YELLOW_HEIGHT + 6), "IP address:", fill="white")
            draw.text((4, YELLOW_HEIGHT + 20), ip_address, fill="white")
        else:
            draw.text((4, YELLOW_HEIGHT + 6), "Not connected", fill="white")


def draw_message(device, title: str, lines) -> None:
    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")
        draw.text((4, 2), title, fill="white")
        draw.line((0, YELLOW_HEIGHT, WIDTH - 1, YELLOW_HEIGHT), fill="white")
        y = YELLOW_HEIGHT + 6
        for line in lines:
            draw.text((4, y), line, fill="white")
            y += 14


def _handle_sigterm(signum, frame) -> None:
    global _shutdown_requested
    _shutdown_requested = True


def run_status_loop(device) -> None:
    global _shutdown_requested
    last_ip = object()  # fuerza primer refresco
    while not _shutdown_requested:
        ip_address = get_ip_address()
        if ip_address != last_ip:
            draw_status(device, ip_address)
            last_ip = ip_address
        # Sleep in small increments to react faster to shutdown signal
        for _ in range(REFRESH_SECONDS * 10):
            if _shutdown_requested:
                break
            time.sleep(0.1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final-message", action="store_true", help="Show final shutdown message and keep it")
    args = parser.parse_args()

    signal.signal(signal.SIGTERM, _handle_sigterm)
    signal.signal(signal.SIGINT, _handle_sigterm)

    serial = i2c(port=I2C_PORT, address=I2C_ADDRESS)
    device = ssd1306(serial, width=WIDTH, height=HEIGHT)

    if args.final_message:
        draw_message(device, "Kasparov Team Mate", ["Wait a few minutes", "and unplug me", "Good bye"])
        while True:
            time.sleep(60)
        return

    run_status_loop(device)

    # Shutdown sequence: keep "Shutting down..." visible, then show final near the end
    draw_message(device, "Kasparov Team Mate", ["Shutting down..."])
    # Wait most of TimeoutStopSec (service sets 30s), then show final
    for _ in range(24 * 10):
        time.sleep(0.1)
    draw_message(device, "Kasparov Team Mate", ["Wait a few minutes", "and unplug me", "Good bye"])
    # Hold until killed
    while True:
        time.sleep(60)


if __name__ == "__main__":
    main()
