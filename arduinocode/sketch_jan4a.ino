// --- FINAL AI MODEM FIRMWARE (SILENT MODE) ---
const int laserPin = 13;
const int sensorPin = A0;

// YOUR CALIBRATED SETTINGS (From your previous test)
const int THRESHOLD = 630; 
const int BIT_DURATION = 200; 

void setup() {
  Serial.begin(9600);
  pinMode(laserPin, OUTPUT);
  // No Serial.print here! We need silence.
}

void loop() {
  if (Serial.available() > 0) {
    char letter = Serial.read();
    
    // Filter out newlines
    if(letter != 10 && letter != 13) { 
       // Run the Transmit/Receive cycle
       char received = transmitAndReceive(letter);
       
       // Send ONLY the received character back to Python
       Serial.print(received);
    }
  }
}

char transmitAndReceive(char c) {
  byte result = 0;
  
  // 1. START BIT
  analogWrite(laserPin, 30);
  delay(BIT_DURATION); 

  // 2. DATA BITS
  for (int i = 0; i < 8; i++) {
    // Transmit Logic
    int bitToSend = (c >> i) & 1; 
    if (bitToSend == 1) digitalWrite(laserPin, HIGH);
    else                digitalWrite(laserPin, LOW);
    
    // Listen Logic (Middle of pulse)
    delay(BIT_DURATION / 2); 
    int val = analogRead(sensorPin);
    if (val > THRESHOLD) {
       result = result | (1 << i);
    }
    delay(BIT_DURATION / 2); 
  }

  // 3. STOP BIT
  digitalWrite(laserPin, LOW);
  delay(BIT_DURATION * 2);
  
  return (char)result;
}