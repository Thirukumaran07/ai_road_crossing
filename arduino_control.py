import serial
import serial.tools.list_ports
import time

class ArduinoController:
    def __init__(self):
        self.port = None
        self.arduino = None
        self.connect()

    def connect(self):
        ports = serial.tools.list_ports.comports()
        for port in ports:
            if "Arduino" in port.description or "usbmodem" in port.device or "usbserial" in port.device:
                self.port = port.device
                break

        # ✅ If still not found, set manually
        if not self.port:
            # Change this to your port from Arduino IDE → Tools → Port
            self.port = "/dev/cu.usbmodem14101"  

        try:
            self.arduino = serial.Serial(self.port, 9600, timeout=1)
            time.sleep(2)
            print(f"✅ Connected to Arduino on {self.port}")
        except Exception as e:
            print(f"⚠️ Could not connect to Arduino: {e}")
            self.arduino = None

    def send_command(self, cmd):
        if self.arduino:
            self.arduino.write((cmd + "\n").encode())
            # print(f"➡️ Sent: {cmd}")
        else:
            print(f"⚠️ Simulation mode: {cmd}")
