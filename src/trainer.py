import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Embedding, Bidirectional, TimeDistributed, Dropout
from tensorflow.keras.preprocessing.sequence import pad_sequences
import os

DATA_PATH = os.path.join('..', 'data', 'laser_dataset.csv')
MODEL_SAVE_PATH = os.path.join('..', 'models', 'my_laser_brain.h5')

if not os.path.exists(DATA_PATH):
    print("no dataset")
    exit()

df = pd.read_csv(DATA_PATH)

clean_texts = df['Clean'].astype(str).tolist()
noisy_texts = df['Noisy'].astype(str).tolist() 

print(f"Loaded {len(df)} samples.")

all_text = "".join(clean_texts) + "".join(noisy_texts)
chars = sorted(list(set(all_text)))

char_to_int = {c: i+1 for i, c in enumerate(chars)}
int_to_char = {i+1: c for i, c in enumerate(chars)}
vocab_size = len(chars) + 2 
max_len = 50 

def text_to_matrix(text_list):
    matrix = []
    for text in text_list:
        seq = [char_to_int.get(c, 0) for c in text]
        matrix.append(seq)
    return pad_sequences(matrix, maxlen=max_len, padding='post')

X = text_to_matrix(noisy_texts)
y = text_to_matrix(clean_texts)
y_onehot = tf.keras.utils.to_categorical(y, num_classes=vocab_size)

model = Sequential()
model.add(Embedding(input_dim=vocab_size, output_dim=64, input_length=max_len))
model.add(Bidirectional(LSTM(128, return_sequences=True)))
model.add(Dropout(0.2))
model.add(TimeDistributed(Dense(vocab_size, activation='softmax')))

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

print("\nStarting")
model.fit(X, y_onehot, epochs=100, batch_size=16, validation_split=0.1)

os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
model.save(MODEL_SAVE_PATH)
print("\nModel saved as 'my_laser_brain.h5'")