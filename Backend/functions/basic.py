import requests
import base64
import asyncio
import httpx

from datetime import datetime
from sqlalchemy import func, select, inspect, delete
from sqlalchemy.exc import DataError, IntegrityError



class BasicMetods:

    # Pobranie obecnej daty
    @staticmethod
    def current_date():
        return datetime.now().strftime("%m_%d_%Y")



    # Wysłanie zapytania z możliwymi parametrami
    @staticmethod
    def send_request(url, timeOut=100, params=None):
        response = requests.get(url, timeout=timeOut, params=params)

        # kodowanie na polskie znaki
        response.encoding = 'utf-8'
        return response



    # Wysłanie zapytania z kluczem API
    @classmethod
    def send_request_with_key(self, url, key, params: dict | None = None):
        params = dict(params) if params else {}
        params["api_key"] = key
        return self.send_request(url, params=params)



    # Pobieranie najwiekszego id z bazy danych
    @staticmethod
    def get_max_id(db, table):
        max_id = db.query(func.max(table.id)).scalar()
        if max_id:
            return max_id
        return None



    # Sprawdzanie czy istnieje w bazie
    @classmethod
    async def check_existing(self, db, table, data, second_key: str | None = None, second_key_column: str | None = None):
        if data.get("id") and second_key and second_key_column:
            return await self.search_id(data.get("id"), db, table, second_key=second_key, second_key_column=second_key_column)
        
        if hasattr(table, "id") and data.get("id") is not None:
            return await self.search_id(data.get("id"), db, table)

        pk_columns = [col.key for col in inspect(table).primary_key]
        
        if pk_columns and all(data.get(col) is not None for col in pk_columns):
            filters = {col: data[col] for col in pk_columns}
            return db.query(table).filter_by(**filters).first()

        return False



    # Zapis danych do bazy danych
    @classmethod
    async def save_data_to_database(self, db, table, data, skip_checking: bool = True, second_key: str | None = None, second_key_column: str | None = None):
        data_dict = (data.model_dump() if hasattr(data, "model_dump") else dict(data))

        try:
            if await self.check_existing(db, table, data_dict, second_key, second_key_column) and not skip_checking:
                return False
            
            new_element = table(**data_dict)

            db.add(new_element)
            db.commit()
            return True
        
        except DataError as e:
            db.rollback() 
            print(f"[ERROR]: {e}")
            return False

        except IntegrityError as e:
            db.rollback() 
            print(f"[ERROR]: {e}")
            return False
        



    # Aktualizacja danych
    @classmethod
    async def update_data_in_database(self, db, table, data, id_data: str = "id", second_key: str | None = None, second_key_column: str | None = None):
        record_id = data.get(id_data) if isinstance(data, dict) else getattr(data, id_data, None)

        if record_id is None:
            return False

        if hasattr(data, "model_dump"):
            glossary_data = data.model_dump(exclude_unset=True, exclude_none=True)

        else:
            raw_data = dict(data)
            glossary_data = {key: value for key, value in raw_data.items() if value is not None}
        
        glossary_data.pop(id_data, None)
        glossary_data.pop("moviecheck_sum", None)
        glossary_data.pop("moviecheck_count", None)
        
        if not glossary_data:
            return False

        try:
            existing = await self.search_id(record_id, db, table, second_key, second_key_column)
            if not existing:
                return False

            if "image_data" in glossary_data and glossary_data["image_data"] is not None:
                if not isinstance(glossary_data["image_data"], bytes):
                    return False
                
                current_image_bytes = getattr(existing, "image_data", None)
                if current_image_bytes is not None and current_image_bytes == glossary_data["image_data"]:
                    return False

            for key, value in glossary_data.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)

            db.commit()
            db.refresh(existing)
            return True

        except DataError as e:
            db.rollback()
            print(f"[ERROR UPDATE]: {e}")
            return False



    # Pobranie wsyztskich wartosci po danym id z tabeli
    @classmethod
    async def get_all_data_by_id(self, db, table, id, column):
        col = await self._refract_colmn_to_obj(table, column)

        data = db.execute(select(table).filter(col == id))
        return data.scalars().all()



    # usuniecie danych z tabeli
    @classmethod
    async def delete_data(self, db, table, first_column, other_column, first_id, other_id):
        first_col = await self._refract_colmn_to_obj(table, first_column)
        other_col = await self._refract_colmn_to_obj(table, other_column)

        data = db.execute(delete(table).where(first_col == first_id, other_col == other_id))
        db.commit()
        return data.rowcount



    # zmiana z str na obiekt kolumny modelu
    @staticmethod
    async def _refract_colmn_to_obj(table, column):
        return getattr(table, column) if isinstance(column, str) else column



    # szukanie w tabli po id
    @classmethod
    async def search_id(self, id, db, table, second_key: str | None = None, second_key_column: str | None = None):
        filters = [table.id == id]

        if second_key is not None and second_key_column:
            column = await self._refract_colmn_to_obj(table, second_key_column)
            if column is not None:
                filters.append(column == second_key)

        result = db.execute(select(table).filter(*filters))
        return result.scalars().first()
            


    # Odczyt tylko jednego elementu pokolej z listy
    @staticmethod
    async def read_element(table, db, sort_by_value = None):
        if sort_by_value:
            value = table.id
        else:
            value = sort_by_value
            
        try:
            data = db.execute(select(table).order_by(value)).scalars().all()
            for el in data:
                yield el

        finally:
            db.close()



    # zmiana na base64
    @staticmethod
    def change_to_base64(data):
        raw_bytes: bytes | None = bytes(data) if data is not None else None
        image_base64: str | None = (base64.b64encode(raw_bytes).decode("ascii") if raw_bytes else None)
        return image_base64



    # konwersja
    @staticmethod
    def convert_to_schema(data, schema):
        return schema.model_validate(data, from_attributes=True)



    # Wysłanie zapytania z kluczem API async
    @staticmethod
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