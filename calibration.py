import cv2
import numpy as np
import json
from skimage import color

def calibra_colore_da_file(image_path, output_path='colore_riferimento.json'):
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Errore nel caricamento dell'immagine.")

    roi = cv2.selectROI("Seleziona la ROI di calibrazione", image, showCrosshair=True, fromCenter=False)
    cv2.destroyAllWindows()

    x, y, w, h = roi
    roi_image = image[y:y+h, x:x+w]

    mean_color_bgr = cv2.mean(roi_image)[:3]
    mean_color_lab = color.rgb2lab(np.uint8([[mean_color_bgr[::-1]]]) / 255.0)[0][0]

    calibrazione = {
        'mean_bgr': [float(c) for c in mean_color_bgr],
        'mean_lab': [float(c) for c in mean_color_lab]
    }

    with open(output_path, 'w') as f:
        json.dump(calibrazione, f, indent=4)

    return calibrazione