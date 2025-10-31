import argparse
import time
import os

from settings import BASE_URL, DEFAULT_DELAY, OUTPUT_DIR
from parsers import fetch_page, parse_book_page, parse_category_page, get_all_category_links
from utils import save_to_csv, slugify, ensure_dir

def scrape_category(initial_url, category_slug, max_pages, delay):
    # parcourt toutes les pages d'une catégorie
    all_rows = []
    url = initial_url
    page = 1

    while url:
        print(f"-> {category_slug} | page {page}")
        html = fetch_page(url)
        if not html:
            break

        book_urls, next_url = parse_category_page(html, url)

        for b in book_urls:
            book_html = fetch_page(b)
            if not book_html:
                continue
            row = parse_book_page(book_html, b)
            if not row:
                continue
            all_rows.append(row)

            # pause entre livres
            time.sleep(delay)

        url = next_url
        page += 1

        if max_pages is not None and page > max_pages:
            break

        if url:
            time.sleep(1.0)  # petite pause entre pages

    if all_rows:
        save_to_csv(all_rows, category_slug)
        print(f"Catégorie '{category_slug}': {len(all_rows)} livres.")
    else:
        print(f"Catégorie '{category_slug}': aucun livre.")

    return len(all_rows)

def filter_categories(categories, wanted):
    # garde seulement celles demandées
    if not wanted:
        return categories
    w = {s.lower() for s in wanted}
    out = []
    for c in categories:
        if c["slug"].lower() in w or c["name"].lower() in w:
            out.append(c)
    if not out:
        print("Aucune catégorie trouvée pour:", ", ".join(wanted))
    return out

def main():
    parser = argparse.ArgumentParser(description="Books to Scrape — CSV + images (8 champs).")
    parser.add_argument("--categories", nargs="*", help="slugs ou noms (ex: travel poetry)")
    parser.add_argument("--max-pages", type=int, default=None, help="limite pages par catégorie")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="pause entre livres (s)")
    parser.add_argument("--outdir", type=str, default=OUTPUT_DIR, help="dossier de sortie")

    args = parser.parse_args()

    # met à jour le dossier de sortie si besoin
    global OUTPUT_DIR
    if args.outdir and args.outdir != OUTPUT_DIR:
        OUTPUT_DIR = args.outdir  # simple et direct
        ensure_dir(os.path.join(OUTPUT_DIR, "csv"))
        ensure_dir(os.path.join(OUTPUT_DIR, "images"))

    print("Démarrage du scraping...")
    categories = get_all_category_links(BASE_URL)
    if not categories:
        print("Impossible de récupérer les catégories.")
        return 2

    targets = filter_categories(categories, args.categories)
    if not targets:
        return 1

    total = 0
    for c in targets:
        print("=" * 50)
        print(f"Catégorie : {c['name']} ({c['slug']})")
        total += scrape_category(c["url"], c["slug"], args.max_pages, args.delay)
        print("=" * 50)
        time.sleep(1.0)

    print(f"Terminé. Total livres: {total}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
