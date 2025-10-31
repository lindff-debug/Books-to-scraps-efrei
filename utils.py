import os
import re
import csv

from settings import OUTPUT_DIR

def ensure_dir(path):
    # crée le dossier si besoin
    os.makedirs(path, exist_ok=True)

def slugify(text):
    # nettoie pour un nom de fichier
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "_", text)

def save_to_csv(rows, category_slug):
    # enregistre un CSV par catégorie
    ensure_dir(os.path.join(OUTPUT_DIR, "csv"))
    filename = os.path.join(OUTPUT_DIR, "csv", f"category_{category_slug}.csv")
    headers = ["Title","Price","Stock availability","Rating","Product URL","Image URL","UPC","Category"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in rows:
            # s'assure d'avoir toutes les colonnes
            row = {h: r.get(h, "") for h in headers}
            writer.writerow(row)
    return filename
