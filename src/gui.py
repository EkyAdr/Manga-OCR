import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, Scrollbar, ttk, simpledialog
from PIL import Image

# Import modul buatan kita sendiri
from src.utils import get_image_files, resize_image_for_display
from src.ai_engine import AIEngine
from src.ocr_engine import OCREngine

class MangaTranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Manga Translator Ultimate (Modular Version)")
        self.root.geometry("1300x900")

        # --- Inisialisasi Engine ---
        self.ai = AIEngine()
        self.ocr = OCREngine(use_gpu=False) # Set True jika punya GPU NVIDIA

        # --- Data ---
        self.image_list = []
        self.current_index = 0
        self.ocr_results = []
        self.scale_factor = 1.0
        self.pil_image = None
        self.tk_image = None

        # Data Mouse
        self.rect_start_x = None
        self.rect_start_y = None
        self.is_drawing = False

        self.setup_ui()

    def setup_ui(self):
        # Toolbar
        self.toolbar = tk.Frame(self.root, bd=1, relief=tk.RAISED, bg="#2d2d2d")
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        btn_open = tk.Button(self.toolbar, text="📂 Buka Folder", bg="#444", fg="white", command=self.load_folder)
        btn_open.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.btn_api = tk.Button(self.toolbar, text="🔑 Set API Key", bg="#d9534f", fg="white", command=self.set_api_key)
        self.btn_api.pack(side=tk.LEFT, padx=5)

        tk.Label(self.toolbar, text=" | ", bg="#2d2d2d", fg="white").pack(side=tk.LEFT)
        self.btn_prev = tk.Button(self.toolbar, text=" < ", command=self.prev_image, state=tk.DISABLED)
        self.btn_prev.pack(side=tk.LEFT, padx=2)
        self.lbl_page = tk.Label(self.toolbar, text="0/0", bg="#2d2d2d", fg="white", width=6)
        self.lbl_page.pack(side=tk.LEFT, padx=2)
        self.btn_next = tk.Button(self.toolbar, text=" > ", command=self.next_image, state=tk.DISABLED)
        self.btn_next.pack(side=tk.LEFT, padx=2)

        self.btn_auto = tk.Button(self.toolbar, text="✨ Auto Scan", bg="#0275d8", fg="white", font=("Arial", 10, "bold"), command=self.start_auto_scan)
        self.btn_auto.pack(side=tk.LEFT, padx=15)
        
        self.chk_overlay_var = tk.BooleanVar(value=True)
        tk.Checkbutton(self.toolbar, text="Overlay Text", variable=self.chk_overlay_var, bg="#2d2d2d", fg="white", selectcolor="#444").pack(side=tk.LEFT, padx=5)

        # Main Area
        self.main_split = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg="#1e1e1e")
        self.main_split.pack(fill=tk.BOTH, expand=True)

        # Canvas
        self.canvas_frame = tk.Frame(self.main_split, bg="#1e1e1e")
        self.main_split.add(self.canvas_frame, width=900)

        self.canvas = tk.Canvas(self.canvas_frame, bg="#1e1e1e", cursor="cross")
        self.scroll_y = Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_x = Scrollbar(self.canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set)
        self.scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Bind Mouse
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Button-3>", self.on_right_click)

        # Editor Frame
        self.editor_frame = tk.Frame(self.main_split, bg="#f0f0f0")
        self.main_split.add(self.editor_frame)

        tk.Label(self.editor_frame, text="Original:", bg="#f0f0f0", font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
        self.txt_original = tk.Text(self.editor_frame, height=6, width=30)
        self.txt_original.pack(padx=5, fill=tk.X)

        tk.Label(self.editor_frame, text="Terjemahan:", bg="#f0f0f0", font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
        self.txt_translated = tk.Text(self.editor_frame, height=15, width=30, bg="#e6f7ff")
        self.txt_translated.pack(padx=5, fill=tk.BOTH, expand=True)
        
        # Status Bar
        self.status_var = tk.StringVar(value="Siap.")
        self.status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W, bg="#333", fg="white")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def set_api_key(self):
        key = simpledialog.askstring("API Key", "Masukkan Google Gemini API Key:")
        if not key: return
        self.btn_api.config(text="Checking...")
        self.root.update()
        
        success, msg = self.ai.set_api_key(key)
        if success:
            messagebox.showinfo("Sukses", f"Terhubung ke: {msg}")
            self.btn_api.config(bg="#5cb85c", text="API OK")
        else:
            messagebox.showerror("Gagal", msg)
            self.btn_api.config(text="API Error")

    def load_folder(self):
        d = filedialog.askdirectory()
        if not d: return
        # Menggunakan utils
        from src.utils import get_image_files
        self.image_list = get_image_files(d) # Perbaikan: panggil fungsi yang benar
        
        # Implementasi ulang manual untuk get_image_files jika import bermasalah atau langsung inline:
        valid_ext = ('.jpg', '.jpeg', '.png', '.webp')
        self.image_list = sorted([os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(valid_ext)])

        if self.image_list:
            self.current_index = 0
            self.load_image()

    def load_image(self):
        if not self.image_list: return
        path = self.image_list[self.current_index]
        self.status_var.set(f"File: {os.path.basename(path)}")
        self.ocr_results = []
        self.canvas.delete("all")
        self.txt_original.delete(1.0, tk.END)
        self.txt_translated.delete(1.0, tk.END)

        img = Image.open(path)
        
        # Menggunakan utils
        self.tk_image, self.scale_factor, h = resize_image_for_display(img)
        self.pil_image = img # Simpan original untuk crop
        
        self.canvas.config(scrollregion=(0, 0, self.tk_image.width(), self.tk_image.height()))
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_image)
        self.lbl_page.config(text=f"{self.current_index + 1}/{len(self.image_list)}")
        self.update_nav()

    def next_image(self):
        if self.current_index < len(self.image_list) - 1:
            self.current_index += 1
            self.load_image()
    
    def prev_image(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.load_image()

    def update_nav(self):
        self.btn_prev.config(state=tk.NORMAL if self.current_index > 0 else tk.DISABLED)
        self.btn_next.config(state=tk.NORMAL if self.current_index < len(self.image_list) - 1 else tk.DISABLED)

    # --- AUTO SCAN LOGIC ---
    def start_auto_scan(self):
        if not self.image_list: return
        self.btn_auto.config(state=tk.DISABLED, text="Scanning...")
        threading.Thread(target=self.run_auto_scan).start()

    def run_auto_scan(self):
        try:
            path = self.image_list[self.current_index]
            self.status_var.set("Mendeteksi balon kata (EasyOCR)...")
            
            # Panggil OCREngine
            boxes = self.ocr.detect_boxes(path)
            
            results = []
            orig_full = Image.open(path)
            
            for i, (bbox, _) in enumerate(boxes):
                self.status_var.set(f"Vision AI Processing: Box {i+1}/{len(boxes)}...")
                
                # Crop Coordinate
                x_min, y_min = min(p[0] for p in bbox), min(p[1] for p in bbox)
                x_max, y_max = max(p[0] for p in bbox), max(p[1] for p in bbox)
                
                pad = 10
                crop = orig_full.crop((max(0, x_min-pad), max(0, y_min-pad), x_max+pad, y_max+pad))
                
                # Panggil AIEngine
                orig_txt, indo_txt = self.ai.translate_image(crop)
                
                results.append({'coords': [x_min, y_min, x_max, y_max], 'orig': orig_txt, 'indo': indo_txt})
            
            self.ocr_results = results
            self.root.after(0, self.draw_results)

        except Exception as e:
            print(e)
        finally:
            self.root.after(0, lambda: self.btn_auto.config(state=tk.NORMAL, text="✨ Auto Scan"))

    def draw_results(self):
        self.canvas.delete("box"); self.canvas.delete("overlay_text")
        self.status_var.set(f"Selesai. {len(self.ocr_results)} teks.")
        
        for res in self.ocr_results:
            c = res['coords']
            x1, y1 = c[0]*self.scale_factor, c[1]*self.scale_factor
            x2, y2 = c[2]*self.scale_factor, c[3]*self.scale_factor
            
            self.canvas.create_rectangle(x1, y1, x2, y2, outline="#00ff00", width=2, tags="box")
            if self.chk_overlay_var.get():
                self.create_overlay(x1, y1, x2, y2, res['indo'])

    # --- MANUAL SELECT LOGIC ---
    def on_mouse_down(self, event):
        self.rect_start_x = self.canvas.canvasx(event.x)
        self.rect_start_y = self.canvas.canvasy(event.y)
        self.is_drawing = True
        self.canvas.delete("temp_rect")

    def on_mouse_drag(self, event):
        if not self.is_drawing: return
        cur_x, cur_y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        self.canvas.delete("temp_rect")
        self.canvas.create_rectangle(self.rect_start_x, self.rect_start_y, cur_x, cur_y, outline="cyan", width=2, dash=(4, 4), tags="temp_rect")

    def on_mouse_up(self, event):
        if not self.is_drawing: return
        self.is_drawing = False
        cur_x, cur_y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        
        if abs(cur_x - self.rect_start_x) < 10: return

        # Konversi balik ke koordinat asli
        x1 = min(self.rect_start_x, cur_x) / self.scale_factor
        y1 = min(self.rect_start_y, cur_y) / self.scale_factor
        x2 = max(self.rect_start_x, cur_x) / self.scale_factor
        y2 = max(self.rect_start_y, cur_y) / self.scale_factor
        
        self.status_var.set("Menganalisa manual...")
        threading.Thread(target=self.process_manual, args=(x1, y1, x2, y2)).start()

    def process_manual(self, x1, y1, x2, y2):
        try:
            crop = self.pil_image.crop((x1, y1, x2, y2))
            orig, indo = self.ai.translate_image(crop)
            self.root.after(0, lambda: self.show_manual(x1, y1, x2, y2, orig, indo))
        except Exception as e: print(e)

    def show_manual(self, x1, y1, x2, y2, orig, indo):
        self.txt_original.delete(1.0, tk.END); self.txt_original.insert(tk.END, orig)
        self.txt_translated.delete(1.0, tk.END); self.txt_translated.insert(tk.END, indo)
        
        sx1, sy1 = x1*self.scale_factor, y1*self.scale_factor
        sx2, sy2 = x2*self.scale_factor, y2*self.scale_factor
        
        self.canvas.delete("temp_rect")
        self.canvas.create_rectangle(sx1, sy1, sx2, sy2, outline="cyan", width=2, tags="box")
        self.ocr_results.append({'coords': [x1, y1, x2, y2], 'orig': orig, 'indo': indo})
        
        if self.chk_overlay_var.get():
            self.create_overlay(sx1, sy1, sx2, sy2, indo)
        self.status_var.set("Selesai manual.")

    def create_overlay(self, x1, y1, x2, y2, text):
        w, h = x2 - x1, y2 - y1
        cx, cy = x1 + w/2, y1 + h/2
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="", tags="overlay_text")
        font_size = max(8, int(h / 4))
        self.canvas.create_text(cx, cy, text=text, width=w-5, fill="black", font=("Arial", font_size, "bold"), justify="center", tags="overlay_text")

    def on_right_click(self, event):
        cx, cy = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        for res in self.ocr_results:
            c = res['coords']
            x1, y1 = c[0]*self.scale_factor, c[1]*self.scale_factor
            x2, y2 = c[2]*self.scale_factor, c[3]*self.scale_factor
            if x1 <= cx <= x2 and y1 <= cy <= y2:
                self.txt_original.delete(1.0, tk.END); self.txt_original.insert(tk.END, res['orig'])
                self.txt_translated.delete(1.0, tk.END); self.txt_translated.insert(tk.END, res['indo'])
                return