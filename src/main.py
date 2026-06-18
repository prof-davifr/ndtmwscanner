import tkinter as tk
import numpy as np
import screeninfo
import os

from config import WINDOW_WIDTH, WINDOW_HEIGHT, BG_COLOR, FREQ_POINTS, DATA_DIR
from hardware.controller import HardwareController
from gui import ScannerUI
from controller.data_manager import DataManager
from controller.scan_engine import ScanEngine
from fileio.csv_export import save_csv


class MicrowaveScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title('NDT Microwave Scanner')
        self.root.configure(background=BG_COLOR)

        self.hw = HardwareController()
        self.data = DataManager()

        self.setup_geometry()

        self.x_relativo = 0.0
        self.y_relativo = 0.0
        self.z_relativo = 0.0

        callbacks = {
            'exit': self.close_window,
            'move': self.move_axis,
            'send_custom_gcode': self.send_custom_gcode,
            'connect_grbl': self.connect_to_grbl,
            'start_scan': self.scan_and_plot_XY,
            'stop_scan': self.stop_scan,
            'save_c_scan': self.salvar_c_scan,
            'save_b_scan': self.salvar_b_scan,
            'save_s11_b_scan': self.salvar_S11_scan,
            'save_a_scan': self.salvar_a_scan_ref,
            'plot_a_scan': self.plot_a_scan,
            'on_freq_change': lambda x: self.atualizar_label_frequencia(),
            'on_plot_config_change': lambda x=None: self.redesenhar_plots()
        }

        self.ui = ScannerUI(root, callbacks, {'xx': WINDOW_WIDTH, 'yy': WINDOW_HEIGHT})

        self.scan_engine = ScanEngine(self.hw, self.data, {
            'on_status': self.ui.set_status,
            'on_stop_state': lambda enabled: self.ui.stop_button.config(
                state=tk.NORMAL if enabled else tk.DISABLED),
            'on_redraw': self.redesenhar_plots,
            'on_schedule': lambda delay, fn, *args: self.root.after(delay, fn, *args),
            'on_update': self.root.update_idletasks,
        })

        os.makedirs(DATA_DIR, exist_ok=True)

        self.update_all_ports()
        self.exibir_posicao_relativa()
        self.atualizar_frequencias()

    def setup_geometry(self):
        monitors = screeninfo.get_monitors()
        if len(monitors) > 1:
            second_monitor = monitors[1]
            self.root.geometry(f'{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{second_monitor.x+10}+{second_monitor.y+10}')
        else:
            self.root.geometry(f'{WINDOW_WIDTH}x{WINDOW_HEIGHT}+10+10')

    def update_all_ports(self):
        ports = self.hw.list_ports()
        vna_port = ""
        for p in ports:
            nv = self.hw.initialize_nv(p)
            if nv:
                nv.close()
                vna_port = p
                break
        self.ui.update_ports(ports, ports)
        if vna_port:
            self.ui.vna_port_combobox.set(vna_port)

    def close_window(self):
        self.hw.close_vna()
        self.hw.close_grbl()
        print('O aplicativo foi encerrado')
        self.root.destroy()

    def connect_to_grbl(self):
        port = self.ui.grbl_port_var.get()
        if self.hw.connect_to_grbl(port):
            self.ui.set_status(f"Conectado ao GRBL na porta {port}")
        else:
            self.ui.set_status("Falha ao conectar ao GRBL")

    def move_axis(self, axis, direction, distance=None):
        if distance is None:
            params = self.ui.get_scan_params()
            distance = params['passo'] / self.hw.fator_de_correcao_passo

        self.hw.move_axis(axis, direction, distance)
        val = float(str(direction) + str(distance))
        if axis == 'X':
            self.x_relativo += val
        elif axis == 'Y':
            self.y_relativo += val
        elif axis == 'Z':
            self.z_relativo += val
        self.exibir_posicao_relativa()
        self.plot_a_scan()

    def exibir_posicao_relativa(self):
        text = f"X: {self.x_relativo:2.1f} | Y: {self.y_relativo:2.1f} | Z: {self.z_relativo:2.1f}"
        self.ui.set_status(f"Scanner Pronto | {text}")

    def send_custom_gcode(self):
        gcode = self.ui.gcode_entry.get()
        self.hw.send_gcode(gcode)

    def atualizar_frequencias(self):
        params = self.ui.get_scan_params()
        self.data.set_frequencies(params['f1'], params['f2'])

    def scan_and_plot_XY(self):
        if self.scan_engine.is_scanning:
            return

        port = self.ui.vna_port_var.get()
        if not self.hw.initialize_nv(port):
            self.ui.set_status("VNA desconectado!")
            return

        params = self.ui.get_scan_params()
        self.x_points = params['x_points']
        self.y_points = params['y_points']

        self.scan_engine.start_scan(
            x_points=params['x_points'],
            y_points=params['y_points'],
            passo=params['passo'],
            f1=params['f1'],
            f2=params['f2'],
        )

    def stop_scan(self):
        self.scan_engine.stop()

    def redesenhar_plots(self):
        mode = self.ui.dado_exibido.get()
        normalize = self.ui.normalize_var.get()
        data = self.data.get_plot_data(mode, normalize)
        self.plot_hyperXY(data)
        self.plot_hyperY(data)

    def plot_hyperY(self, data):
        self.ui.ax_b.clear()
        self.ui.ax_b.imshow(data, cmap='jet', aspect='auto',
                            extent=[self.data.f1/1e9, self.data.f2/1e9, len(data), 0])
        self.ui.ax_b.set_xlabel('Frequencia (GHz)')
        self.ui.canvas_b.draw()

    def plot_hyperXY(self, data):
        self.ui.ax_c.clear()
        freq_idx = int(self.ui.freq_slider.get())

        try:
            flipped = np.flip(data, axis=0)
            reshaped = np.reshape(
                flipped[:, freq_idx:freq_idx+1],
                (self.y_points, self.x_points), order='F')
            reshaped = np.flip(reshaped, axis=1)

            interp = 'bicubic' if self.ui.interpolate_var.get() else 'none'
            vmin = self.ui.vmin_slider.get()
            vmax = self.ui.vmax_slider.get()

            im = self.ui.ax_c.imshow(reshaped, cmap='jet', aspect='auto',
                                     extent=[0, self.x_points, 0, self.y_points],
                                     interpolation=interp, vmin=vmin, vmax=vmax)
            self.ui.canvas_c.draw()

            if not hasattr(self.ui, 'cbar'):
                self.ui.cbar = self.ui.fig_c.colorbar(im, ax=self.ui.ax_c, label='R')
            else:
                self.ui.cbar.update_normal(im)
        except Exception as e:
            print(f"Erro no plot XY: {e}")

    def plot_a_scan(self):
        port = self.ui.vna_port_var.get()
        if not self.hw.initialize_nv(port):
            return

        s11 = self.hw.take_a_scan(self.data.f1, self.data.f2, self.data.freq_points)
        self.ui.ax_a.clear()
        x = self.data.freq / 1e9

        mode = self.ui.dado_exibido.get()
        y = self.data.get_a_scan_data(mode, s11)

        self.ui.ax_a.plot(x, y)
        self.ui.ax_a.set_xlabel('Frequência (GHz)')
        self.ui.ax_a.set_ylabel(mode)
        self.ui.ax_a.grid(True)
        self.ui.canvas_a.draw()

    def atualizar_label_frequencia(self):
        idx = int(self.ui.freq_slider.get())
        if self.data.freq is not None and len(self.data.freq) > idx:
            self.ui.freq_label.config(
                text=f"Frequência = {self.data.freq[idx]/1e9:2.2f} GHz")
        self.redesenhar_plots()

    def _save_csv(self, suffix, data_rows):
        params = self.ui.get_scan_params()
        filename = save_csv(params, self.data.freq_points, suffix, data_rows)
        self.ui.set_status(f"Arquivo '{filename}' salvo com sucesso!")

    def salvar_c_scan(self):
        data = abs(self.data.s11).tolist() if self.data.s11 is not None else []
        self._save_csv("C_SCAN", data)

    def salvar_b_scan(self):
        self._save_csv("B_SCAN", [])

    def salvar_S11_scan(self):
        self._save_csv("S11_B_SCAN", self.data.S11_matrix.tolist())

    def salvar_a_scan_ref(self):
        data = [abs(self.data.s11).tolist()] if self.data.s11 is not None else []
        self._save_csv("A_SCAN", data)


if __name__ == "__main__":
    root = tk.Tk()
    app = MicrowaveScannerApp(root)
    root.mainloop()
