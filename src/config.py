import os

# Window
WINDOW_WIDTH = 1745
WINDOW_HEIGHT = 800
BG_COLOR = "white"

# Scan
FREQ_POINTS = 101
GRBL_BAUDRATE = 115200

# Calibration
FATOR_CORRECAO_PASSO = 2.5

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
