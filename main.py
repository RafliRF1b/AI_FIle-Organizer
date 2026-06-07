from pathlib import Path
from organizer import AIFileOrganizer

def main():
    print("="*70)
    print("🤖 AI FILE ORGANIZER")
    print("="*70)
    print("Program ini akan memindahkan file dari folder sumber ke folder tujuan.\n")

    # Tanya Source Folder
    while True:
        source = input("Masukkan PATH folder yang ingin diorganisir (Source):\n"
                      "Contoh: C:\\Users\\Rafli\\Downloads\n> ").strip()
        
        if Path(source).exists():
            break
        else:
            print("❌ Folder tersebut tidak ditemukan. Coba lagi.\n")

    # Tanya Target Folder
    while True:
        target = input("\nMasukkan PATH folder tujuan organisir (Target):\n"
                      "Contoh: C:\\Users\\Rafli\\Desktop\\Kuliah Rapli\n> ").strip()
        
        if Path(target).exists():
            break
        else:
            print("❌ Folder tujuan tidak ditemukan. Coba lagi.\n")

    print(f"\n✅ Source: {source}")
    print(f"✅ Target: {target}\n")

    # Tanya limit (opsional)
    limit_input = input("Berapa file maksimal yang ingin diproses? (kosongkan untuk semua): ").strip()
    max_files = int(limit_input) if limit_input.isdigit() else None

    # Jalankan Organizer
    organizer = AIFileOrganizer(model="llama3.2")
    
    if organizer.classify_all(source, target, max_files):
        if organizer.review_and_confirm():
            organizer.execute_moves()
        else:
            print("❌ Operasi dibatalkan.")
    else:
        print("❌ Gagal memulai proses.")

if __name__ == "__main__":
    main()