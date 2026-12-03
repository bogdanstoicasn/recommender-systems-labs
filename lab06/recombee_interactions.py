import random

import pandas as pd
from recombee_api_client.api_client import RecombeeClient, Region
from recombee_api_client.api_requests import (
    AddDetailView,
    Batch,
    RecommendItemsToUser,
)
from recombee_api_client.exceptions import APIException

# Configurare credentiale Recombee
DB_NAME = 'bogdan-sr-dev'
PRIVATE_TOKEN = "lgD8OFLo8qdue8aEGJAFSZAA9LarCcuBQzKTjkR9EitGqkdJ16DjLQUSx11D6P98"
REGION = Region.EU_WEST

client = RecombeeClient(DB_NAME, PRIVATE_TOKEN, region=REGION)

# Configurare dataset CSV (pentru a extrage ID-uri valide de item-uri)
PATH_DATASET = 'movies.csv'
COLOANA_ID = 'movieId'  # Aceeasi coloana ID folosita la Lab 03
BATCH_SIZE = 100

# Configurare generator utilizatori si interactiuni
NUMAR_UTILIZATORI = 20
NUMAR_INTERACTIUNI = 150
DEMO_USER_ID = 'demo_user'
RANDOM_SEED = 42


def load_item_ids():
    """Citeste ID-urile valide ale item-urilor din CSV-ul folosit la Lab 03."""
    df = pd.read_csv(PATH_DATASET, dtype=str)
    if COLOANA_ID not in df.columns:
        raise ValueError(
            f"Coloana '{COLOANA_ID}' nu exista in '{PATH_DATASET}'. "
            f"Coloane disponibile: {list(df.columns)}"
        )

    item_ids = df[COLOANA_ID].dropna().str.strip().unique().tolist()
    if not item_ids:
        raise ValueError("Nu s-au gasit item_id-uri valide in dataset.")

    print(f"S-au incarcat {len(item_ids)} item_id-uri unice din '{PATH_DATASET}'.")
    return item_ids


def generate_interactions(item_ids):
    """
    Genereaza o lista de tupluri (user_id, item_id) pentru AddDetailView.
    Include utilizatori sintetici + un utilizator demonstrativ cu cateva vizualizari initiale.
    """
    rng = random.Random(RANDOM_SEED)
    users = [f"user_{i:03d}" for i in range(1, NUMAR_UTILIZATORI + 1)]
    interactions = []

    # Cateva vizualizari initiale pentru utilizatorul demonstrativ
    seed_items = item_ids[: min(3, len(item_ids))]
    for item_id in seed_items:
        interactions.append((DEMO_USER_ID, item_id))

    # Generare interactiuni aleatorii pe utilizatori si item-uri existente
    for _ in range(NUMAR_INTERACTIUNI):
        user_id = rng.choice(users + [DEMO_USER_ID])
        item_id = rng.choice(item_ids)
        interactions.append((user_id, item_id))

    return interactions


def send_batch(requests):
    """Trimite un lot si raporteaza request-urile esuate (Batch nu arunca exceptie pentru ele)."""
    results = client.send(Batch(requests))
    failed = [(req, res) for req, res in zip(requests, results) if res['code'] >= 300]
    for req, res in failed:
        print(f"Eroare la ({req.user_id}, {req.item_id}): {res['json']}")
    return len(requests) - len(failed)


def send_detail_views(interactions):
    """Trimite interactiunile AddDetailView catre Recombee in loturi (Batch) de cate 100."""
    print(f"Se trimit {len(interactions)} interactiuni AddDetailView in Recombee...")
    sent_ok = 0
    for start in range(0, len(interactions), BATCH_SIZE):
        chunk = interactions[start:start + BATCH_SIZE]
        # cascade_create=True creeaza automat utilizatorul daca nu exista deja
        sent_ok += send_batch(
            [AddDetailView(user_id, item_id, cascade_create=True) for user_id, item_id in chunk]
        )
        print(f"Trimise pana acum: {sent_ok}")

    print(f"Gata: {sent_ok}/{len(interactions)} interactiuni trimise cu succes.")


def get_recommendations_for_user(user_id, count=5):
    """Apeleaza RecommendItemsToUser pentru un utilizator si afiseaza rezultatele."""
    print(f"\nSe cer {count} recomandari pentru utilizatorul '{user_id}'...")
    response = client.send(
        RecommendItemsToUser(user_id, count, cascade_create=True, return_properties=True)
    )
    recs = response.get("recomms", [])

    if not recs:
        print("Nu s-au returnat recomandari (verifica daca exista item-uri in baza).")
        return

    print(f"Recomandari pentru '{user_id}':")
    for idx, rec in enumerate(recs, start=1):
        print(f"  {idx}. itemId={rec['id']} | proprietati={rec.get('values', {})}")


if __name__ == "__main__":
    try:
        valid_item_ids = load_item_ids()
        interactions = generate_interactions(valid_item_ids)
        assert len(interactions) >= 100, "Cerinta laboratorului: minimum 100 de interactiuni"
        send_detail_views(interactions)

        # Testati recomandarile pentru utilizatorul demonstrativ (sau alt user_id)
        get_recommendations_for_user(DEMO_USER_ID, count=5)
    except APIException as e:
        print(f"Eroare API Recombee: {e}")