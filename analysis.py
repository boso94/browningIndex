import cv2
import numpy as np
import os
from scipy.stats import entropy
import pandas as pd
from skimage import color
import matplotlib.pyplot as plt
from utils import delta_e_lab, delta_l_lab, load_reference_color, save_csv

BLOCK_SIZE = 1

def computeBI(lab):
    if (lab[0] != 0 and lab[1] != 0 and lab[2] != 0):
        x = (lab[1] + 1.75*lab[0]) / (5.645*lab[0] + lab[1] - 3.01*lab[2])
        BI = (100 * (x - 0.31)) / 0.17
    else:
        BI = 0
    return BI

def detect_pizza_circle(image_gray):
    circles = cv2.HoughCircles(
        image_gray,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=100,
        param1=100,
        param2=30,
        minRadius=100,
        maxRadius=500
    )
    if circles is not None:
        circles = np.uint16(np.around(circles))
        return circles[0][0]  # x, y, r
    else:
        raise ValueError("Nessuna circonferenza rilevata.")

# def analizza_immagine(image_path, reference_lab, output_dir='dati_output'):
    # os.makedirs(output_dir, exist_ok=True)
    # image = cv2.imread(image_path)
    # if image is None:
        # raise ValueError(f"Errore nel caricamento dell'immagine: {image_path}")

    # image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    # image_lab = color.rgb2lab(image_rgb / 255.0)
    # gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # x, y, r = detect_pizza_circle(gray)
    # return analizza_immagine_con_roi(image_path, reference_lab, (x, y, r), output_dir)

def analizza_immagine_con_roi(image_path, reference_lab, circle, output_dir='dati_output'):
    os.makedirs(output_dir, exist_ok=True)

    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Errore nel caricamento dell'immagine: {image_path}")

    x, y, r = circle
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image_lab = color.rgb2lab(image_rgb / 255.0)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Prova immagine
    # lab_rgb = np.zeros(image_lab.shape)
    # for i in range(image_lab.shape[0]):
        # lab_rgb[i] = color.lab2rgb(image_lab[i])
    # imgplot = plt.imshow(lab_rgb)
    # plt.show()
    # Fine prova immagine

    mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.circle(mask, (x, y), r, 255, -1)

    h, w = gray.shape
    distances = []
    BIs = []
    labs_L = []
    labs_a = []
    labs_b = []
    heatmap = np.full((h, w), np.nan)
    lightmap = np.full((h, w), np.nan)

    for j in range(0, h - BLOCK_SIZE, BLOCK_SIZE):
        for i in range(0, w - BLOCK_SIZE, BLOCK_SIZE):
            block_mask = mask[j:j+BLOCK_SIZE, i:i+BLOCK_SIZE]
            if np.count_nonzero(block_mask) == BLOCK_SIZE * BLOCK_SIZE:
                block_lab = image_lab[j:j+BLOCK_SIZE, i:i+BLOCK_SIZE]
                mean_lab = block_lab.mean(axis=(0, 1))
                labs_L.append(float(mean_lab[0]))
                labs_a.append(float(mean_lab[1]))
                labs_b.append(float(mean_lab[2]))
                BI = computeBI(mean_lab)
                BIs.append(float(BI))
                deltaE = delta_e_lab(mean_lab, reference_lab)
                deltaL = delta_l_lab(mean_lab, reference_lab)
                x_center = i + BLOCK_SIZE // 2
                y_center = j + BLOCK_SIZE // 2
                x_rel = x_center - x
                y_rel = -(y_center - y)
                distances.append({'x': x_rel, 'y': y_rel, 'deltaE': float(deltaE), 'deltaL': float(deltaL)})
                heatmap[j:j+BLOCK_SIZE, i:i+BLOCK_SIZE] = deltaE
                lightmap[j:j+BLOCK_SIZE, i:i+BLOCK_SIZE] = deltaL
                
    # Stampo lab medio
    l = np.mean(labs_L)
    a = np.mean(labs_a)
    b = np.mean(labs_b)
    print(f'Valori medi L: {l}, a: {a}, b: {b}')
                
    # --- Calcolo statistico su ΔL ---
    deltaL_vals = np.array([d['deltaL'] for d in distances])
    media_dl = np.mean(deltaL_vals)
    std_dl = np.std(deltaL_vals)
    
    # --- Calcolo statistico su ΔE ---
    deltaE_vals = np.array([d['deltaE'] for d in distances])
    media_de = np.mean(deltaE_vals)
    std_dE = np.std(deltaE_vals)
    print(f'Valore deltaE: {media_de}')

    # Calcolo entropia ΔL
    hist, _ = np.histogram(deltaL_vals, bins=20, density=True)
    entropia_dl = entropy(hist + 1e-10)  # evitiamo log(0) con +ε
    
    # Calcolo entropia ΔE
    histE, _ = np.histogram(deltaE_vals, bins=20, density=True)
    entropia_dE = entropy(histE + 1e-10)  # evitiamo log(0) con +ε
    print(f'Valore entropia deltaE: {entropia_dE}')
    
    # Calcolo BI medio
    mean_BI = np.mean(BIs)

    basename = os.path.splitext(os.path.basename(image_path))[0]
    csv_path = os.path.join(output_dir, f'{basename}_analisi.csv')
    heatmap_path = os.path.join(output_dir, f'{basename}_heatmap_composite.png')

    #save_csv(distances, csv_path)
    
    # --- Salvataggio CSV statistico ---
    stats_path = os.path.join(output_dir, f"{basename}_stats.csv")
    stats_df = pd.DataFrame({
        'metrica': ['media_L', 'media_a', 'media_b', 'media_ΔL', 'std_ΔL', 'entropia_ΔL', 'media_ΔE', 'entropia_ΔE', 'BI_medio'],
        'valore': [l, a, b, media_dl, std_dl, entropia_dl, media_de, entropia_dE, mean_BI]
    })
    stats_df.to_csv(stats_path, index=False)
    
    '''
    # Salvataggio CSV BI
    labs_L = np.array(labs_L)
    labs_a = np.array(labs_a)
    labs_b = np.array(labs_b)
    BIs = np.array(BIs)
    data = np.stack([labs_L, labs_a, labs_b, BIs], axis=1)
    labs_df = pd.DataFrame(data, columns=['L', 'a', 'b', 'BI'])
    bi_path = os.path.join(output_dir, f'{basename}_BI.csv')
    labs_df.to_csv(bi_path, index=False)
    '''

    # Visualizzazione affiancata delle heatmap
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))

    im1 = axes[0].imshow(heatmap, cmap='hot')
    axes[0].set_title('ΔE (distanza totale)')
    axes[0].axis('off')
    fig.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04)

    im2 = axes[1].imshow(lightmap, cmap='coolwarm')
    axes[1].set_title('ΔL (più chiaro ↔ più scuro)')
    axes[1].axis('off')
    fig.colorbar(im2, ax=axes[1], fraction=0.046, pad=0.04)

    plt.tight_layout()
    plt.savefig(heatmap_path, dpi=300)
    plt.close()

    return csv_path, heatmap_path

def analizza_batch(folder_path, reference_lab, output_dir='dati_output'):
    from glob import glob
    image_paths = glob(os.path.join(folder_path, '*.jpg')) + glob(os.path.join(folder_path, '*.png'))
    results = []

    for image_path in image_paths:
        try:
            csv_path, heatmap_path = analizza_immagine(image_path, reference_lab, output_dir)
            results.append((image_path, csv_path, heatmap_path))
        except Exception as e:
            print(f"Errore con {image_path}: {e}")
    return results
