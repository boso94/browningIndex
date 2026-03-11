import json
import numpy as np
from skimage import color

def delta_e_lab(color1_lab, color2_lab):
    return np.linalg.norm(np.array(color1_lab) - np.array(color2_lab))
    
def delta_l_lab(color1_lab, color2_lab):
    return float(color1_lab[0] - color2_lab[0])

def load_reference_color(json_path='colore_riferimento.json'):
    with open(json_path, 'r') as f:
        data = json.load(f)
    return np.array(data['mean_lab'])

def save_csv(data, path):
    import csv
    if not data:
        return
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)