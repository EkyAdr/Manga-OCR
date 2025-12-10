import tkinter as tk
from src.gui import MangaTranslatorApp

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = MangaTranslatorApp(root)
        root.mainloop()
    except ImportError as e:
        print(f"Error Import: {e}")
        print("Pastikan struktur folder benar (ada folder 'src').")
        input("Tekan Enter untuk keluar...")