import serial
import time
import numpy as np
import pandas as pd
import random
import csv
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
import os

COM_PORT = 'COM3'
BAUD_RATE = 9600

MODEL_PATH = os.path.join('..', 'models', 'my_laser_brain.h5')
DATA_PATH = os.path.join('..', 'data', 'laser_dataset.csv')

if not os.path.exists('my_laser_brain.h5'):
    print("Error: my_laser_brain.h5 not found.")
    exit()

print("Loading Neural Network")
model = load_model(MODEL_PATH)

if not os.path.exists(DATA_PATH):
    print(f"Error: {DATA_PATH} not found.")
    exit()
df = pd.read_csv(DATA_PATH)

clean_texts = df['Clean'].astype(str).tolist()
noisy_texts = df['Noisy'].astype(str).tolist()
all_text = "".join(clean_texts) + "".join(noisy_texts)
chars = sorted(list(set(all_text)))

char_to_int = {c: i+1 for i, c in enumerate(chars)}
int_to_char = {i+1: c for i, c in enumerate(chars)}
max_len = 50

def save_new_training_data(clean, noisy):
    with open(DATA_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([clean, noisy])
    print("[Data Saved to Training Set!]")

def simulate_tired_laser(text):
    noisy_text = ""
    x = 100 
    for char in text:
        if char == ' ':
            x = 100
            noisy_text += ' '
            continue
        x -= 10 
        if x > 40:
            noisy_text += char
        else:
            if random.random() > 0.5:
                noisy_text += char
            else:
                ascii_val = ord(char)
                corrupted = chr(ascii_val ^ 1) 
                noisy_text += corrupted
        if x < 0: x = 0
    return noisy_text

def ai_fix_message(noisy_text):
    seq = [char_to_int.get(c, 0) for c in noisy_text]
    padded = pad_sequences([seq], maxlen=max_len, padding='post')
    pred = model.predict(padded, verbose=0)
    out_text = ""
    for i in range(len(noisy_text)):
        idx = np.argmax(pred[0][i])
        if idx > 0: out_text += int_to_char[idx]
    return out_text

try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=3)
    time.sleep(2)
    print("SUCCESS")
except:
    print("Error: Check Arduino connection.")
    exit()

while True:
    try:
        user_input = input("\nType Message: ")
        if user_input.lower() == 'exit': break
        if len(user_input) > 50: user_input = user_input[:50]
        
        print("Transmitting...", end='')
        ser.write(user_input.encode('utf-8'))
        
        raw_recv = ""
        for _ in user_input:
            c = ser.read().decode('utf-8', errors='ignore')
            if c: raw_recv += c
            else: raw_recv += "?"
            print(".", end='', flush=True)
            
        decayed_signal = simulate_tired_laser(raw_recv)
        
        print(f"\n1. Original Sent:    {user_input}")
        print(f"2. Physical Decay:   {decayed_signal}")
        
        fixed_signal = ai_fix_message(decayed_signal)
        
        print(f"3. Reconstruction:      {fixed_signal}")
        
        if fixed_signal == user_input:
            print("STATUS: RECOVERY SUCCESSFUL [✓]")
        else:
            print("STATUS: PARTIAL RECOVERY [!]")

        save_new_training_data(user_input, decayed_signal)

    except KeyboardInterrupt:
        break

ser.close()