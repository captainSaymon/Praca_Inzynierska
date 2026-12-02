import asyncio
import httpx
from sqlalchemy import select

from database.model.movie.image import ImageModel
from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from functions.basic import save_data_to_database
from functions.download.basic import send_async_request


async def get_images(db, url_download_image: str, table: str = 'both'):
    number_limits: int = 30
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

    async with httpx.AsyncClient(limits=limits, timeout=10.0) as client:
        semaphore = asyncio.Semaphore(number_limits)

        for table, column, type_data in sources:
            last_id = _get_max_id_where_value(db, "type_data", type_data)
            print(f"[LAST ID]: {last_id}")
            rows = _get_id_and_path(db, table, column)
            tasks = []

            for row in rows:
                item_id = row["id"]
                if last_id is None or item_id > last_id:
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


def _get_id_and_path(db, table, column: str):
    id_col = getattr(table, "id")
    target_col = getattr(table, column)
    stmt = select(id_col, target_col)
    return db.execute(stmt).mappings().all()


def _get_max_id_where_value(db, column: str, value):
    table = ImageModel
    id_col = getattr(table, "id")
    target_col = getattr(table, column)
    stmt = (
        select(id_col)
        .where(target_col == value)
        .order_by(id_col.desc())
        .limit(1)
    )
    return db.execute(stmt).scalar()


async def _fetch_and_save_image(item_id: int, path: str, image_url: str, type_data: str, db, client: httpx.AsyncClient, semaphore: asyncio.Semaphore):
    response = await send_async_request(client, image_url, semaphore, params=None)

    if not response or response.status_code != 200:
        status = response.status_code if response else "Brak odpowiedzi"
        print(f"[WARNING] {type_data} {item_id} ({path}): {status}")
        return

    row_data = {
        "id": item_id,
        "type_data": type_data,
        "image_data": response.content,
    }
    await save_data_to_database(db, ImageModel, row_data, skip_checking = True)