import google.generativeai as genai
import time

class AIEngine:
    def __init__(self):
        self.api_key = ""
        self.model = None
        self.model_name = "Offline"

    def set_api_key(self, key):
        self.api_key = key
        genai.configure(api_key=self.api_key)
        return self._auto_connect_model()

    def _auto_connect_model(self):
        """Mencari model terbaik yang tersedia di akun user."""
        try:
            available = [m.name.replace("models/", "") for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            
            # Prioritas dari yang tercanggih/tercepat
            priority = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-pro"]
            selected = next((p for p in priority if any(p in m for m in available)), available[0] if available else None)
            
            if not selected:
                raise Exception("Tidak ada model Gemini yang cocok.")

            self.model = genai.GenerativeModel(selected)
            # Tes Ping
            self.model.generate_content("Hi")
            self.model_name = selected
            return True, selected
        except Exception as e:
            return False, str(e)

    def translate_image(self, pil_image):
        """Mengirim gambar ke Gemini dengan sistem Anti-Limit (Retry)."""
        if not self.model: return "Error", "API Key Belum Diset"

        prompt = """
        Task: Transcribe text from this comic crop and translate to Indonesian (Casual/Gaul).
        Ignore outlines/shadows.
        Output Format:
        Original: [Text]
        Indo: [Translation]
        """
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                res = self.model.generate_content([prompt, pil_image])
                text_response = res.text.strip()
                
                orig = "..."
                indo = text_response
                
                for line in text_response.split('\n'):
                    if line.startswith("Original:"): orig = line.replace("Original:", "").strip()
                    elif line.startswith("Indo:"): indo = line.replace("Indo:", "").strip()
                
                return orig, indo

            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "quota" in error_msg.lower():
                    print(f"⚠️ Limit Google Habis. Tunggu 20 detik... (Percobaan {attempt+1})")
                    time.sleep(20)
                    continue
                else:
                    return "Error", f"AI Fail: {e}"
        
        return "Gagal", "Limit Harian Habis. Coba besok."