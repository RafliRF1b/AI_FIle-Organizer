import ollama
from pathlib import Path
from typing import Tuple, Dict

class AIFileClassifier:
    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def classify_file(self, file_path: Path) -> Tuple[str, str]:
        try:
            size_mb = file_path.stat().st_size / (1024 * 1024)
            ext = file_path.suffix.lower()
            
            prompt = f"""
Kamu adalah AI File Organizer yang cerdas dan teliti.
Klasifikasikan file ini ke dalam satu folder yang paling masuk akal.

Nama file : {file_path.name}
Ekstensi  : {ext}
Ukuran    : {size_mb:.2f} MB

Jawab dengan format EXAK ini (jangan tambah apa pun di luar format):

Kategori: nama_folder
Alasan: alasan singkat
"""

            response = ollama.chat(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}]
            )
            
            result = response['message']['content'].strip()
            
            category = "others"
            reason = "Tidak terklasifikasi"
            
            for line in result.split('\n'):
                line = line.strip()
                if line.lower().startswith("kategori:"):
                    category = line.split(":", 1)[1].strip().lower().replace(" ", "_").replace("/", "_")
                elif line.lower().startswith("alasan:"):
                    reason = line.split(":", 1)[1].strip()
            
            return category, reason

        except Exception as e:
            return "others", f"Error: {str(e)}"