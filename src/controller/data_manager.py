import numpy as np
import cmath
from config import FREQ_POINTS


class DataManager:
    def __init__(self):
        self.freq_points = FREQ_POINTS
        self.f1 = 0.0
        self.f2 = 0.0
        self.freq = np.linspace(0, 0, self.freq_points)
        self.ref = None
        self.s11 = None

        self.phase_S11 = np.array([])
        self.abs_S11 = np.array([])
        self.abs_S11_norm = np.array([])
        self.S11_matrix = np.array([])
        self.plot_data = np.array([])

    def init_matrices(self, x_points, y_points):
        size = x_points * y_points
        self.phase_S11 = np.zeros((size, self.freq_points))
        self.abs_S11 = np.zeros((size, self.freq_points))
        self.abs_S11_norm = np.zeros((size, self.freq_points))
        self.S11_matrix = np.zeros((size, self.freq_points), dtype=complex)
        self.plot_data = self.abs_S11

    def set_frequencies(self, f1_ghz, f2_ghz):
        self.f1 = f1_ghz * 1e9
        self.f2 = f2_ghz * 1e9
        self.freq = np.linspace(self.f1, self.f2, self.freq_points)

    def set_ref(self, ref_data):
        self.ref = abs(ref_data)

    def add_scan_point(self, idx, s11_data):
        self.s11 = s11_data
        phases = [cmath.phase(c) for c in s11_data]
        self.phase_S11[idx, :] = phases
        self.abs_S11[idx, :] = abs(s11_data)
        if self.ref is not None:
            self.abs_S11_norm[idx, :] = abs(s11_data) / self.ref
        self.S11_matrix[idx, :] = s11_data

    def get_plot_data(self, mode, normalize=False):
        if mode == "abs(S11)":
            data = self.abs_S11
        elif mode == "angle(S11)":
            data = self.phase_S11
        else:
            data = self.abs_S11_norm

        if normalize and mode != "angle(S11)":
            mx = np.max(data)
            if mx > 0:
                data = data / mx
        return data

    def get_a_scan_data(self, mode, s11):
        if mode == "abs(S11)":
            return abs(s11)
        elif mode == "angle(S11)":
            return [cmath.phase(c) for c in s11]
        else:
            return 20 * np.log10(abs(s11))
