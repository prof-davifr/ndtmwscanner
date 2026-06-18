class ScanEngine:
    def __init__(self, hw, data_mgr, callbacks):
        self.hw = hw
        self.data = data_mgr
        self.on_status = callbacks.get('on_status', lambda msg: None)
        self.on_stop_state = callbacks.get('on_stop_state', lambda enabled: None)
        self.on_redraw = callbacks.get('on_redraw', lambda: None)
        self.on_schedule = callbacks.get('on_schedule', lambda delay, fn, *args: None)
        self.on_update = callbacks.get('on_update', lambda: None)

        self.is_scanning = False
        self.current_iteration = 0
        self.iteration_x = 0
        self.iteration_y = 0
        self.x_points = 0
        self.y_points = 0
        self.passo = 0.0

    def start_scan(self, x_points, y_points, passo, f1, f2):
        if self.is_scanning:
            return

        self.data.set_frequencies(f1, f2)
        self.x_points = x_points
        self.y_points = y_points
        self.passo = passo / self.hw.fator_de_correcao_passo

        self.on_status("Obtendo referência...")
        ref_data = self.hw.take_a_scan(self.data.f1, self.data.f2, self.data.freq_points)
        if ref_data is not None:
            self.data.set_ref(ref_data)

        self.data.init_matrices(x_points, y_points)
        self.is_scanning = True
        self.on_stop_state(True)

        self.iteration_x = 0
        self.iteration_y = 0
        self.current_iteration = 0

        self.on_status("Escaneando...")
        self._scan_next(0)

    def _scan_next(self, iteration):
        if not self.is_scanning:
            self.on_status("Varredura interrompida!")
            self._finalize()
            return

        if self.iteration_y == self.y_points:
            self.hw.move_axis('Y', '+', self.passo * self.y_points)
            if self.is_scanning and iteration < (self.x_points * self.y_points - 1):
                self.hw.move_axis('X', '+', self.passo)
                self.iteration_x += 1
                self.iteration_y = 0

        total = self.x_points * self.y_points
        if iteration == total:
            self.on_status("Varredura concluída!")
            self._finalize()
            return

        s11 = self.hw.take_a_scan(self.data.f1, self.data.f2, self.data.freq_points)
        self.hw.move_axis('Y', '-', self.passo)
        self.iteration_y += 1

        self.data.add_scan_point(iteration, s11)
        self.on_redraw()
        self.on_update()

        self.current_iteration = iteration + 1
        self.on_status(f"Escaneando... Iteração {self.current_iteration}/{total}")
        self.on_schedule(10, self._scan_next, self.current_iteration)

    def stop(self):
        self.is_scanning = False

    def _finalize(self):
        self.is_scanning = False
        self.on_stop_state(False)
        self.hw.close_vna()
