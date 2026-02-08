# Smart Laser Transmitter: AI-Enhanced FSO Link

> **A Laser based communication system that uses Deep Learning to perform real-time Forward Error Correction on noisy laser links.**

---

## Project Overview
Free-Space Optical (FSO) communication offers high bandwidth and security but suffers from signal degradation due to atmospheric turbulence. 

This project implements a **Neural Network-based error correction engine** to understand the *context* of the transmitted text and reconstruct corrupted packets, significantly reducing the Bit Error Rate (BER).

### Key Features
* **Hardware-in-the-Loop:** Uses a real 650nm Laser Diode and LDR sensor for physical transmission.
* **Deep Learning:** A custom-trained Bi-LSTM model that repairs text corrupted by noise.
* **Real-Time Simulation:** Includes a physics engine to simulate "tired laser" signal decay and bit-flip errors.
* **Python & Arduino Integration:** Full serial communication pipeline between the neural network and the microcontroller.

---

## Hardware Setup

### Components
* **Microcontroller:** Arduino Uno (or Nano)
* **Transmitter:** 650nm Red Laser Diode (5V)
* **Receiver:** Light Dependent Resistor (LDR) + 10kΩ Resistor
* **Connection:** USB Serial (UART)

### 🔌 Circuit Diagram
*(Connect the components as follows)*

| Component | Arduino Pin | Description |
| :--- | :--- | :--- |
| **Laser Signal** | `Pin 9` (PWM) | Controls laser intensity/pulsing |
| **Laser GND** | `GND` | Common ground |
| **LDR Signal** | `A0` (Analog) | Reads light intensity |
| **LDR Power** | `5V` | Voltage divider source |

![VideoCapture_20260208-104658](https://github.com/user-attachments/assets/a71d24a6-2ee3-4f15-94d7-df1cb29024e5)


---

## Software Architecture

The project is organized into three distinct modules:

### 1. Data Collector (`src/data_collector.py`)
Collects organic training data by beaming random Wikipedia sentences over the laser link. It records both the **Clean Source** and the **Noisy Received** data to create a supervised learning dataset (`data/laser_dataset.csv`).

### 2. The Brain (`src/trainer.py`)
Trains a character-level **Bidirectional LSTM** neural network. 
* **Input:** Corrupted text sequences (from the laser).
* **Output:** Restored, clean text.
* **Loss Function:** Categorical Crossentropy.

### 3. The Demo (`src/demo.py`)
The live demonstration script. It allows the user to type a message, transmits it via laser, simulates channel decay, and uses the trained AI to reconstruct the message in real-time.

---

## Installation

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/Aaditya-2006/Smart-Laser-Transmitter.git](https://github.com/Aaditya-2006/Smart-Laser-Transmitter.git)
    cd Smart-Laser-Transmitter
    ```

2.  **Install Dependencies**
    *(Note: Requires TensorFlow, Pandas, Numpy, PySerial, Wikipedia-API)*

3.  **Flash the Firmware**
    * Open `firmware/laser_transmitter.ino` in the Arduino IDE.
    * Upload it to your Arduino board.

---

## Usage Guide

### Step 1: Data Collection
Run the Data Collector to build your own dataset based on your room's lighting conditions.
```bash
cd src
python 1_harvester.py
```

### Step 2: Training
Train the neural network on the collected data.
```bash
cd src
python 2_train_model.py
```

### Step 3: Demo
Test the system with your own inputs.
```bash
cd src
python 3_demo.py
```
### OR just use the already saved model in models/my_laser_brain.h5 trained on the dataset in data/laser_dataset.csv
