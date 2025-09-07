// Pin assignments
const int redPin = 10;
const int yellowPin = 9;
const int greenPin = 8;

String command = "";

void setup() {
  Serial.begin(9600);

  pinMode(redPin, OUTPUT);
  pinMode(yellowPin, OUTPUT);
  pinMode(greenPin, OUTPUT);

  // All OFF initially
  digitalWrite(redPin, LOW);
  digitalWrite(yellowPin, LOW);
  digitalWrite(greenPin, LOW);

  Serial.println("Traffic Signal Ready");
}

void loop() {
  // Check if data received from Python
  if (Serial.available() > 0) {
    command = Serial.readStringUntil('\n');
    command.trim(); // remove spaces/newlines
    Serial.print("Received: ");
    Serial.println(command);

    if (command == "RED") {
      setSignal(HIGH, LOW, LOW);
    } 
    else if (command == "YELLOW") {
      setSignal(LOW, HIGH, LOW);
    } 
    else if (command == "GREEN") {
      setSignal(LOW, LOW, HIGH);
    } 
    else if (command == "AUTO") {
      runAutoCycle();
    }
  }
}

// Helper function to set LED states
void setSignal(int red, int yellow, int green) {
  digitalWrite(redPin, red);
  digitalWrite(yellowPin, yellow);
  digitalWrite(greenPin, green);
}

// Simple automatic cycle
void runAutoCycle() {
  setSignal(HIGH, LOW, LOW);  // Red
  delay(5000);

  setSignal(LOW, HIGH, LOW);  // Yellow
  delay(2000);

  setSignal(LOW, LOW, HIGH);  // Green
  delay(5000);

  setSignal(LOW, HIGH, LOW);  // Yellow before Red
  delay(2000);

  setSignal(HIGH, LOW, LOW);  // Back to Red
}
