import serial
import time
import pandas as pd
import wikipedia
import sys
import random
import os

COM_PORT = 'COM3'
BAUD_RATE = 9600
SAMPLES_NEEDED = 500

SAVE_PATH = os.path.join('..', 'data', 'laser_dataset.csv')

os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)

print("Starting collecting data")
try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=3)
    time.sleep(2)
    print(f"Connected to {COM_PORT}")
except:
    print("Error Check COM port")
    sys.exit()

dataset = []
count = 0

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

print(f"Collecting {SAMPLES_NEEDED} samples")

while count < SAMPLES_NEEDED:
    try:
        page = wikipedia.page(wikipedia.random())
        text = page.content.replace('\n', ' ').replace('=', '')
        sentences = text.split('. ')
        
        for sent in sentences:
            if count >= SAMPLES_NEEDED: break
            if len(sent) < 10 or len(sent) > 50: continue
            
            clean_sent = sent.strip() + "."
            
            ser.write(clean_sent.encode('utf-8'))
            
            real_recv = ""
            for _ in clean_sent:
                c = ser.read().decode('utf-8', errors='ignore')
                if c: real_recv += c
                else: real_recv += "?"
            
            final_noisy = simulate_tired_laser(clean_sent)
            
            dataset.append({'Clean': clean_sent, 'Noisy': final_noisy})
            count += 1
            
            print(f"\n[{count}/{SAMPLES_NEEDED}]")
            print(f"   Original: {clean_sent}")
            print(f"   Decayed:  {final_noisy}")
            
    except Exception:
        continue

df = pd.DataFrame(dataset)
df.to_csv(SAVE_PATH, index=False)
print("\nDONE! Saved 500 samples.")
ser.close()