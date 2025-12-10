import easyocr

class OCREngine:
    def __init__(self, use_gpu=False):
        self.reader = None
        self.use_gpu = use_gpu

    def load_model(self):
        """Memuat model EasyOCR jika belum ada."""
        if self.reader is None:
            print("Loading EasyOCR Model...")
            # Kita pakai 'en' saja karena hanya butuh deteksi kotak, bukan baca teks
            self.reader = easyocr.Reader(['en'], gpu=self.use_gpu)

    def detect_boxes(self, image_path):
        """Mendeteksi lokasi balon kata."""
        self.load_model()
        # text_threshold=0.4 agar lebih sensitif mendeteksi balon pudar
        return self.reader.readtext(image_path, paragraph=True, text_threshold=0.4)