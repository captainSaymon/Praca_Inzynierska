import asyncio
import httpx

from functions.basic import BasicMetods
from schema.movie.person import PersonDetailsSchema
from schema.movie.movie import MovieDetailsSchema
from schema.movie.genre import MovieGenresSchema
from schema.movie.production import ProductionSchema, MovieProductionsSchema
from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.model import ArrayMovie, ArrayPerson
from database.model.movie.cast import CastModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.movie_production import MovieProductionModel
from database.model.movie.production import ProductionModel



# pobieranie danych o filmach
async def get_data(db, start: bool, api_key, url):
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


        # TESTOWE
        start = None
        end = 10
        # TESTOWE

        
        
        if start:
            start_id = BasicMetods.get_max_id(db, table_data)
            print(f"[DATA] MAX ID: {start_id}")

        tasks = []

        async for element in BasicMetods.read_element(table_id, db):
            id = element.id

            if start_id and start_id > id:
                continue


            # TESTOWE
            if id > end:
                print(id)
                break
            # TESTOWE


            url_data = url.format(ID=id)

            task = asyncio.create_task(BasicMetods.send_async_request(client, url_data, semaphore, params))
            tasks.append((id, task))


        for item_id, task in tasks:
            try:
                response = await task

                if response and response.status_code == 200:
                    result = response.json()

                    if action == 'movie':
                        movie_data = BasicMetods.convert_to_schema(result, MovieDetailsSchema)
                        await _clean_person_form_list(movie_data, db)
                        is_exist_movie = await _save_data(MovieModel, movie_data, db)

                        if not is_exist_movie:
                            await _update_data(db, table_data, movie_data)

                        await _save_genre_data(movie_data.genres, movie_data.id, db)
                        await _save_and_create_production_data(movie_data.production, movie_data.id, db)
                        await _save_cast_data(movie_data.cast, movie_data.id, db)
                        
                    elif action == 'person':
                        person_data = BasicMetods.convert_to_schema(result, PersonDetailsSchema)
                        await _save_data(table_data, person_data, db)

                    else:
                        print({'ERROR': 'Nie ma danych do wyszukania'})
                else:
                    status = response.status_code if response else "Brak odpowiedzi"
                    print(f"[WARNING] {item_id}: {status}")
                    
            except Exception as e:
                print(f"[ERROR] {item_id}: {e}")


# zmniejeszenie ilości aktorów/twórców kierujac sie popularnoscia
async def _clean_person_form_list(data: MovieDetailsSchema, db):
    data.cast = await _clean_array_by_id(data.cast, db, ArrayPerson)


# czszczenie listy po id z dostepnej tablicy
async def _clean_array_by_id(array, db, table):
    result = []
    for person in array:
        person_id = person.id  
        search_result = await BasicMetods.search_id(person_id, db, table)
        
        if search_result:
            result.append(person)
            
    return result


# zapis danych do bazy
async def _save_data(table, data, db):
    kwargs = (data.model_dump() if hasattr(data, "model_dump") else data.dict())
    for key in ("cast", "genres", "production"):
        kwargs.pop(key, None)

    return await BasicMetods.save_data_to_database(db, table, kwargs)


async def _save_cast_data(cast, id, db):
    for person in cast:
        row_data = {
            "id_person": person.id,
            "id_movie": id,
            "character": person.character,
            "department": person.known_for_department,
            "credit_order": person.order,
        }

        await BasicMetods.save_data_to_database(db, CastModel, row_data)

async def _save_genre_data(genres, id, db):
    await _set_data_or_delete_old_or_update(genres, id, db, MovieGenresModel, MovieGenresSchema, "id_genre")


async def _set_data_or_delete_old_or_update(data, id, db, movie_element_table, element_schema, main_column_name):
    saved_data = await BasicMetods.get_all_data_by_id(db, movie_element_table, id, "id_movie")
    origin = []
    for el in saved_data:
        new_el = element_schema(**{main_column_name: getattr(el, main_column_name), "id_movie": el.id_movie})
        origin.append(new_el)

    new_data = []
    for el in data:
        new_el = element_schema(**{main_column_name: el.id, "id_movie": id})
        new_data.append(new_el)

    add = await _check_diff_arrays(new_data, origin)
    delete = await _check_diff_arrays(origin, new_data)

    if add:
        for el in add:
            await BasicMetods.save_data_to_database(db, movie_element_table, el)

    if delete:
        for el in delete:
            await BasicMetods.delete_data(db, movie_element_table, "id_movie", main_column_name, el.id_movie, getattr(el, main_column_name))    


async def _check_diff_arrays(first, second):
    return [item for item in first if item not in second]



async def _save_and_create_production_data(production, id, db):
    add_production = ProductionSchema(id=production.id, name=production.name)
    is_exist = await BasicMetods.save_data_to_database(db, ProductionModel, add_production)

    if not is_exist:
        existing_production = await BasicMetods.check_existing(db, ProductionModel, add_production.model_dump())
        existing_production = BasicMetods.convert_to_schema(existing_production, ProductionSchema)

        if existing_production != add_production:
            await _update_data(db, ProductionModel, add_production)
    
    await _set_data_or_delete_old_or_update([add_production], id, db, MovieProductionModel, MovieProductionsSchema, "id_production")



async def _update_data(db, table, data, id_name: str = "id"):
    return await BasicMetods.update_data_in_database(db, table, data, id_data = id_name)