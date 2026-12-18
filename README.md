# Mod: Saitek Kasparov Team Mate a Tablero Conectado (Raspberry Pi 3 A+ + 3× MCP23017 I2C)

Este proyecto transforma una computadora de ajedrez clásica **Saitek Kasparov Team Mate** en un tablero electrónico autónomo y conectado mediante **Wi-Fi (Lichess Board API)**, **Bluetooth** y motores locales (**Stockfish** en Linux), utilizando una **Raspberry Pi 3 Model A+** y **tres expansores I2C MCP23017** (48 pines GPIO adicionales) para controlar todos los botones, LEDs de coordenadas y LEDs de estado del tablero.

* * *

## 1\. Arquitectura y Reparto de Hardware

Al utilizar **3 chips MCP23017** sobre el bus I2C de la Raspberry Pi 3 A+ (`GPIO 2 / SDA` y `GPIO 3 / SCL`), apenas ocupamos **18 pines** del cabezal de 40 pines de la Pi y tenemos capacidad para gestionar la matriz 8×8, hasta 16 botones físicos y hasta 32 LEDs individuales.

| Dispositivo / Bus | Dirección / Pines RPi | Función asignada |
| :--- | :---: | :--- |
| **Matriz Tablero 8×8** | `16 pines GPIO nativos` | Escaneo rápido de las 64 casillas de presión |
| **MCP23017 #1 (Botones)** | I2C `0x20` (`SDA` / `SCL`) | Lectura de hasta 16 botones del panel (New Game, Take Back, Level, etc.) |
| **MCP23017 #2 (LEDs Coord.)** | I2C `0x21` (`SDA` / `SCL`) | Control de los 16 LEDs de coordenadas (Columnas A–H y Filas 1–8) |
| **MCP23017 #3 (LEDs Estado)** | I2C `0x22` (`SDA` / `SCL`) | Control de LEDs adicionales de estado (Turno Blanco/Negro, Jaque, Wi-Fi, Modo) |

* * *

## 2\. Materiales necesarios

- **Tablero base:** Saitek Kasparov Team Mate.
- **Ordenador embebido:** 1× **Raspberry Pi 3 Model A+** (con fuente de alimentación Micro-USB de 5V / 2.5A y tarjeta microSD con **Raspberry Pi OS Lite**).
- **Expansores I2C:** 3× integrados o módulos **MCP23017** (16 canales I/O cada uno).
- **Protección de LEDs:** 24× a 32× resistencias de **330 Ω** (una en serie por cada LED conectado a los MCP23017).
- **Resistencias Pull-up I2C:** 2× resistencias de **4.7 kΩ** para las líneas `SDA` y `SCL` (solo necesarias si usas chips MCP23017 sueltos en lugar de placas comerciales que ya las incluyen).
- **Cableado y herramientas:** Cable Dupont hembra-hembra, placa perforada (protoboard soldable), multímetro y soldador de estaño.

* * *

## 3\. Configuración de Direcciones I2C (3× MCP23017)

Todos los chips MCP23017 comparten las líneas `SDA` (pin físico 3 / `GPIO 2`), `SCL` (pin físico 5 / `GPIO 3`), `VDD` (`3.3V`, pin físico 1) y `VSS` (`GND`, pin físico 6). Además, conecta el pin **`RESET`** (pin 18 del DIP) de cada chip a **`3.3V`** para evitar reinicios aleatorios.

Para que no haya conflictos en el bus, configura los pines de dirección **`A0`, `A1` y `A2`** de cada integrado según esta tabla:

| Chip | Pin `A0` | Pin `A1` | Pin `A2` | Dirección I2C resultante | Uso |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **MCP23017 #1** | `GND` | `GND` | `GND` | **`0x20`** | Botones del panel |
| **MCP23017 #2** | `3.3V` | `GND` | `GND` | **`0x21`** | 16 LEDs de coordenadas (A–H, 1–8) |
| **MCP23017 #3** | `GND` | `3.3V` | `GND` | **`0x22`** | LEDs de estado y auxiliares |

* * *

## 4\. Esquema de Conexiones con Raspberry Pi 3 A+

### Pinout de la Matriz 8×8 (Directo a GPIO de la Pi)

