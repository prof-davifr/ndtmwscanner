import serial
import serial.tools.list_ports
from hardware.nanovna_driver import NanoVNAV2
from config import FATOR_CORRECAO_PASSO
from hardware.grbl import GRBLController

class HardwareController:
    def __init__(self):
        self.grbl = GRBLController()
        self.nv = None
        self.connected_port = None
        self.fator_de_correcao_passo = FATOR_CORRECAO_PASSO

    def connect_to_grbl(self, port, baudrate=None):
        return self.grbl.connect(port, baudrate) if baudrate else self.grbl.connect(port)

    def close_grbl(self):
        self.grbl.close()

    def StatusRequest(self):
        return self.grbl.status_request()

    def WaitMoving(self):
        return self.grbl.wait_moving()

    def send_gcode(self, gcode):
        self.grbl.send_gcode(gcode)

    def move_axis(self, axis, direction, distance):
        gcode = f"G21G91{axis}{direction}{distance}F100"
        self.grbl.send_gcode(gcode)
        return gcode

    def initialize_nv(self, port):
        if not port:
            return None
        try:
            self.nv = NanoVNAV2(port)
            return self.nv
        except Exception as e:
            print(f"Error initializing NanoVNA on port {port}: {e}")
            return None

    def close_vna(self):
        if self.nv:
            self.nv.close()
            self.nv = None
            print('A conexão serial com o nanovna foi fechada')

    def take_a_scan(self, f1, f2, points):
        if not self.nv:
            return None
        self.nv.set_sweep(f1, f2, points)
        self.nv.fetch_frequencies()
        s11 = self.nv.data(0)
        return s11

    def list_ports(self):
        return [port.device for port in serial.tools.list_ports.comports()]
