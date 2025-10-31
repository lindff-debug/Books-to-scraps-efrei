# Books to Scrape — Projet (style simple)

Objectif : récupérer les livres par catégorie, créer un CSV par catégorie et télécharger les images.

## Champs (8)
Title, Price, Stock availability, Rating, Product URL, Image URL, UPC, Category

## Installation
```bash
pip install requests parsel
```

## Lancer
```bash
python scrape.py
# exemples
python scrape.py --categories travel poetry
python scrape.py --max-pages 1 --delay 0.1
python scrape.py --outdir rendu
```

## Sortie
- CSV dans `outputs/csv/`
- Images dans `outputs/images/<categorie>/`