| Función Saitek | Pin BCM Raspberry Pi | Pin Físico (Cabezal 40 pines) |
| :--- | :---: | :---: |
| **Fila 1** | `GPIO 5` | Pin 29 |
| **Fila 2** | `GPIO 6` | Pin 31 |
| **Fila 3** | `GPIO 13` | Pin 33 |
| **Fila 4** | `GPIO 19` | Pin 35 |
| **Fila 5** | `GPIO 26` | Pin 37 |
| **Fila 6** | `GPIO 12` | Pin 32 |
| **Fila 7** | `GPIO 16` | Pin 36 |
| **Fila 8** | `GPIO 20` | Pin 38 |
| **Columna A** | `GPIO 17` | Pin 11 |
| **Columna B** | `GPIO 27` | Pin 13 |
| **Columna C** | `GPIO 22` | Pin 15 |
| **Columna D** | `GPIO 23` | Pin 16 |
| **Columna E** | `GPIO 24` | Pin 18 |
| **Columna F** | `GPIO 25` | Pin 22 |
| **Columna G** | `GPIO 4` | Pin 7 |
| **Columna H** | `GPIO 18` | Pin 12 |

### Diagrama general del Bus I2C

```text
+-----------------------------------+           +---------------------------+
|   MATRIZ SAITEK TEAM MATE (8x8)   |           |    RASPBERRY PI 3 A+      |
|                                   |           |                           |
|  Filas (1-8) ---------------------+---------->| GPIO 5,6,13,19,26,12,16,20|
|  Columnas (A-H) ------------------+---------->| GPIO 17,27,22,23,24,25,4,18|
+-----------------------------------+           +-------------+-------------+
                                                              |
                                                 Bus I2C (3.3V / GND / SDA / SCL)
                                                 GPIO 2 (SDA) y GPIO 3 (SCL)
                                                              |
                     +----------------------------------------+----------------------------------------+
                     |                                        |                                        |
                     v                                        v                                        v
        +-------------------------+              +-------------------------+              +-------------------------+
        |   MCP23017 #1 (0x20)    |              |   MCP23017 #2 (0x21)    |              |   MCP23017 #3 (0x22)    |
        |   (Entradas Pull-Up)    |              |   (Salidas + 330 Ohm)   |              |   (Salidas + 330 Ohm)   |
        +-------------------------+              +-------------------------+              +-------------------------+
        | GPA0..7 / GPB0..7       |              | GPA0..7 -> LEDs Col A-H |              | GPA0 -> LED Turno Blancas|
        | -> Botones Panel Saitek |              | GPB0..7 -> LEDs Fila 1-8|              | GPA1 -> LED Turno Negras |
        | (New Game, Take Back,   |              |                         |              | GPA2 -> LED Jaque / Info |
        |  Level, Mode, etc.)     |              |                         |              | GPA3 -> LED Modo Lichess |
        +-------------------------+              +-------------------------+              +-------------------------+
```

> **Consejo de alimentación y corriente:** Cada pin del MCP23017 soporta hasta 25 mA, pero el máximo total combinado por chip es de **125 mA**. Usando resistencias de **330 Ω** a `3.3V`, cada LED consume apenas ~4–5 mA, por lo que incluso encendiendo varios LEDs simultáneamente en un mismo chip no superarás los 40–50 mA, operando de forma totalmente segura.

* * *

## 5\. Preparación del Sistema en Raspberry Pi OS Lite

1.  **Habilitar el bus I2C en Linux:**
    
    ```bash
    sudo raspi-config nonint do_i2c 0
    ```
    
2.  **Instalar herramientas I2C, Stockfish y dependencias de Python:**
    
    ```bash
    sudo apt update
    sudo apt install -y python3-pip python3-lgpio i2c-tools stockfish
    pip3 install --break-system-packages chess requests adafruit-circuitpython-mcp230xx
    ```
    
3.  **Verificar que la Raspberry Pi detecta los 3 chips I2C:**  
    Ejecuta `i2cdetect -y 1` en la terminal. Deberías ver aparecer las direcciones **`20`**, **`21`** y **`22`** en la tabla:
    
    ```text
         0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
    00:                         -- -- -- -- -- -- -- --
    10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
    20: 20 21 22 -- -- -- -- -- -- -- -- -- -- -- -- --
    ```
    

* * *

## 6\. Software Completo en Python (`saitek_pi_i2c.py`)

Este script gestiona:

- El escaneo continuo de la matriz 8×8 del tablero mediante `lgpio`.
- La lectura de los **botones físicos** en el **MCP23017 (`0x20`)** (por ejemplo: *Nueva partida*, *Deshacer jugada*, *Alternar modo Stockfish / Lichess* y *Subir/Bajar nivel*).
- El encendido de los **16 LEDs de coordenadas** en el **MCP23017 (`0x21`)** y los **LEDs de estado** en el **MCP23017 (`0x22`)**.
- La partida local contra **Stockfish** o en tiempo real contra **Lichess** mediante su Board API.

