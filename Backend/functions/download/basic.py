from functions.basic import BasicMetods

from schema.movie.movie import MovieDetailsSchema
from database.model.movie.model import ArrayPerson




class BasicDownlaodFunctions:

    # zapis danych do bazy
    @staticmethod
    async def save_data(table, data, db):
        kwargs = (data.model_dump() if hasattr(data, "model_dump") else data.dict())
        for key in ("cast", "genres", "production"):
            kwargs.pop(key, None)

        return await BasicMetods.save_data_to_database(db, table, kwargs)


    # aktualizacja danych
    @staticmethod
    async def update_data(db, table, data, id_name: str = "id", second_key: str | None = None, second_key_column: str | None = None):
        return await BasicMetods.update_data_in_database(db, table, data, id_data = id_name, second_key = second_key, second_key_column = second_key_column)


    # zapis nowych danych, usuwanie danych ktorych w nowych nie ma oraz aktualziacja zmian danych
    @classmethod
    async def set_data_or_delete_old_or_update(self, data, id, db, movie_element_table, element_schema, main_column_name, extra_fields: dict | None = None):
        saved_data = await BasicMetods.get_all_data_by_id(db, movie_element_table, id, "id_movie")
        origin = []
        extra_fields = extra_fields or {}

        for el in saved_data:
            new_el = {main_column_name: getattr(el, main_column_name), "id_movie": el.id_movie}
            new_el = await self._add_extra_fields(extra_fields, el, new_el)

            origin.append(element_schema(**new_el))

        new_data = []
        for el in data:
            new_el = {main_column_name: el.id, "id_movie": id}
            new_el = await self._add_extra_fields(extra_fields, el, new_el)

            new_data.append(element_schema(**new_el))

        add = await self._check_diff_arrays(new_data, origin)
        delete = await self._check_diff_arrays(origin, new_data)
        print(f"ADD: {add} \nDELETE: {delete}\n")

        if delete:
            for el in delete:
                await BasicMetods.delete_data(db, movie_element_table, "id_movie", main_column_name, el.id_movie, getattr(el, main_column_name))    

        if add:
            for el in add:
                await BasicMetods.save_data_to_database(db, movie_element_table, el)

    @staticmethod
    async def _check_diff_arrays(first, second):
        return [item for item in first if item not in second]

    @staticmethod
    async def _add_extra_fields(fields, element, result):
        for field_name, value in fields.items():
            if hasattr(element, value):
                result[field_name] = getattr(element, value, None)
            else:
                result[field_name] = getattr(element, field_name, None)
        return result



    # zmniejeszenie ilości aktorów/twórców kierujac sie popularnoscia
    @classmethod
    async def clean_person_form_list(self, data: MovieDetailsSchema, db):
        data.cast = await self.clean_array_by_id(data.cast, db, ArrayPerson)


    # czszczenie listy po id z dostepnej tablicy
    @staticmethod
    async def clean_array_by_id(array, db, table):
        result = []
        for person in array:
            person_id = person.id  
            search_result = await BasicMetods.search_id(person_id, db, table)
            
            if search_result:
                result.append(person)
                
        return result