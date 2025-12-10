import os
from PIL import Image, ImageTk

def get_image_files(folder_path):
    """Mencari semua file gambar dalam folder."""
    valid_ext = ('.jpg', '.jpeg', '.png', '.webp')
    return sorted([
        os.path.join(folder_selected, f) 
        for folder_selected, _, files in os.walk(folder_path)
        for f in files if f.lower().endswith(valid_ext)
    ])

def resize_image_for_display(pil_image, target_width=900):
    """Mengubah ukuran gambar agar pas di layar aplikasi."""
    w_percent = target_width / float(pil_image.size[0])
    target_height = int((float(pil_image.size[1]) * float(w_percent)))
    
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:
        resample = Image.LANCZOS
        
    resized_img = pil_image.resize((target_width, target_height), resample)
    tk_image = ImageTk.PhotoImage(resized_img)
    
    return tk_image, w_percent, target_height