```python
import time
import threading
import requests
import lgpio
import board
import busio
import digitalio
import chess
import chess.engine
from adafruit_mcp230xx.mcp23017 import MCP23017

# ================= CONFIGURACIÓN USUARIO =================
LICHESS_TOKEN  = "lip_TU_TOKEN_DE_LICHESS"
STOCKFISH_PATH = "/usr/games/stockfish"
START_MODE     = "STOCKFISH"  # "STOCKFISH" o "LICHESS"
# =========================================================

# Pines BCM Matriz 8x8 en Raspberry Pi 3 A+
ROW_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
COL_PINS = [17, 27, 22, 23, 24, 25, 4, 18]

COLS_CHAR = "abcdefgh"
ROWS_CHAR = "12345678"

# Inicializar GPIO nativo (Matriz 8x8)
chip = lgpio.gpiochip_open(0)
for r in ROW_PINS:
    lgpio.gpio_claim_output(chip, r, 1)
for c in COL_PINS:
    lgpio.gpio_claim_input(chip, c, lgpio.SET_PULL_UP)

# Inicializar Bus I2C y los 3 chips MCP23017
i2c = busio.I2C(board.SCL, board.SDA)
mcp_buttons = MCP23017(i2c, address=0x20)  # Chip #1: Botones
mcp_coords  = MCP23017(i2c, address=0x21)  # Chip #2: 16 LEDs coordenadas
mcp_status  = MCP23017(i2c, address=0x22)  # Chip #3: LEDs de estado

# Configurar Chip #1 (0x20): Botones con Pull-Up interno
buttons = []
for i in range(16):
    btn = mcp_buttons.get_pin(i)
    btn.direction = digitalio.Direction.INPUT
    btn.pull = digitalio.Pull.UP
    buttons.append(btn)

# Mapeo sugerido de botones físicos en MCP23017 #1 (ajustar según cableado)
BTN_NEW_GAME  = 0  # GPA0: Reiniciar partida
BTN_TAKE_BACK = 1  # GPA1: Deshacer última jugada (modo Stockfish)
BTN_MODE      = 2  # GPA2: Cambiar entre Stockfish y Lichess
BTN_LEVEL_UP  = 3  # GPA3: Subir nivel de dificultad de Stockfish

# Configurar Chip #2 (0x21): 16 LEDs de coordenadas
# Pines 0..7 (GPA0..7) = Columnas A..H | Pines 8..15 (GPB0..7) = Filas 1..8
coord_leds = []
for i in range(16):
    led = mcp_coords.get_pin(i)
    led.direction = digitalio.Direction.OUTPUT
    led.value = False
    coord_leds.append(led)

# Configurar Chip #3 (0x22): LEDs de estado
status_leds = []
for i in range(16):
    led = mcp_status.get_pin(i)
    led.direction = digitalio.Direction.OUTPUT
    led.value = False
    status_leds.append(led)

LED_WHITE_TURN = 0  # GPA0: Turno Blancas / Tu turno
LED_BLACK_TURN = 1  # GPA1: Turno Negras / Pensando
LED_CHECK      = 2  # GPA2: Jaque o aviso de jugada ilegal
LED_LICHESS    = 3  # GPA3: Encendido = Modo Lichess | Apagado = Modo Stockfish

# ---------------- FUNCIONES DE LEDS ----------------
def clear_coord_leds():
    for led in coord_leds:
        led.value = False

def light_square(sq):
    clear_coord_leds()
    if len(sq) < 2:
        return
    c = COLS_CHAR.find(sq[0])
    r = ROWS_CHAR.find(sq[1])
    if 0 <= c < 8 and 0 <= r < 8:
        coord_leds[c].value = True      # Columna A-H (GPA0..7)
        coord_leds[8 + r].value = True  # Fila 1-8 (GPB0..7)

def show_move_on_leds(uci_move):
    if len(uci_move) < 4:
        return
    from_sq = uci_move[0:2]
    to_sq   = uci_move[2:4]
    for _ in range(3):
        light_square(from_sq)
        time.sleep(0.35)
        light_square(to_sq)
        time.sleep(0.35)
    clear_coord_leds()

def update_status_leds(board_obj, mode):
    status_leds[LED_WHITE_TURN].value = (board_obj.turn == chess.WHITE)
    status_leds[LED_BLACK_TURN].value = (board_obj.turn == chess.BLACK)
    status_leds[LED_CHECK].value      = board_obj.is_check()
    status_leds[LED_LICHESS].value    = (mode == "LICHESS")

# ---------------- ESCANEO MATRIZ 8x8 ----------------
def scan_matrix():
    for r_idx, r_pin in enumerate(ROW_PINS):
        lgpio.gpio_write(chip, r_pin, 0)
        time.sleep(0.00005)
        for c_idx, c_pin in enumerate(COL_PINS):
            if lgpio.gpio_read(chip, c_pin) == 0:
                lgpio.gpio_write(chip, r_pin, 1)
                return COLS_CHAR[c_idx] + ROWS_CHAR[r_idx]
        lgpio.gpio_write(chip, r_pin, 1)
    return ""

# ---------------- LICHESS BOARD API ----------------
def lichess_headers():
    return {"Authorization": f"Bearer {LICHESS_TOKEN}"}

def get_active_lichess_game():
    try:
        r = requests.get("https://lichess.org/api/account/playing", headers=lichess_headers(), timeout=5)
        if r.status_code == 200:
            games = r.json().get("nowPlaying", [])
            if games:
                return games[0]["gameId"], games[0].get("lastMove", ""), games[0].get("isMyTurn", False)
    except Exception:
        pass
    return "", "", False

def send_lichess_move(game_id, uci_move):
    try:
        url = f"https://lichess.org/api/board/game/{game_id}/move/{uci_move}"
        r = requests.post(url, headers=lichess_headers(), timeout=5)
        return r.status_code == 200
    except Exception:
        return False

# ---------------- BUCLE PRINCIPAL ----------------
def main():
    mode = START_MODE
    board_obj = chess.Board()
    skill_level = 5

    engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    engine.configure({"Hash": 64, "Threads": 2, "Skill Level": skill_level})

    origin_sq = ""
    last_debounce = 0
    last_btn_time = 0
    last_lichess_poll = 0
    active_game_id = ""
    last_opponent_move = ""

    clear_coord_leds()
    update_status_leds(board_obj, mode)
    print(f"Saitek Raspberry Pi 3 A+ listo. Modo inicial: {mode}")

    try:
        while True:
            now = time.monotonic()

            # 1. Leer botones físicos del panel (MCP23017 #1 - 0x20)
            if now - last_btn_time > 0.35:
                if not buttons[BTN_NEW_GAME].value:
                    last_btn_time = now
                    board_obj.reset()
                    origin_sq = ""
                    clear_coord_leds()
                    update_status_leds(board_obj, mode)
                    print("Nueva partida iniciada.")

                elif not buttons[BTN_TAKE_BACK].value and mode == "STOCKFISH":
                    last_btn_time = now
                    if len(board_obj.move_stack) >= 2:
                        board_obj.pop()
                        board_obj.pop()
                        origin_sq = ""
                        clear_coord_leds()
                        update_status_leds(board_obj, mode)
                        print("Jugada deshecha.")

                elif not buttons[BTN_MODE].value:
                    last_btn_time = now
                    mode = "LICHESS" if mode == "STOCKFISH" else "STOCKFISH"
                    board_obj.reset()
                    origin_sq = ""
                    clear_coord_leds()
                    update_status_leds(board_obj, mode)
                    print(f"Modo cambiado a: {mode}")

                elif not buttons[BTN_LEVEL_UP].value and mode == "STOCKFISH":
                    last_btn_time = now
                    skill_level = (skill_level + 3) % 21
                    engine.configure({"Skill Level": skill_level})
                    print(f"Nivel Stockfish: {skill_level}/20")

            # 2. Consultar estado de Lichess cada 2 segundos si está en modo LICHESS
            if mode == "LICHESS" and (now - last_lichess_poll > 2.0):
                last_lichess_poll = now
                gid, last_mv, my_turn = get_active_lichess_game()
                active_game_id = gid
                if gid and my_turn and last_mv and last_mv != last_opponent_move:
                    last_opponent_move = last_mv
                    print(f"Jugada rival Lichess: {last_mv}")
                    show_move_on_leds(last_mv)

            # 3. Leer pulsación en la matriz del tablero
            pressed = scan_matrix()
            if pressed and (now - last_debounce > 0.25):
                last_debounce = now

                if origin_sq == "":
                    origin_sq = pressed
                    light_square(origin_sq)
                elif pressed == origin_sq:
                    origin_sq = ""
                    clear_coord_leds()
                else:
                    uci_str = origin_sq + pressed
                    origin_sq = ""
                    clear_coord_leds()

                    if mode == "STOCKFISH":
                        try:
                            move = chess.Move.from_uci(uci_str)
                            if chess.Move.from_uci(uci_str + "q") in board_obj.legal_moves:
                                move = chess.Move.from_uci(uci_str + "q")

                            if move in board_obj.legal_moves:
                                board_obj.push(move)
                                update_status_leds(board_obj, mode)
                                print(f"Tú: {move.uci()}")

                                if not board_obj.is_game_over():
                                    result = engine.play(board_obj, chess.engine.Limit(time=0.4))
                                    board_obj.push(result.move)
                                    print(f"Stockfish: {result.move.uci()}")
                                    show_move_on_leds(result.move.uci())
                                    update_status_leds(board_obj, mode)
                            else:
                                print(f"Movimiento ilegal: {uci_str}")
                                for _ in range(2):
                                    status_leds[LED_CHECK].value = True
                                    time.sleep(0.15)
                                    status_leds[LED_CHECK].value = False
                                    time.sleep(0.15)
                                update_status_leds(board_obj, mode)
                        except ValueError:
                            pass

                    elif mode == "LICHESS" and active_game_id:
                        last_opponent_move = uci_str
                        if send_lichess_move(active_game_id, uci_str):
                            print(f"Enviado a Lichess: {uci_str}")
                        else:
                            print(f"Movimiento rechazado por Lichess: {uci_str}")

            time.sleep(0.015)

    except KeyboardInterrupt:
        print("Saliendo...")
    finally:
        clear_coord_leds()
        for led in status_leds:
            led.value = False
        engine.quit()
        lgpio.gpiochip_close(chip)

if __name__ == "__main__":
    main()
```

