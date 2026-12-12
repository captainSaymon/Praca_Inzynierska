import asyncio
import httpx
from sqlalchemy import select

from database.model.movie.image import ImageModel
from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from functions.basic import BasicMetods
from functions.download.basic import BasicDownlaodFunctions
from schema.movie.image import ImageSchema



async def get_images(db, url_download_image: str, table: str = 'both', skip: int = 0):
    number_limits: int = 10
    limits = httpx.Limits(max_keepalive_connections=number_limits, max_connections=100)
    person = (PersonModel, "profile_path", "person")
    movie = (MovieModel, "poster_path", "movie")

    match table:
        case 'person':
            sources = [person]
        case 'movie':
            sources = [movie]
        case 'both': 
            sources = [person, movie]
        case _:
            return None

    async with httpx.AsyncClient(limits=limits, timeout=60.0) as client:
        semaphore = asyncio.Semaphore(number_limits)

        for table, column, type_data in sources:

            rows = _get_id_and_path(db, table, column, skip = skip)
            tasks = []

            for row in rows:
                item_id = row["id"]
                print(item_id, end=' ')
                
                path = row[column]
                if not path:
                    continue

                image_url = f"{url_download_image}{path}"
                task = asyncio.create_task(_fetch_and_save_image(item_id=item_id, path=path, image_url=image_url, type_data=type_data, db=db, client=client, semaphore=semaphore ))
                tasks.append((item_id, task))
                    

            for item_id, task in tasks:
                try:
                    await task
                except Exception as e:
                    print(f"[ERROR] {item_id}: {e}")


def _get_id_and_path(db, table, column: str, skip: int):
    id_col = getattr(table, "id")
    target_col = getattr(table, column)
    stmt = select(id_col, target_col).order_by("id").offset(skip)
    return db.execute(stmt).mappings().all()


async def _fetch_and_save_image(item_id: int, path: str, image_url: str, type_data: str, db, client: httpx.AsyncClient, semaphore: asyncio.Semaphore):
    response = await BasicMetods.send_async_request(client, image_url, semaphore, params=None)

    if not response or response.status_code != 200:
        status = response.status_code if response else "Brak odpowiedzi"
        print(f"[WARNING] {type_data} {item_id} ({path}): {status}")
        return

    image = ImageSchema(id=item_id, type_data=type_data, image_data=response.content)
    is_exist_image = await BasicMetods.save_data_to_database(db, ImageModel, image, second_key = type_data, second_key_column = "type_data", skip_checking=False)

    if not is_exist_image:
        await BasicDownlaodFunctions.update_data(db, ImageModel, image, second_key = type_data, second_key_column = "type_data")