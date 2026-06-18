import serial
import time
from config import GRBL_BAUDRATE

class GRBLController:
    def __init__(self):
        self.serial_connection = None

    def connect(self, port, baudrate=GRBL_BAUDRATE):
        try:
            self.serial_connection = serial.Serial(port, baudrate)
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Error connecting to GRBL: {e}")
            return False

    def close(self):
        if self.serial_connection:
            self.serial_connection.close()
            self.serial_connection = None
            print('Conexão serial com GRBL fechada')

    def status_request(self):
        if not self.serial_connection:
            return "Disconnected", 0, 0
        self.serial_connection.flushInput()
        self.serial_connection.write(str.encode("?\n"))
        grbl_out = str(self.serial_connection.readline())
        tmp = grbl_out.split("|")
        return tmp[0][3:], 0, 0

    def wait_moving(self):
        while True:
            time.sleep(.05)
            status, _, _ = self.status_request()
            if status == "Idle":
                return True

    def send_gcode(self, gcode):
        if self.serial_connection:
            self.serial_connection.write((gcode + '\n').encode('utf-8'))
            self.wait_moving()

    def move_axis(self, axis, direction, distance):
        gcode = f"G21G91{axis}{direction}{distance}F100"
        self.send_gcode(gcode)
        return gcode
