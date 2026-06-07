from pathlib import Path
import shutil
from collections import defaultdict
from tqdm import tqdm
from ai_classifier import AIFileClassifier

class AIFileOrganizer:
    def __init__(self, model="llama3.2"):
        self.classifier = AIFileClassifier(model)
        self.source_folder = None
        self.target_folder = None
        self.existing_folders = []
        self.allowed_extensions = None
        self.planned_moves = {}  # file_path: {"target_path": Path, "reason": str}

    def get_user_file_filter(self):
        print("\n=== FILTER TIPE FILE ===")
        print("1. Semua file")
        print("2. Hanya dokumen (.pdf, .docx, .pptx, dll)")
        print("3. Hanya gambar (.png, .jpg, dll)")
        print("4. Hanya video")
        print("5. Custom")
        
        choice = input("Pilih (1-5): ").strip()
        
        if choice == "1":
            self.allowed_extensions = None
        elif choice == "2":
            self.allowed_extensions = {".pdf",".docx",".doc",".pptx",".xlsx",".txt",".md"}
        elif choice == "3":
            self.allowed_extensions = {".png",".jpg",".jpeg",".gif",".webp",".bmp"}
        elif choice == "4":
            self.allowed_extensions = {".mp4",".mkv",".mov",".avi"}
        elif choice == "5":
            exts = input("Ketik ekstensi (contoh: .py .cpp .html): ").strip().split()
            self.allowed_extensions = {e.lower().strip() for e in exts}
        else:
            self.allowed_extensions = None

    def should_process_file(self, file_path: Path) -> bool:
        if self.allowed_extensions is None:
            return True
        return file_path.suffix.lower() in self.allowed_extensions

    def scan_existing_folders(self):
        """Scan folder yang sudah ada di TARGET folder"""
        self.existing_folders = [f.name for f in self.target_folder.iterdir() if f.is_dir()]
        print(f"📂 Ditemukan {len(self.existing_folders)} folder di target: {self.existing_folders}")

    def get_best_target_subfolder(self, suggested_category: str, filename: str) -> Path:
        """Pilih subfolder terbaik di dalam Target Folder"""
        suggested_lower = suggested_category.lower()
        filename_lower = filename.lower()

        best_match = None
        best_score = 0

        for folder_name in self.existing_folders:
            folder_lower = folder_name.lower()
            score = 0
            if suggested_lower in folder_lower or folder_lower in suggested_lower:
                score += 5
            if any(word in folder_lower for word in filename_lower.split() if len(word) > 2):
                score += 2
            
            if score > best_score:
                best_score = score
                best_match = folder_name

        # Jika ada folder yang cocok
        if best_match and best_score >= 3:
            return self.target_folder / best_match
        else:
            # Buat folder baru di dalam target
            return self.target_folder / suggested_category

    def classify_all(self, source_folder: str, target_folder: str, max_files: int = None):
        self.source_folder = Path(source_folder)
        self.target_folder = Path(target_folder)
        self.planned_moves.clear()

        if not self.source_folder.exists():
            print("❌ Source folder tidak ditemukan!")
            return False
        if not self.target_folder.exists():
            print("❌ Target folder tidak ditemukan!")
            return False

        self.scan_existing_folders()
        self.get_user_file_filter()

        files = [f for f in self.source_folder.iterdir() 
                if f.is_file() and self.should_process_file(f)]
        
        if max_files:
            files = files[:max_files]

        print(f"🤖 AI menganalisis {len(files)} file dari '{self.source_folder.name}'...\n")

        for file_path in tqdm(files):
            category, reason = self.classifier.classify_file(file_path)
            target_subfolder = self.get_best_target_subfolder(category, file_path.name)
            
            self.planned_moves[file_path] = {
                "target_path": target_subfolder / file_path.name,
                "category": category,
                "reason": reason
            }

        return True

    def show_detailed_summary(self):
        print("\n" + "="*100)
        print("📋 RENCANA PEMINDAHAN FILE")
        print("="*100)
        
        summary = defaultdict(list)
        for file_path, info in self.planned_moves.items():
            target_folder_name = info["target_path"].parent.name
            summary[target_folder_name].append(file_path.name)

        for folder in sorted(summary.keys()):
            print(f"\n📁 {folder} ({len(summary[folder])} file):")
            for name in summary[folder]:
                print(f"   • {name}")
        print("\n" + "="*100)

    def modify_single_file(self):
        file_list = list(self.planned_moves.keys())
        for i, fp in enumerate(file_list, 1):
            target_name = self.planned_moves[fp]["target_path"].parent.name
            print(f"{i:2d}. {fp.name}  →  {target_name}")

        try:
            idx = int(input("\nPilih nomor file yang ingin diubah (0=batal): ")) - 1
            if idx == -1: return
            file_path = file_list[idx]
            new_folder = input("Masukkan nama subfolder tujuan baru: ").strip()
            if new_folder:
                new_target = self.target_folder / new_folder / file_path.name
                self.planned_moves[file_path]["target_path"] = new_target
                print("✅ Diubah.")
        except:
            print("Input tidak valid.")

    def review_and_confirm(self) -> bool:
        while True:
            self.show_detailed_summary()
            print("\n1. ✅ Lanjutkan pemindahan")
            print("2. ✏️ Ubah tujuan salah satu file")
            print("3. ❌ Batal")
            print("4. 🔄 Analisis ulang")
            
            choice = input("\nPilihan (1-4): ").strip()
            if choice == "1": return True
            elif choice == "2": self.modify_single_file()
            elif choice == "3": return False
            elif choice == "4": 
                return self.classify_all(str(self.source_folder), str(self.target_folder))

    def execute_moves(self):
        print("\n🚀 Memindahkan file ke target folder...\n")
        moved = 0
        for file_path, info in self.planned_moves.items():
            target_path = info["target_path"]
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                shutil.move(str(file_path), str(target_path))
                print(f"✅ {file_path.name}  →  {target_path.parent.name}")
                moved += 1
            except Exception as e:
                print(f"❌ Gagal: {file_path.name} ({e})")
        
        print(f"\n🎉 Selesai! {moved} file berhasil dipindahkan ke '{self.target_folder.name}'")