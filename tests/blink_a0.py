import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x20

IODIRA = 0x00   # I/O Direction Register for Port A (1 = Input, 0 = Output)
OLATA  = 0x14   # Output Latch Register for Port A
PIN_A0 = 0x01   # Bit 0 corresponds to Pin A0 (0b00000001)

with SMBus(I2C_BUS) as bus:
    # 1. Start with all Port A pins HIGH (LED OFF) before setting as output
    # This prevents a brief accidental flash when switching direction
    bus.write_byte_data(DEVICE_ADDR, OLATA, 0xFF)
    
    # 2. Set Pin A0 as output (0), keep A1-A7 as inputs (1) -> 0b11111110 (0xFE)
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFE)
    
    print("Blinking Active-Low LED on Pin A0. Press Ctrl+C to stop.")
    try:
        while True:
            # Read current output states so we don't disturb other pins
            current_state = bus.read_byte_data(DEVICE_ADDR, OLATA)
            
            # Clear bit 0 (LOW) -> LED ON
            bus.write_byte_data(DEVICE_ADDR, OLATA, current_state & ~PIN_A0)
            print("Pin A0: LOW  (LED ON)")
            time.sleep(1)
            
            # Set bit 0 (HIGH) -> LED OFF
            bus.write_byte_data(DEVICE_ADDR, OLATA, current_state | PIN_A0)
            print("Pin A0: HIGH (LED OFF)")
            time.sleep(1)
            
    except KeyboardInterrupt:
        # Ensure LED is turned OFF (HIGH) when exiting
        current_state = bus.read_byte_data(DEVICE_ADDR, OLATA)
        bus.write_byte_data(DEVICE_ADDR, OLATA, current_state | PIN_A0)
        print("\nStopped. LED turned OFF.")

