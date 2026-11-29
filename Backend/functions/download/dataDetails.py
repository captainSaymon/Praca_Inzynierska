import asyncio
import httpx

from functions.basic import get_max_id, search_id, read_element, save_data_to_database
from schema.movie.person import PersonDetailsSchema
from schema.movie.movie import MovieDetailsSchema
from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.model import ArrayMovie, ArrayPerson
from database.model.movie.cast import CastModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.movie_production import MovieProductionModel
from database.model.movie.production import ProductionModel
from database.model.movie.image import ImageModel




# pobieranie danych o filmach
async def get_data(db, start: bool, api_key, url, url_download_image):
    number_limits: int = 30
    limits = httpx.Limits(max_keepalive_connections=number_limits, max_connections=100)

    async with httpx.AsyncClient(limits=limits, timeout=10.0) as client:
        semaphore = asyncio.Semaphore(number_limits)
        params = {"language": "pl", "api_key": api_key}

        action = None            
        if 'person' in url.lower():
            table_id = ArrayPerson
            table_data = PersonModel
            action = 'person'

        elif '/movie' in url.lower():
            table_id = ArrayMovie
            table_data = MovieModel
            action = 'movie'
            params["append_to_response"] = "credits"

        else:
            return {"[ERROR]": "zla nazwa"}

        # ID od ktorego pobieramy dane
        start_id = None
        
        if start:
            start_id = get_max_id(db, table_data)
            print(f"[DATA] MAX ID: {start_id}")

        tasks = []

        async for element in read_element(table_id, db):
            id = element.id

            if start_id and start_id > id:
                continue

            url_data = url.format(ID=id)

            task = asyncio.create_task(send_async_request(client, url_data, semaphore, params))
            tasks.append((id, task))


        for item_id, task in tasks:
            try:
                response = await task

                if response and response.status_code == 200:
                    result = response.json()

                    if action == 'movie':
                        movie_data = convert_to_schema_movie(result)
                        await clean_person_form_list(movie_data, db)
                        await save_data(table_data, movie_data, db)
                        await save_genre_data(movie_data.genres, movie_data.id, db)
                        await save_and_create_production_data(movie_data.production, movie_data.id, db)
                        await save_cast_data(movie_data.cast, movie_data.id, db)
                        await save_image(movie_data.poster_path, movie_data.id, db, url_download_image, type_data=action, client=client, semaphore=semaphore)
                        
                    elif action == 'person':
                        person_data = convert_to_schema_person(result)
                        await save_data(table_data, person_data, db)
                        await save_image(person_data.profile_path, person_data.id, db, url_download_image, type_data=action, client=client, semaphore=semaphore)

                    else:
                        print({'ERROR': 'Nie ma danych do wyszukania'})
                else:
                    status = response.status_code if response else "Brak odpowiedzi"
                    print(f"[WARNING] {item_id}: {status}")
                    
            except Exception as e:
                print(f"[ERROR] {item_id}: {e}")


# Wysłanie zapytania z kluczem API async
async def send_async_request(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore, params: dict, max_retries: int = 3):
    async with semaphore:
        for attempt in range(max_retries):
            try:
                if params:
                    response = await client.get(url, params=params)
                else:
                    response = await client.get(url)

                if response.status_code == 200:
                    response.encoding = "utf-8"
                    return response

                if response.status_code == 429:
                    retry_after = float(response.headers.get("Retry-After", 1.5))
                    await asyncio.sleep(retry_after)
                    continue

                if response.status_code in (500, 502, 503, 504):
                    await asyncio.sleep(0.5 * (attempt + 1))
                    continue

                print(f"[HTTP {response.status_code}] dla {url}")
                return None

            except httpx.RequestError as e:
                print(f"[WEB ERROR] próba {attempt + 1}/{max_retries} dla {url}: {e}")
                await asyncio.sleep(0.5 * (attempt + 1))

            except Exception as e:
                print(f"[ERROR] dla {url}: {e}")
                return None

        print(f"[LIMIT] Brak poprawnej odpowiedzi dla {url}")
        return None


# zmniejeszenie ilości aktorów/twórców kierujac sie popularnoscia
async def clean_person_form_list(data: MovieDetailsSchema, db):
    data.cast = await clean_array_by_id(data.cast, db, ArrayPerson)


# czszczenie listy po id z dostepnej tablicy
async def clean_array_by_id(array, db, table):
    result = []
    for person in array:
        person_id = person.id  
        search_result = await search_id(person_id, db, table)
        
        if search_result:
            result.append(person)
            
    return result
    

# konwersja 
def convert_to_schema_movie(data):
    return MovieDetailsSchema.model_validate(data)


# konwersja
def convert_to_schema_person(data):
    return PersonDetailsSchema.model_validate(data)


# zapis danych do bazy
async def save_data(table, data, db):
    kwargs = (data.model_dump() if hasattr(data, "model_dump") else data.dict())
    for key in ("cast", "genres", "production", "poster_path", "profile_path"):
        kwargs.pop(key, None)

    await save_data_to_database(db, table, kwargs)


async def save_cast_data(cast, id, db):
    for person in cast:
        row_data = {
            "id_person": person.id,
            "id_movie": id,
            "character": person.character,
            "department": person.known_for_department,
            "credit_order": person.order,
        }

        await save_data_to_database(db, CastModel, row_data)


async def save_genre_data(genres, id, db):
    for genre in genres:
        row_data = {
            "id_genre": genre.id,
            "id_movie": id,
        }

        await save_data_to_database(db, MovieGenresModel, row_data)


async def save_and_create_production_data(production, id, db):
    add_production = {
        "id": production.id,
        "name": production.name,
    }

    await save_data_to_database(db, ProductionModel, add_production)
    
    movie_production = {
        "id_production": production.id,
        "id_movie": id,
    }

    await save_data_to_database(db, MovieProductionModel, movie_production)


async def save_image(path: str | None, id: int, db, base_url: str, type_data: str, client: httpx.AsyncClient | None = None, semaphore: asyncio.Semaphore | None = None):
    if not path:
        return

    image_url = f"{base_url}{path}"

    if client is not None and semaphore is not None:
        response = await send_async_request(client, image_url, semaphore, params=None)
    else:
        async with httpx.AsyncClient(timeout=10.0) as temp_client:
            temp_semaphore = asyncio.Semaphore(1)
            response = await send_async_request(temp_client, image_url, temp_semaphore, params=None)

    if not response or response.status_code != 200:
        print(f"[WARNING] Nie pobrano obrazu ({type_data} {id}): {image_url}")
        return

    row_data = {
        "id": id,
        "type_data": type_data,
        "image_data": response.content,
    }

    await save_data_to_database(db, ImageModel, row_data)

