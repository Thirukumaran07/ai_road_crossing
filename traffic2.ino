// Pin assignments for vehicles
const int vehicleRed = 8;
const int vehicleYellow = 9;
const int vehicleGreen = 10;

// Pin assignments for pedestrians
const int peopleRed = 11;
const int peopleGreen = 12;

String command = "";

void setup() {
  Serial.begin(9600);

  // Vehicle pins
  pinMode(vehicleRed, OUTPUT);
  pinMode(vehicleYellow, OUTPUT);
  pinMode(vehicleGreen, OUTPUT);

  // Pedestrian pins
  pinMode(peopleRed, OUTPUT);
  pinMode(peopleGreen, OUTPUT);

  // All OFF initially
  allOff();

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
      // People cross (walk), Vehicles stop
      digitalWrite(vehicleRed, HIGH);
      digitalWrite(vehicleYellow, LOW);
      digitalWrite(vehicleGreen, LOW);
      digitalWrite(peopleGreen, HIGH);
      digitalWrite(peopleRed, LOW);
    } 
    else if (command == "YELLOW") {
      // Transition state
      digitalWrite(vehicleRed, LOW);
      digitalWrite(vehicleYellow, HIGH);
      digitalWrite(vehicleGreen, LOW);
      digitalWrite(peopleRed, HIGH);
      digitalWrite(peopleGreen, LOW);
    } 
    else if (command == "GREEN") {
      // Vehicles go, People stop
      digitalWrite(vehicleRed, LOW);
      digitalWrite(vehicleYellow, LOW);
      digitalWrite(vehicleGreen, HIGH);
      digitalWrite(peopleRed, HIGH);
      digitalWrite(peopleGreen, LOW);
    } 
    else if (command == "AUTO") {
      runAutoCycle();
    }
    else if (command == "WALK") {
      // 🚶 Pedestrians Green, 🚗 Vehicles Red
      digitalWrite(vehicleGreen, LOW);
      digitalWrite(vehicleRed, HIGH);
      digitalWrite(vehicleYellow, LOW);
      digitalWrite(peopleGreen, HIGH);
      digitalWrite(peopleRed, LOW);
    }
    else if (command == "WAIT") {
      // 🚗 Vehicles Green, 🚶 Pedestrians Red
      digitalWrite(vehicleGreen, HIGH);
      digitalWrite(vehicleRed, LOW);
      digitalWrite(vehicleYellow, LOW);
      digitalWrite(peopleGreen, LOW);
      digitalWrite(peopleRed, HIGH);
    }
  }
}

// Helper function to turn everything OFF
void allOff() {
  digitalWrite(vehicleRed, LOW);
  digitalWrite(vehicleYellow, LOW);
  digitalWrite(vehicleGreen, LOW);
  digitalWrite(peopleRed, LOW);
  digitalWrite(peopleGreen, LOW);
}

// Simple automatic cycle
void runAutoCycle() {
  // Step 1: People cross
  digitalWrite(vehicleRed, HIGH);
  digitalWrite(vehicleGreen, LOW);
  digitalWrite(vehicleYellow, LOW);
  digitalWrite(peopleGreen, HIGH);
  digitalWrite(peopleRed, LOW);
  delay(5000);

  // Step 2: Transition Yellow
  digitalWrite(vehicleYellow, HIGH);
  digitalWrite(vehicleRed, LOW);
  digitalWrite(vehicleGreen, LOW);
  digitalWrite(peopleGreen, LOW);
  digitalWrite(peopleRed, HIGH);
  delay(2000);

  // Step 3: Vehicles go
  digitalWrite(vehicleGreen, HIGH);
  digitalWrite(vehicleYellow, LOW);
  digitalWrite(vehicleRed, LOW);
  digitalWrite(peopleRed, HIGH);
  digitalWrite(peopleGreen, LOW);
  delay(5000);

  // Step 4: Transition Yellow again
  digitalWrite(vehicleYellow, HIGH);
  digitalWrite(vehicleGreen, LOW);
  digitalWrite(vehicleRed, LOW);
  delay(2000);

  // Repeat
}
