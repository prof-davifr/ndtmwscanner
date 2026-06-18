import serial
import numpy as np


VIDPIDS = set([(0x0483, 0x5740), (0x04b4, 0x0008)])


def _unpackSigned32(b):
    return int.from_bytes(b[0:4], 'little', signed=True)


def _unpackUnsigned16(b):
    return int.from_bytes(b[0:2], 'little', signed=False)


class NanoVNAV2:
    def __init__(self, dev=None):
        self.dev = dev
        self.serial = None
        self._frequencies = None
        self.points = 101
        self.sweepStartHz = 200e6
        self.sweepStopHz = 1e6
        self.sweepData = [[0., 0.]] * self.points

    def open(self):
        if self.serial is None:
            self.serial = serial.Serial(self.dev)
        self.serial.timeout = 3

    def close(self):
        if self.serial:
            self.serial.close()
        self.serial = None

    def _updateSweep(self):
        self.open()
        sweepStepHz = 0.
        if self.points > 1:
            sweepStepHz = (self.sweepStopHz - self.sweepStartHz) / (self.points - 1)

        cmd = b"\x23\x00" + int.to_bytes(int(self.sweepStartHz), 8, 'little')
        cmd += b"\x23\x10" + int.to_bytes(int(sweepStepHz), 8, 'little')
        cmd += b"\x21\x20" + int.to_bytes(int(self.points), 2, 'little')
        self.serial.write(cmd)

    def set_sweep(self, start, stop, points=101):
        if start is not None:
            self.sweepStartHz = start
        if stop is not None:
            self.sweepStopHz = stop
        if points is not None:
            self.points = points
        self._updateSweep()

    def fetch_frequencies(self):
        self._frequencies = np.linspace(self.sweepStartHz, self.sweepStopHz, self.points)

    def data(self, array=0):
        return self.fetch_array(array)

    def fetch_array(self, sel):
        if sel == 0:
            self._scan()
        x = [item[sel] for item in self.sweepData]
        return np.array(x)

    def _scan(self):
        self.open()

        self.serial.write([0, 0, 0, 0, 0, 0, 0, 0])

        self.serial.write([0x20, 0x30, 0x00])

        self.serial.write([0x18, 0x30, self.points])

        nBytes = self.points * 32
        arr = self.serial.read(nBytes)
        if nBytes != len(arr):
            print(f"expected {nBytes} bytes, got {len(arr)}")
            return []

        for i in range(self.points):
            b = arr[i*32:]
            fwd = complex(_unpackSigned32(b[0:]), _unpackSigned32(b[4:]))
            refl = complex(_unpackSigned32(b[8:]), _unpackSigned32(b[12:]))
            thru = complex(_unpackSigned32(b[16:]), _unpackSigned32(b[20:]))
            freqIndex = _unpackUnsigned16(b[24:])
            self.sweepData[freqIndex] = (refl / fwd, thru / fwd)
