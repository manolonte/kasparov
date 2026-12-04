import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x22

IODIRA = 0x00   # I/O Direction Register for Port A
OLATA  = 0x14   # Output Latch Register for Port A

with SMBus(I2C_BUS) as bus:
    # 1. Set all Port A pins HIGH (all LEDs OFF) before switching to output
    bus.write_byte_data(DEVICE_ADDR, OLATA, 0xFF)
    
    # 2. Configure all pins A0-A7 as outputs (0x00 = 0b00000000)
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0x00)
    
    print("Chasing active-low LEDs from A0 to A7. Press Ctrl+C to stop.")
    try:
        while True:
            for pin in range(8):
                # Shift 1 to the active pin position, then invert (~) for active-low
                # Example for pin 0: ~(0b00000001) & 0xFF = 0b11111110 (0xFE)
                state = ~(1 << pin) & 0xFF
                
                bus.write_byte_data(DEVICE_ADDR, OLATA, state)
                print(f"Pin A{pin}: LOW (LED ON)  | OLATA: {state:08b}")
                time.sleep(0.1)
                
    except KeyboardInterrupt:
        # Turn all LEDs OFF (all HIGH) on exit
        bus.write_byte_data(DEVICE_ADDR, OLATA, 0xFF)
        print("\nStopped. All LEDs turned OFF.")

