import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np
from config import BG_COLOR


class ScannerUI:
    def __init__(self, root, callbacks, config):
        self.root = root
        self.callbacks = callbacks
        self.bg = BG_COLOR

        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('Horizontal.TScale', background='white', troughcolor='white', troughrelief='groove')
        self.style.configure("TRadiobutton", font='Arial 11', background=self.bg)

    def create_widgets(self):
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_rowconfigure(2, weight=0)
        self.root.grid_rowconfigure(3, weight=0)

        self.root.grid_columnconfigure(0, weight=0, minsize=270)
        self.root.grid_columnconfigure(1, weight=1, minsize=550)
        self.root.grid_columnconfigure(2, weight=0, minsize=500)

        self.top_frame = tk.Frame(self.root, background=self.bg)
        self.top_frame.grid(row=0, column=0, columnspan=3, sticky='ew', padx=10, pady=(5, 0))

        self.left_frame = tk.Frame(self.root, background=self.bg)
        self.left_frame.grid(row=1, column=0, sticky='nsew', padx=(10, 5))

        self.center_frame = tk.Frame(self.root, background=self.bg)
        self.center_frame.grid(row=1, column=1, sticky='nsew', padx=5)
        self.center_frame.grid_rowconfigure(0, weight=1)
        self.center_frame.grid_columnconfigure(0, weight=1)

        self.right_frame = tk.Frame(self.root, background=self.bg)
        self.right_frame.grid(row=1, column=2, sticky='nsew', padx=(5, 10))
        self.right_frame.grid_rowconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        self.config_frame = tk.Frame(self.root, background=self.bg)
        self.config_frame.grid(row=2, column=0, columnspan=3, sticky='ew', padx=10, pady=5)

        self.status_frame = tk.Frame(self.root, background=self.bg)
        self.status_frame.grid(row=3, column=0, columnspan=3, sticky='ew')

        self._build_top()
        self._build_left()
        self._build_center()
        self._build_right()
        self._build_config()

    def _build_top(self):
        self.title_label = ttk.Label(self.top_frame, font=('Arial 26 bold'),
                                     text="NDT Microwave Scanner", background=self.bg)
        self.title_label.pack()
        self.subtitle_label = ttk.Label(self.top_frame, font=('Arial 12 bold'),
                                        text="Desenvolvido no IFBA pelo GPEND e GPSC",
                                        background=self.bg)
        self.subtitle_label.pack()

    def _build_left(self):
        row = 0

        ttk.Label(self.left_frame, font=('Arial 10 bold'),
                  text="Setup da Varredura", background=self.bg).grid(
                      row=row, column=0, columnspan=4, pady=(5, 2), sticky='w')
        row += 1

        sf = tk.Frame(self.left_frame, background=self.bg)
        sf.grid(row=row, column=0, columnspan=4, sticky='ew', pady=2)
        row += 1

        ttk.Label(sf, text="X Points:", background=self.bg).grid(row=0, column=0, sticky='w', padx=(0, 2))
        self.x_points_entry = ttk.Entry(sf, width=5)
        self.x_points_entry.grid(row=0, column=1, sticky='w', padx=(0, 10))
        self.x_points_entry.insert(0, "3")

        ttk.Label(sf, text="Passo (cm):", background=self.bg).grid(row=0, column=2, sticky='w', padx=(0, 2))
        self.passo_entry = ttk.Entry(sf, width=5)
        self.passo_entry.grid(row=0, column=3, sticky='w')
        self.passo_entry.insert(0, "1")

        ttk.Label(sf, text="Y Points:", background=self.bg).grid(row=1, column=0, sticky='w', padx=(0, 2))
        self.y_points_entry = ttk.Entry(sf, width=5)
        self.y_points_entry.grid(row=1, column=1, sticky='w', padx=(0, 10))
        self.y_points_entry.insert(0, "3")

        ttk.Label(sf, text="Fmin (GHz):", background=self.bg).grid(row=1, column=2, sticky='w', padx=(0, 2))
        self.f1_entry = ttk.Entry(sf, width=5)
        self.f1_entry.grid(row=1, column=3, sticky='w')
        self.f1_entry.insert(0, "3")

        ttk.Label(sf, text="Z Points:", background=self.bg).grid(row=2, column=0, sticky='w', padx=(0, 2))
        self.z_points_entry = ttk.Entry(sf, width=5)
        self.z_points_entry.grid(row=2, column=1, sticky='w', padx=(0, 10))
        self.z_points_entry.insert(0, "3")

        ttk.Label(sf, text="Fmax (GHz):", background=self.bg).grid(row=2, column=2, sticky='w', padx=(0, 2))
        self.f2_entry = ttk.Entry(sf, width=5)
        self.f2_entry.grid(row=2, column=3, sticky='w')
        self.f2_entry.insert(0, "4")

        ttk.Separator(self.left_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=4, sticky='ew', pady=5)
        row += 1

        ttk.Label(self.left_frame, font=('Arial 10 bold'),
                  text="Controle de Movimento", background=self.bg).grid(
                      row=row, column=0, columnspan=4, pady=(0, 2), sticky='w')
        row += 1

        bf = tk.Frame(self.left_frame, background=self.bg)
        bf.grid(row=row, column=0, columnspan=4, pady=2)
        row += 1

        ttk.Button(bf, text="+X", width=5,
                   command=lambda: self.callbacks['move']('X', '+', None)).grid(row=0, column=0, padx=1)
        ttk.Button(bf, text="+Y", width=5,
                   command=lambda: self.callbacks['move']('Y', '+', None)).grid(row=0, column=1, padx=1)
        ttk.Button(bf, text="+Z", width=5,
                   command=lambda: self.callbacks['move']('Z', '+', None)).grid(row=0, column=2, padx=1)
        ttk.Button(bf, text="-X", width=5,
                   command=lambda: self.callbacks['move']('X', '-', None)).grid(row=1, column=0, padx=1, pady=1)
        ttk.Button(bf, text="-Y", width=5,
                   command=lambda: self.callbacks['move']('Y', '-', None)).grid(row=1, column=1, padx=1, pady=1)
        ttk.Button(bf, text="-Z", width=5,
                   command=lambda: self.callbacks['move']('Z', '-', None)).grid(row=1, column=2, padx=1, pady=1)

        gf = tk.Frame(self.left_frame, background=self.bg)
        gf.grid(row=row, column=0, columnspan=4, sticky='ew', pady=2)
        row += 1

        ttk.Label(gf, text="G-code:", background=self.bg).grid(row=0, column=0, sticky='w', padx=(0, 2))
        self.gcode_entry = ttk.Entry(gf, width=18)
        self.gcode_entry.grid(row=0, column=1, sticky='ew', padx=(0, 2))
        gf.grid_columnconfigure(1, weight=1)
        ttk.Button(gf, text="Enviar", width=6,
                   command=self.callbacks['send_custom_gcode']).grid(row=0, column=2)

        ttk.Separator(self.left_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=4, sticky='ew', pady=5)
        row += 1

        ttk.Label(self.left_frame, font=('Arial 10 bold'),
                  text="Portas de Comunicação", background=self.bg).grid(
                      row=row, column=0, columnspan=4, pady=(0, 2), sticky='w')
        row += 1

        cf = tk.Frame(self.left_frame, background=self.bg)
        cf.grid(row=row, column=0, columnspan=4, sticky='ew', pady=2)
        row += 1

        ttk.Label(cf, text="VNA COM:", background=self.bg).grid(row=0, column=0, sticky='w', padx=(0, 2))
        self.vna_port_var = tk.StringVar()
        self.vna_port_combobox = ttk.Combobox(cf, textvariable=self.vna_port_var,
                                               state="readonly", width=8)
        self.vna_port_combobox.grid(row=0, column=1, sticky='w', padx=(0, 5))

        ttk.Label(cf, text="GRBL COM:", background=self.bg).grid(row=1, column=0, sticky='w', padx=(0, 2))
        self.grbl_port_var = tk.StringVar()
        self.grbl_port_combobox = ttk.Combobox(cf, textvariable=self.grbl_port_var,
                                                state="readonly", width=8)
        self.grbl_port_combobox.grid(row=1, column=1, sticky='w', padx=(0, 5))

        ttk.Button(cf, text="Connect", width=8,
                   command=self.callbacks['connect_grbl']).grid(row=0, column=2, rowspan=2, sticky='ns', padx=(5, 0))

        ttk.Separator(self.left_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=4, sticky='ew', pady=5)
        row += 1

        ttk.Label(self.left_frame, text="Prefixo do arquivo:", background=self.bg).grid(
            row=row, column=0, columnspan=2, sticky='w')
        self.prefix_entry = ttk.Entry(self.left_frame, width=16)
        self.prefix_entry.grid(row=row, column=2, columnspan=2, sticky='ew', padx=(5, 0))
        self.prefix_entry.insert(0, "nome")

    def _build_center(self):
        tk.Label(self.center_frame, text='C Scan', font='Arial 15 bold',
                 background=self.bg).grid(row=0, column=0, pady=(0, 2))

        self.fig_c, self.ax_c = plt.subplots(figsize=(8, 6))
        self.canvas_c = FigureCanvasTkAgg(self.fig_c, master=self.center_frame)
        self.canvas_c.get_tk_widget().config(borderwidth=0, highlightthickness=0, background=self.bg)
        self.canvas_c.get_tk_widget().grid(row=1, column=0, sticky='nsew')
        self.center_frame.grid_rowconfigure(1, weight=1)

    def _build_right(self):
        bscan_frame = tk.Frame(self.right_frame, background=self.bg)
        bscan_frame.grid(row=0, column=0, sticky='nsew', pady=(0, 4))
        bscan_frame.grid_rowconfigure(1, weight=1)
        bscan_frame.grid_columnconfigure(0, weight=1)

        tk.Label(bscan_frame, text='B Scan', font='Arial 15 bold',
                 background=self.bg).grid(row=0, column=0, pady=(0, 2))

        self.fig_b, self.ax_b = plt.subplots(figsize=(8, 6))
        self.canvas_b = FigureCanvasTkAgg(self.fig_b, master=bscan_frame)
        self.canvas_b.get_tk_widget().config(borderwidth=0, highlightthickness=0, background=self.bg)
        self.canvas_b.get_tk_widget().grid(row=1, column=0, sticky='nsew')

        ascan_frame = tk.Frame(self.right_frame, background=self.bg)
        ascan_frame.grid(row=1, column=0, sticky='nsew', pady=(4, 0))
        ascan_frame.grid_rowconfigure(1, weight=1)
        ascan_frame.grid_columnconfigure(0, weight=1)

        tk.Label(ascan_frame, text='A Scan', font='Arial 15 bold',
                 background=self.bg).grid(row=0, column=0, pady=(0, 2))

        self.fig_a, self.ax_a = plt.subplots(figsize=(8, 6))
        self.canvas_a = FigureCanvasTkAgg(self.fig_a, master=ascan_frame)
        self.canvas_a.get_tk_widget().config(borderwidth=0, highlightthickness=0, background=self.bg)
        self.canvas_a.get_tk_widget().grid(row=1, column=0, sticky='nsew')

    def _build_config(self):
        self.config_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(self.config_frame, font=('Arial 11'),
                  text="Frequência:", background=self.bg).grid(row=0, column=0, sticky='w', padx=(5, 2))
        self.freq_slider = ttk.Scale(master=self.config_frame, from_=0, to=100,
                                     command=self.callbacks['on_freq_change'])
        self.freq_slider.grid(row=0, column=1, sticky='ew', padx=2)
        self.freq_label = ttk.Label(master=self.config_frame, font=('Arial 11'),
                                    text="Frequência = 0.00 GHz", background=self.bg)
        self.freq_label.grid(row=0, column=2, sticky='w', padx=(5, 20))

        ttk.Label(self.config_frame, font=('Arial 11'),
                  text="Vmin:", background=self.bg).grid(row=1, column=0, sticky='w', padx=(5, 2))
        self.vmin_slider = ttk.Scale(master=self.config_frame, from_=0, to=1, value=0,
                                     command=self.callbacks['on_plot_config_change'])
        self.vmin_slider.grid(row=1, column=1, sticky='ew', padx=2)

        ttk.Label(self.config_frame, font=('Arial 11'),
                  text="Vmax:", background=self.bg).grid(row=1, column=2, sticky='w', padx=(5, 2))
        self.vmax_slider = ttk.Scale(master=self.config_frame, from_=0, to=1, value=1,
                                     command=self.callbacks['on_plot_config_change'])
        self.vmax_slider.grid(row=1, column=3, sticky='ew', padx=2)

        ttk.Label(self.config_frame, font=('Arial 11'),
                  text="Dado exibido:", background=self.bg).grid(row=2, column=0, sticky='w', padx=(5, 2))
        self.dado_exibido = tk.StringVar(self.root, "abs(S11)")
        ttk.Radiobutton(self.config_frame, text="abs(S11)", variable=self.dado_exibido,
                        value="abs(S11)", command=self.callbacks['on_plot_config_change']).grid(
                            row=2, column=1, sticky='w', padx=2)
        ttk.Radiobutton(self.config_frame, text="angle(S11)", variable=self.dado_exibido,
                        value="angle(S11)", command=self.callbacks['on_plot_config_change']).grid(
                            row=2, column=2, sticky='w', padx=2)
        ttk.Radiobutton(self.config_frame, text="20*log10(|S11|)", variable=self.dado_exibido,
                        value="20*log10(|S11|)", command=self.callbacks['on_plot_config_change']).grid(
                            row=2, column=3, sticky='w', padx=2)

        self.interpolate_var = tk.BooleanVar()
        self.normalize_var = tk.BooleanVar()
        tk.Checkbutton(self.config_frame, text="Interpolar", font=('Arial 11'),
                       var=self.interpolate_var, background=self.bg,
                       command=self.callbacks['on_plot_config_change']).grid(
                           row=3, column=0, sticky='w', padx=(5, 2))
        tk.Checkbutton(self.config_frame, text="Normalizar", font=('Arial 11'),
                       var=self.normalize_var, background=self.bg,
                       command=self.callbacks['on_plot_config_change']).grid(
                           row=3, column=1, sticky='w', padx=2)

        action_frame = tk.Frame(self.config_frame, background=self.bg)
        action_frame.grid(row=3, column=2, columnspan=2, sticky='e', padx=5)

        ttk.Button(action_frame, text="Escanear", command=self.callbacks['start_scan']).pack(
            side='left', padx=2)
        self.stop_button = ttk.Button(action_frame, text="Parar",
                                      command=self.callbacks['stop_scan'], state=tk.DISABLED)
        self.stop_button.pack(side='left', padx=2)
        ttk.Button(action_frame, text="Realizar A-Scan", command=self.callbacks['plot_a_scan']).pack(
            side='left', padx=2)
        ttk.Button(action_frame, text="Salvar C-Scan", command=self.callbacks['save_c_scan']).pack(
            side='left', padx=2)
        ttk.Button(action_frame, text="Salvar B-Scan", command=self.callbacks['save_b_scan']).pack(
            side='left', padx=2)
        ttk.Button(action_frame, text="Salvar S11 B-Scan", command=self.callbacks['save_s11_b_scan']).pack(
            side='left', padx=2)
        ttk.Button(action_frame, text="Salvar A-Scan", command=self.callbacks['save_a_scan']).pack(
            side='left', padx=2)
        self.close_button = ttk.Button(action_frame, text="Exit", command=self.callbacks['exit'])
        self.close_button.pack(side='left', padx=2)

        self.status_label = tk.Label(self.status_frame, font=('Arial 12'),
                                     text="Portas de comunicação desconectadas",
                                     background=self.bg, bd=1, relief='sunken', anchor='e')
        self.status_label.pack(fill='x')

    def set_status(self, text):
        self.status_label.config(text=text)

    def get_scan_params(self):
        return {
            'x_points': int(self.x_points_entry.get()),
            'y_points': int(self.y_points_entry.get()),
            'z_points': int(self.z_points_entry.get()),
            'f1': float(self.f1_entry.get()),
            'f2': float(self.f2_entry.get()),
            'passo': float(self.passo_entry.get()),
            'prefix': self.prefix_entry.get()
        }

    def update_ports(self, vna_ports, grbl_ports):
        self.vna_port_combobox['values'] = vna_ports
        self.grbl_port_combobox['values'] = grbl_ports
        if grbl_ports:
            self.grbl_port_combobox.set(grbl_ports[0])
