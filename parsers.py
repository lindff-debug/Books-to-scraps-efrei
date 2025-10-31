import re
import requests
from urllib.parse import urljoin
from parsel import Selector

from settings import BASE_URL, REQUEST_TIMEOUT

def fetch_page(url):
    # récupère le HTML d'une page
    try:
        headers = {"User-Agent": "EFREI-Student/1.0"}
        r = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        return r.text
    except requests.RequestException:
        return None

def clean_price(s):
    # garde que les chiffres et le point
    if not s:
        return ""
    return re.sub(r"[^\d.]", "", s.replace(",", ".")).strip()

def parse_book_page(html, product_url):
    # extrait les 8 champs d'une page produit
    if not html:
        return None
    sel = Selector(text=html)
    data = {}

    data["Title"] = sel.css("h1::text").get()

    price_str = sel.css(".price_color::text").get()
    data["Price"] = clean_price(price_str)

    rating_class = sel.css(".product_main p.star-rating::attr(class)").get()
    data["Rating"] = rating_class.split()[-1] if rating_class else ""

    img_rel = sel.css("#product_gallery img::attr(src)").get()
    data["Image URL"] = urljoin(BASE_URL, img_rel) if img_rel else ""

    # tableau d'infos
    for row in sel.css("table.table-striped tr"):
        header = row.css("th::text").get()
        value = row.css("td::text").get()
        if header == "UPC":
            data["UPC"] = value
        if header == "Availability":
            data["Stock availability"] = (value or "").strip()

    data["Product URL"] = product_url

    cat = sel.css(".breadcrumb li:nth-child(3) a::text").get()
    data["Category"] = (cat or "").strip()

    if not data.get("Title") or not data.get("UPC"):
        return None

    return data

def parse_category_page(html, current_url):
    # urls des livres + page suivante
    sel = Selector(text=html)
    book_urls = []
    for href in sel.css("h3 a::attr(href)").getall():
        book_urls.append(urljoin(current_url, href))

    next_rel = sel.css("li.next a::attr(href)").get()
    next_url = urljoin(current_url, next_rel) if next_rel else None
    return book_urls, next_url

def get_all_category_links(base_url):
    # récupère toutes les catégories depuis l'accueil
    home = fetch_page(base_url)
    if not home:
        return []
    sel = Selector(text=home)
    out = []
    for a in sel.css(".nav-list ul a"):
        link = a.css("::attr(href)").get()
        name = (a.css("::text").get() or "").strip()
        url = urljoin(base_url, link)
        slug = url.rstrip("/").split("/")[-2].split("_")[0]
        out.append({"name": name, "url": url, "slug": slug})
    return out
