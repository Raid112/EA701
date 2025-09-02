from machine import Pin, PWM, ADC
import time

# === Função para medir frequência e duty ===
def medir_sinal(pin):
    # Espera borda de subida
    while pin.value() == 0:
        pass
    t1 = time.ticks_us()
    while pin.value() == 1:
        pass
    t2 = time.ticks_us()
    while pin.value() == 0:
        pass
    t3 = time.ticks_us()

    # Período total
    periodo = time.ticks_diff(t3, t1)
    alto = time.ticks_diff(t2, t1)
    baixo = time.ticks_diff(t3, t2)

    if periodo == 0:
        return 0, 0
    
    freq = 1_000_000 / periodo
    duty = (alto / periodo) * 100
    return freq, duty

# === PWM na GPIO0 ===
pwm = PWM(Pin(0))
pwm.freq(1000)      # frequência inicial 1 kHz
pwm.duty_u16(32768) # duty cycle inicial (50%)

# === Entrada de medição ===
sig_in = Pin(2, Pin.IN)

# === Joystick (BitDogLab) ===
joy_x = ADC(0)  # GPIO26
joy_y = ADC(1)  # GPIO27

# === Botões ===
btnA = Pin(5, Pin.IN, Pin.PULL_DOWN)  # Ajuste +
btnB = Pin(6, Pin.IN, Pin.PULL_DOWN)  # Ajuste -

# === Variáveis ===
freq = 1000
duty = 32768   # 50%
fine = 1024    # incremento de duty

# === Loop principal ===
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

    # Mede o sinal na GPIO2
    fmed, dmed = medir_sinal(sig_in)

    # Exibe no terminal
    print(f"[SET]  Freq={freq} Hz | Duty={int(duty/655)}%")
    print(f"[READ] Freq={fmed:.0f} Hz | Duty={dmed:.1f}%")
    print("-" * 40)

    time.sleep(0.05)