* * *

## 7\. Arranque Automático al Encender (`systemd`)

Para que el tablero arranque directamente listo para jugar sin necesidad de conectar monitor ni teclado a la Raspberry Pi 3 A+:

1.  Crea el archivo de servicio:
    
    ```bash
    sudo nano /etc/systemd/system/saitek-chess.service
    ```
    
2.  Pega el siguiente contenido (ajusta la ruta si guardaste el script en otra carpeta):
    
    ```ini
    [Unit]
    Description=Saitek Kasparov Team Mate I2C Chess Board
    After=network-online.target
    Wants=network-online.target
    
    [Service]
    ExecStart=/usr/bin/python3 /home/pi/saitek_pi_i2c.py
    WorkingDirectory=/home/pi
    StandardOutput=inherit
    StandardError=inherit
    Restart=always
    User=pi
    
    [Install]
    WantedBy=multi-user.target
    ```
    
3.  Activa el servicio:
    
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable saitek-chess.service
    sudo systemctl start saitek-chess.service
    ```
    

* * *

## 8\. Enlaces y Referencias Técnicas

- **Hoja de datos oficial MCP23017 (Microchip):** https://ww1.microchip.com/downloads/en/devicedoc/20001952c.pdf
- **Librería Adafruit CircuitPython MCP230xx:** https://docs.circuitpython.org/projects/mcp230xx/en/latest/
- **Documentación oficial Lichess Board API:** https://lichess.org/api#tag/Board
- **Librería `python-chess` (UCI y reglas):** https://python-chess.readthedocs.io/
- **Pinout interactivo Raspberry Pi (40 pines):** https://pinout.xyz/

&nbsp;

## 9\. Notas

Los leds van en **Activo en bajo**, por estabilidad y por la construcción original del aparato. Por lo tanto, el estado de encendido del led debe ser False

<div class="joplin-table-wrapper"><table class="nOQsj jop-noMdConv" data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);"><tbody data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" class="jop-noMdConv"><tr class="l2uqvb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" data-visible="1" data-sfc-cp="" jsaction="" jscontroller="zVAPJb#QvDBvf" data-sfc-root="c" jsuid="ghSD8c_48" data-ved="2ahUKEwjUk-eTo7KYAxVMBfsDHc-zHtkQw4oVegYIAggXEAE" data-complete="true" data-processed="true"><th class="BSFG4e jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="qmn2r#iLQbnd" data-sfc-root="c" jsuid="ghSD8c_49" data-complete="true" data-processed="true">Configuración</th><th class="BSFG4e jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="qmn2r#iLQbnd" data-sfc-root="c" jsuid="ghSD8c_4a" data-complete="true" data-processed="true">Conexión física</th><th class="BSFG4e jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="qmn2r#iLQbnd" data-sfc-root="c" jsuid="ghSD8c_4b" data-complete="true" data-processed="true">Lógica de encendido</th><th class="BSFG4e jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="qmn2r#iLQbnd" data-sfc-root="c" jsuid="ghSD8c_4c" data-complete="true" data-processed="true">Ventaja</th></tr><tr class="l2uqvb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" data-visible="1" data-sfc-cp="" jsaction="" jscontroller="zVAPJb#QvDBvf" data-sfc-root="c" jsuid="ghSD8c_4d" data-ved="2ahUKEwjUk-eTo7KYAxVMBfsDHc-zHtkQw4oVegYIAggXEAI" data-complete="true" data-processed="true"><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4e" data-complete="true" data-processed="true"><strong class="rQesXe MPyX jop-noMdConv" data-sfc-cp="" jsaction="" jscontroller="tP2kf#s32ZS" data-sfc-root="c" jsuid="ghSD8c_4f" data-complete="true" data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);">Activo en alto (Source)</strong></td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4g" data-complete="true" data-processed="true">Pin GPIO → Resistencia → Ánodo (+) del LED; Cátodo (-) → <strong class="rQesXe MPyX jop-noMdConv" data-sfc-cp="" jsaction="" jscontroller="tP2kf#s32ZS" data-sfc-root="c" jsuid="ghSD8c_4h" data-complete="true" data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);">GND</strong></td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4i" data-complete="true" data-processed="true"><code dir="ltr" class="KDcb0c jop-noMdConv" jsaction="" jscontroller="hNviFe#redMub" data-sfc-root="c" jsuid="ghSD8c_4j" data-complete="true" data-sae="" style="font-family: monospace; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(240, 242, 245);">HIGH</code> (1) enciende el LED</td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(220, 223, 229);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4k" data-complete="true" data-processed="true">Más intuitiva al programar.</td></tr><tr class="l2uqvb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" data-visible="1" data-sfc-cp="" jsaction="" jscontroller="zVAPJb#QvDBvf" data-sfc-root="c" jsuid="ghSD8c_4l" data-ved="2ahUKEwjUk-eTo7KYAxVMBfsDHc-zHtkQw4oVegYIAggXEAM" data-complete="true" data-processed="true"><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4m" data-complete="true" data-processed="true"><strong class="rQesXe MPyX jop-noMdConv" data-sfc-cp="" jsaction="" jscontroller="tP2kf#s32ZS" data-sfc-root="c" jsuid="ghSD8c_4n" data-complete="true" data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);">Activo en bajo (Sink)</strong></td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4o" data-complete="true" data-processed="true"><strong class="rQesXe MPyX jop-noMdConv" data-sfc-cp="" jsaction="" jscontroller="tP2kf#s32ZS" data-sfc-root="c" jsuid="ghSD8c_4p" data-complete="true" data-processed="true" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: bold; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);">VDD</strong> → Resistencia → Ánodo (+) del LED; Cátodo (-) → Pin GPIO</td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4q" data-complete="true" data-processed="true"><code dir="ltr" class="KDcb0c jop-noMdConv" jsaction="" jscontroller="hNviFe#redMub" data-sfc-root="c" jsuid="ghSD8c_4r" data-complete="true" data-sae="" style="font-family: monospace; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 1px solid rgb(240, 242, 245);">LOW</code> (0) enciende el LED</td><td class="Vk1lqb jop-noMdConv" style="font-family: 'Google Sans', Arial, sans-serif, 'Noto Color Emoji'; font-size: 14px; font-weight: 400; margin: 0px; text-decoration: none; border-bottom: 0px rgb(10, 10, 10);" colspan="undefined" data-sfc-cp="" jsaction="" jscontroller="v76eI#SQTCXd" data-sfc-root="c" jsuid="ghSD8c_4s" data-complete="true" data-processed="true" aria-owns="action-menu-parent-container"><p>Mayor estabilidad térmica si enciendes varios a la vez.</p></td></tr></tbody></table>

## 10\. I2C PCB pinout

## 11\. RPi A+ pinout

## 12\. Lichess API token

## 13\. Mi proyecto en github

https://github.com/manolonte/kasparov

&nbsp;

&nbsp;

</div>
