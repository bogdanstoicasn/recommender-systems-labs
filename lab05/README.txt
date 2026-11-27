# Laborator 05 - Recomandari content-based folosind cosine similarity

## Dataset

`tesco_sample.json` - 266 produse Tesco. Textul folosit: campul "description"
(contine HTML, care este eliminat inainte de prelucrare).

## Rulare

```
pip install scikit-learn pandas
python cosine_similarity_tesco.py tesco_sample.json
```

Iesire: `similarity_matrix.csv` (matrice 266 x 266 cu scorurile cosine similarity,
randuri/coloane = numele produselor) + top perechi si recomandari afisate in consola.

## Pipeline

1. Eliminare tag-uri HTML (html.parser din biblioteca standard).
2. Preprocesare: litere mici, eliminare cifre si caractere speciale, eliminare
   stopwords englezesti (lista din scikit-learn) + cuvinte de interfata Tesco
   ("view", "safety", "information"...), eliminare cuvinte sub 3 litere.
3. Vectorizare TF-IDF (TfidfVectorizer) - vocabular de 3573 termeni.
4. cosine_similarity intre toti vectorii -> matricea de similaritate.

## Exemplu de doua produse asemanatoare

**"Skinny Tan Gradual Tanner 125Ml"  <->  "Skinny Tan Moisture Mousse Express 150Ml"**

Scor cosine similarity: **0.6684**

De ce are sens: ambele sunt produse de autobronzare (categoria Health & Beauty >
Body Skincare > Fake Tan), de la acelasi brand, dar sunt produse diferite (o crema
progresiva vs. o spuma express). Descrierile au in comun termeni specifici precum
"tan", "self tanning", "skinnytan", "vegans", "moisturising", pe care TF-IDF ii
pondereaza mult pentru ca apar in putine produse din dataset. Prin comparatie,
un produs fara legatura (Tesco Fun Animal Beach Towel) are cu ele scoruri de
doar 0.02-0.03.

Observatie: perechea cu scorul maxim este "Blue Balloon Arch 60 Balloons" <->
"Pink Balloon Arch 60 Balloons" (0.9946) - acelasi produs in alta culoare, cu
descriere aproape identica. Este corect, dar mai putin interesant ca recomandare,
de aceea am evidentiat perechea de mai sus.