from machine import Pin, PWM, ADC
import time

# === PWM na GPIO0 ===
pwm = PWM(Pin(0))
pwm.freq(1000)      # frequência inicial 1 kHz
pwm.duty_u16(32768) # duty cycle inicial (50%)

# === Joystick (BitDogLab) ===
# X no ADC26, Y no ADC27
joy_x = ADC(0)  # GPIO26
joy_y = ADC(1)  # GPIO27

# === Botões (com pull-down) ===
btnA = Pin(5, Pin.IN, Pin.PULL_DOWN)  # Ajuste +
btnB = Pin(6, Pin.IN, Pin.PULL_DOWN)  # Ajuste -

# === Variáveis ===
freq = 1000
duty = 32768   # 50%
step = 1000    # incremento de frequência
fine = 1024    # incremento de duty

while True:
    # --- Leitura Joystick ---
    x_val = joy_x.read_u16()
    y_val = joy_y.read_u16()
    
    # Mapear eixo X (0–65535) para frequência (100 Hz – 10 kHz)
    freq = int(100 + (x_val / 65535) * (10000 - 100))
    pwm.freq(freq)

    # Mapear eixo Y (0–65535) para duty (0–65535)
    duty = int((y_val / 65535) * 65535)
    
    # Ajuste fino pelos botões
    if btnA.value():
        duty = min(65535, duty + fine)
    if btnB.value():
        duty = max(0, duty - fine)
    
    pwm.duty_u16(duty)

    # Debug serial
    print(f"Freq: {freq} Hz | Duty: {int((duty/65535)*100)}%")

    time.sleep(0.05)

