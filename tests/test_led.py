import time
from smbus2 import SMBus

I2C_BUS = 1
DEVICE_ADDR = 0x20
IODIRA = 0x00   # Direction register for Port A
GPIOA = 0x12    # Input/Output register for Port A
PIN_A0 = 0x01   # Bit 0 corresponds to A0

with SMBus(I2C_BUS) as bus:
    # Set all pins on Port A as inputs (1 = input, 0 = output)
    bus.write_byte_data(DEVICE_ADDR, IODIRA, 0xFF)
    
    print("Monitoring Pin A0 (Active Low). Press Ctrl+C to stop.")
    try:
        while True:
            state = bus.read_byte_data(DEVICE_ADDR, GPIOA)
            
            # Active low: 0 means triggered/active, 1 means idle/high
            if (state & PIN_A0) == 0:
                print("Pin A0 is ACTIVE (LOW)")
            else:
                print("Pin A0 is INACTIVE (HIGH)")
                
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nTest stopped.")

