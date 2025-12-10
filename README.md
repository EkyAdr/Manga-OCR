````markdown
# 📚 Manga Translator Ultimate (Modular Edition)

**Manga Translator Ultimate** adalah aplikasi penerjemah komik otomatis berbasis desktop yang menggunakan kekuatan **Google Gemini Vision AI** untuk membaca dan menerjemahkan teks dalam gambar.

## 🌟 Fitur Utama

-   **Modular Architecture:** Kode terstruktur rapi (Clean Code) memisahkan *backend* dan *frontend*.
-   **Gemini Vision AI Core:** Menggunakan model terbaru (Gemini 2.5/2.0 Flash) untuk membaca teks, bahkan yang memiliki font aneh atau outline tebal.
-   **Manual Selection (God Mode):** Fitur seleksi manual (Klik & Tarik) untuk menerjemahkan area spesifik yang gagal dideteksi otomatis.
-   **Smart Auto-Scan:** Menggabungkan EasyOCR (untuk deteksi posisi) dan Gemini (untuk membaca & translate).
-   **Anti-Limit System:** Penanganan otomatis error `429 Quota Exceeded` dengan mekanisme *auto-retry*.
-   **Overlay Text:** Menimpa teks asli dengan hasil terjemahan langsung di atas gambar.

---

## 📂 Struktur Proyek

Berikut adalah struktur folder proyek ini:

```text
Manga_Translator/
│
├── main.py                # Entry Point (Jalankan file ini)
├── requirements.txt       # Daftar library yang dibutuhkan
│
└── src/                   # Source Code Inti
    ├── __init__.py        # Penanda package Python
    ├── gui.py             # Mengatur tampilan antarmuka (Tkinter)
    ├── ai_engine.py       # Logika komunikasi dengan Google Gemini
    ├── ocr_engine.py      # Logika EasyOCR (Mata Detektor)
    └── utils.py           # Fungsi bantuan (Resize gambar, load file)
````

-----

Versi ini telah di-refactor menggunakan **Struktur Modular**, memisahkan logika AI, OCR, dan Tampilan (GUI) agar kode lebih rapi, mudah dibaca, dan mudah dikembangkan.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![AI](https://img.shields.io/badge/AI-Google%20Gemini-orange)](https://ai.google.dev/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## ⚙️ Persyaratan Sistem

1.  **Python 3.10** atau lebih baru.
2.  **Google API Key** (Gratis). Dapatkan di [Google AI Studio](https://aistudio.google.com/app/apikey).
3.  Koneksi Internet stabil.

-----

## 🚀 Instalasi & Cara Menjalankan

Ikuti langkah-langkah ini untuk memulai:

### 1\. Instalasi Library

Buka terminal/CMD di dalam folder `Manga_Translator/`, lalu jalankan:

```bash
pip install -r requirements.txt
```

*(Pastikan internet lancar karena akan mendownload model EasyOCR dan library Google).*

### 2\. Menjalankan Aplikasi

Jangan jalankan file di dalam folder `src/`. Jalankan file `main.py` yang ada di luar:

```bash
python main.py
```

-----

## 🎮 Panduan Penggunaan

### 1\. Setup Awal

  * Klik tombol **🔑 Set API Key**.
  * Masukkan API Key Gemini kamu.
  * Tunggu hingga status berubah menjadi **"API OK"**. Program akan otomatis mencari model terbaik (Gemini 2.5/2.0/1.5 Flash) di akunmu.

### 2\. Auto Scan (Otomatis)

  * Klik **📂 Buka Folder** dan pilih folder chapter komik.
  * Klik tombol **✨ Auto Scan**.
  * Program akan mendeteksi semua balon kata dan menerjemahkannya.
  * Centang **"Overlay Text"** jika ingin teks terjemahan menempel di gambar.

### 3\. Manual Mode (God Mode)

Jika ada teks yang terlewat atau ingin menerjemahkan SFX (Sound Effect):

  * Arahkan mouse ke gambar.
  * **Klik Kiri (Tahan)** -\> **Tarik Kotak** mengelilingi teks -\> **Lepas**.
  * AI akan menerjemahkan area yang kamu pilih secara instan.

### 4\. Navigasi

  * **Klik Kanan** pada kotak hijau/cyan untuk melihat detail teks asli & terjemahan di panel samping.
  * Gunakan tombol **\<** dan **\>** untuk berpindah halaman.

-----

## 🛠️ Troubleshooting

**Q: Error `ModuleNotFoundError: No module named 'src'`?**

  * **A:** Pastikan kamu menjalankan program dari folder utama dengan perintah `python main.py`, BUKAN masuk ke folder src lalu menjalankan `python gui.py`.

**Q: Error `429 Resource Exhausted`?**

  * **A:** Kuota gratisan Google sedang limit (terlalu ngebut). Tunggu saja, program akan otomatis jeda 20 detik dan mencoba lagi.

**Q: Error `404 Model Not Found`?**

  * **A:** Pastikan library Google sudah diupdate: `python -m pip install --upgrade google-generativeai`. Program ini memiliki fitur *Auto-Detect* yang seharusnya mencegah error ini.

-----

## 📜 Credits

Dibuat menggunakan:

  * [Google Generative AI SDK](https://ai.google.dev/)
  * [EasyOCR](https://github.com/JaidedAI/EasyOCR)
  * [Tkinter](https://docs.python.org/3/library/tkinter.html)

-----

*Happy Reading & Scanlating\!* 🚀

```
Kaguya Empress
```
