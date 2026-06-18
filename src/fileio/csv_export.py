import os
import csv
from datetime import datetime
from config import DATA_DIR


def save_csv(params, freq_points, suffix, data_rows):
    os.makedirs(DATA_DIR, exist_ok=True)
    current_time = datetime.now().strftime('%d_%m_%Y_%H_%M_%S')
    filename = os.path.join(
        DATA_DIR, f"{params['prefix']}_{current_time}_{suffix}.csv")

    with open(filename, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["!f1", "f2", "freq_points", "x_points", "y_points", "passo"])
        writer.writerow([
            params['f1'], params['f2'], freq_points,
            params['x_points'], params['y_points'], params['passo']])
        writer.writerows(data_rows)

    return filename
