"""Laborator 05 - Recomandari content-based folosind cosine similarity.

Dataset: tesco_sample.json (produse Tesco, campul `description` contine HTML).
Pasi: curatare HTML -> preprocesare text -> TF-IDF -> matrice cosine similarity.

Rulare:  python cosine_similarity_tesco.py [cale/catre/tesco_sample.json]
"""
import json
import re
import sys
from html.parser import HTMLParser

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Text de interfata din HTML-ul Tesco, prezent la multe produse; nu descrie produsul.
BOILERPLATE_WORDS = {"view", "safety", "information", "preparation", "usage", "warnings"}
STOP_WORDS = ENGLISH_STOP_WORDS | BOILERPLATE_WORDS


class TextExtractor(HTMLParser):
    """Pastreaza doar textul dintre tag-uri, cu spatiu intre blocuri."""

    def __init__(self):
        super().__init__()
        self.chunks = []

    def handle_data(self, data):
        self.chunks.append(data)


def strip_html(html_text):
    parser = TextExtractor()
    parser.feed(html_text)
    return " ".join(parser.chunks)


def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)  # elimina cifre si caractere speciale
    return " ".join(w for w in text.split() if w not in STOP_WORDS and len(w) > 2)


def top_similar_pairs(similarity, names, descriptions, how_many=10):
    """Perechile cele mai asemanatoare, ignorand descrierile identice (duplicate)."""
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if descriptions[i] != descriptions[j]:
                pairs.append((similarity[i, j], names[i], names[j]))
    return sorted(pairs, reverse=True)[:how_many]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "tesco_sample.json"
    with open(path, encoding="utf-8") as f:
        products = json.load(f)

    names = [p["name"] for p in products]
    descriptions = [preprocess(strip_html(p.get("description") or "")) for p in products]

    tfidf_matrix = TfidfVectorizer().fit_transform(descriptions)
    similarity = cosine_similarity(tfidf_matrix)

    # Sanity check: diagonala = 1 (fiecare produs e identic cu el insusi), matrice simetrica.
    assert abs(similarity[0, 0] - 1.0) < 1e-9 and (abs(similarity - similarity.T) < 1e-9).all()

    matrix_df = pd.DataFrame(similarity, index=names, columns=names).round(4)
    matrix_df.to_csv("similarity_matrix.csv")
    print(f"{len(names)} produse, vocabular TF-IDF: {tfidf_matrix.shape[1]} termeni")
    print("Matricea de similaritate salvata in similarity_matrix.csv\n")
    print(matrix_df.iloc[:5, :5].to_string(), "\n")

    print("Top perechi asemanatoare (fara descrieri identice):")
    for score, a, b in top_similar_pairs(similarity, names, descriptions):
        print(f"  {score:.4f}  {a}  <->  {b}")

    print("\nRecomandari pentru primul produs:", names[0])
    for idx in similarity[0].argsort()[::-1][1:6]:
        print(f"  {similarity[0, idx]:.4f}  {names[idx]}")


if __name__ == "__main__":
    main()
