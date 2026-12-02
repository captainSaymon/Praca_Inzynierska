import asyncio
import json

from database.model.movie.genre import GenreModel
from functions.basic import send_request_with_key, save_data_to_database



# Pobranie listy id i ich oczyszczenie
async def download_genre_data_id(db, url, key):
    table = GenreModel
    response = await asyncio.to_thread(send_request_with_key, url, key)
    print(type(response))

    if response.status_code == 200:
        print("[DATA] DOWNLOAD: genre")

        try:
            data = response.json()
        except json.JSONDecodeError:
            print(f"[ERROR] That is not JSON: {response.text}")
            return []

        genres = data.get("genres", []) if isinstance(data, dict) else data
        saved_ids = []

        for el in genres:
            if not el:
                continue

            await save_data(table, el, db)
            if isinstance(el, dict) and "id" in el:
                saved_ids.append(el["id"])

        return saved_ids

    print(f"[ERROR] genre (status_code={response.status_code})")
    return []


# zapis do bazy
async def save_data(table, data, db):
    ID = data.get("id")
    name = data.get("name")
    element = {"id": ID, "name": name}

    await save_data_to_database(db, table, element)