import tkinter as tk
from tkinter import filedialog, messagebox
import os
import cv2
import numpy as np
from PIL import Image, ImageTk
from calibration import calibra_colore_da_file
#from analysis import analizza_immagine, analizza_immagine_con_roi, analizza_batch
from analysis import analizza_immagine_con_roi, analizza_batch
from utils import load_reference_color

class RoiAdjustmentWindow(tk.Toplevel):
    def __init__(self, master, image_path, image_rgb, default_circle, confirm_callback):
        super().__init__(master)
        self.title("Regola ROI")
        self.confirm_callback = confirm_callback
        self.image_path = image_path
        self.image_rgb = image_rgb
        self.original = image_rgb.copy()

        self.x, self.y, self.r = default_circle
        
        scroll_frame = tk.Frame(self)
        scroll_frame.pack(fill='both', expand=True)
        
        self.canvas = tk.Canvas(scroll_frame, 
                                width=min(800, image_rgb.shape[1]),
                                height=min(600, image_rgb.shape[0]),
                                scrollregion=(0, 0, image_rgb.shape[1], image_rgb.shape[0]))
        self.canvas.grid(row=0, column=0, sticky='nsew')
        
        # Scrollbars
        x_scroll = tk.Scrollbar(scroll_frame, orient='horizontal', command=self.canvas.xview)
        x_scroll.grid(row=1, column=0, sticky='ew')
        y_scroll = tk.Scrollbar(scroll_frame, orient='vertical', command=self.canvas.yview)
        y_scroll.grid(row=0, column=1, sticky='ns')
        
        self.canvas.configure(xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
        
        scroll_frame.grid_rowconfigure(0, weight=1)
        scroll_frame.grid_columnconfigure(0, weight=1)

        self.imgtk = None
        self.display_image()

        self.slider_x = tk.Scale(self, from_=0, to=image_rgb.shape[1], orient='horizontal',
                                 label='X', command=self.update_from_slider)
        self.slider_x.set(self.x)
        self.slider_x.pack(fill='x')

        self.slider_y = tk.Scale(self, from_=0, to=image_rgb.shape[0], orient='horizontal',
                                 label='Y', command=self.update_from_slider)
        self.slider_y.set(self.y)
        self.slider_y.pack(fill='x')

        self.slider_r = tk.Scale(self, from_=10, to=min(image_rgb.shape[:2]) // 2, orient='horizontal',
                                 label='Raggio', command=self.update_from_slider)
        self.slider_r.set(self.r)
        self.slider_r.pack(fill='x')

        tk.Button(self, text="Conferma ROI", command=self.confirm).pack(pady=10)

    def update_from_slider(self, val):
        self.x = self.slider_x.get()
        self.y = self.slider_y.get()
        self.r = self.slider_r.get()
        self.display_image()

    def display_image(self):
        overlay = self.original.copy()
        mask = np.zeros_like(overlay)
        cv2.circle(mask, (self.x, self.y), self.r, (255, 0, 0), -1)
        alpha = 0.3
        blended = cv2.addWeighted(mask, alpha, overlay, 1 - alpha, 0)
        img_pil = Image.fromarray(blended)
        self.imgtk = ImageTk.PhotoImage(image=img_pil)
        self.canvas.create_image(0, 0, anchor='nw', image=self.imgtk)

    def confirm(self):
        self.confirm_callback(self.image_path, (self.x, self.y, self.r))
        self.destroy()

class PizzaColorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analisi del Colore - Pizza")
        self.init_gui()

    def init_gui(self):
        tk.Label(self.root, text="Seleziona un'azione:", font=('Helvetica', 14)).pack(pady=10)
        tk.Button(self.root, text="1. Calibrazione (ROI su immagine)", width=40, command=self.calibrazione).pack(pady=5)
        tk.Button(self.root, text="2. Analisi singola immagine", width=40, command=self.analisi_singola).pack(pady=5)
        tk.Button(self.root, text="3. Analisi batch (cartella)", width=40, command=self.analisi_batch).pack(pady=5)
        tk.Button(self.root, text="Esci", width=40, command=self.root.quit).pack(pady=20)

    def calibrazione(self):
        path = filedialog.askopenfilename(title="Seleziona immagine per calibrazione", filetypes=[("Immagini", "*.jpg *.png")])
        if not path:
            return
        try:
            calibra_colore_da_file(path)
            messagebox.showinfo("Successo", "Colore di riferimento salvato.")
        except Exception as e:
            messagebox.showerror("Errore", str(e))

    def analisi_singola(self):
        image_path = filedialog.askopenfilename(title="Seleziona immagine della pizza", filetypes=[("Immagini", "*.jpg *.png")])
        if not image_path:
            return
        try:
            reference_lab = load_reference_color()
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Errore nel caricamento immagine")
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1.2, minDist=100, param1=100, param2=30, minRadius=50, maxRadius=300)
            if circles is None:
                raise ValueError("Nessuna circonferenza rilevata.")
            default_circle = np.uint16(np.around(circles[0][0]))
            def callback_conferma(image_path, circle):
                output_dir = os.path.join(os.path.dirname(__file__), 'output')
                os.makedirs(output_dir, exist_ok=True)
                if not output_dir:
                    return
                csv, heatmap = analizza_immagine_con_roi(image_path, reference_lab, circle, output_dir)
                messagebox.showinfo("Completato", f"Salvati:\n{os.path.basename(csv)}\n{os.path.basename(heatmap)}")
            RoiAdjustmentWindow(self.root, image_path, image_rgb, default_circle, callback_conferma)
        except Exception as e:
            messagebox.showerror("Errore", str(e))

    def analisi_batch(self):
        folder_path = filedialog.askdirectory(title="Seleziona cartella con immagini")
        if not folder_path:
            return
        try:
            reference_lab = load_reference_color()
            output_dir = os.path.join(os.path.dirname(__file__), 'output')
            os.makedirs(output_dir, exist_ok=True)
            if not output_dir:
                return
            risultati = analizza_batch(folder_path, reference_lab, output_dir)
            messagebox.showinfo("Completato", f"Analizzate {len(risultati)} immagini.")
        except Exception as e:
            messagebox.showerror("Errore", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = PizzaColorApp(root)
    root.mainloop()