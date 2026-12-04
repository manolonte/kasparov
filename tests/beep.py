import math
import struct
import subprocess
import time

def pitido(frecuencia=880, duracion=0.25, volumen=0.5, sample_rate=44100):
    """Genera y reproduce una onda senoidal limpia por la salida de audio."""
    num_muestras = int(sample_rate * duracion)
    amplitud = int(32767 * max(0.0, min(volumen, 1.0)))
    
    # Generar muestras de audio PCM de 16 bits
    buffer = bytearray()
    for i in range(num_muestras):
        # Pequeño fundido de entrada/salida (5 ms) para evitar clics secos
        fade = 1.0
        fade_samples = int(sample_rate * 0.005)
        if i < fade_samples:
            fade = i / fade_samples
        elif i > num_muestras - fade_samples:
            fade = (num_muestras - i) / fade_samples
            
        valor = int(amplitud * fade * math.sin(2 * math.pi * frecuencia * i / sample_rate))
        buffer.extend(struct.pack('<h', valor))

    # Enviar directamente a ALSA mediante aplay
    proceso = subprocess.Popen(
        ['aplay', '-q', '-f', 'S16_LE', '-r', str(sample_rate), '-c', '1'],
        stdin=subprocess.PIPE
    )
    proceso.communicate(input=bytes(buffer))

if __name__ == '__main__':
    print("Probando pitidos...")
    
    # 1. Pitido corto estándar (La5 - 880 Hz)
    pitido(frecuencia=880, duracion=0.2, volumen=0.6)
    time.sleep(0.3)
    
    # 2. Doble pitido de confirmación
    pitido(frecuencia=1000, duracion=0.12, volumen=0.6)
    time.sleep(0.08)
    pitido(frecuencia=1320, duracion=0.18, volumen=0.6)
    time.sleep(0.4)
    
    # 3. Tono de error más grave
    pitido(frecuencia=330, duracion=0.45, volumen=0.6)
    print("Prueba finalizada.")

