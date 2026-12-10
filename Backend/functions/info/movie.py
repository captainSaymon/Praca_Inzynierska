from database.model.movie.movie import MovieModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.cast import CastModel
from database.model.movie.movie_production import MovieProductionModel
from database.model.movie.person import PersonModel
from database.model.movie.production import ProductionModel
from database.model.movie.genre import GenreModel
from database.model.movie.image import ImageModel

from sqlalchemy.orm import Session
from sqlalchemy import select


class Movie:
    def __init__(self, db: Session, id: int):
        self.db = db
        self.id = id

    def data(self):
        movie = self._get_first_data(value=self.id, table=MovieModel)
        production = self._get_first_data(value=self.id, table=MovieProductionModel, column="id_movie")
        genres = self._get_all_data(value=self.id, table=MovieGenresModel, column="id_movie")
        cast = self._get_all_data(value=self.id, table=CastModel, column="id_movie")

        if not movie:
            return None

        production_result = self._get_first_data(value=production.id_production, table=ProductionModel)
        production_name = production_result.name

        genres_result = []
        for genre in genres:
            result = self._get_first_data(value=genre.id_genre, table=GenreModel)
            if not result:
                continue
            
            genres_result.append(result.name)

        cast_result = []
        for person in cast:
            result = self._get_first_data(value=person.id_person, table=PersonModel)

            if not result:
                continue

            current = {
                "character": person.character,
                "name": result.name,
                "department": person.department,
                "credit_order": person.credit_order
            }
            cast_result.append(current)


        movie.production = production_name
        movie.genres = genres_result
        movie.cast = cast_result

        return movie



    def image(self):
        movie = self._get_first_data(value=self.id, table=ImageModel, type=True)
        if not movie:
            return None
        
        return movie.image_data


    def _get_first_data(self, value: int, table, column: str = "id", type: bool = False):
        col = getattr(table, column)
        if not type:
            return self.db.scalars(select(table).where(col == value)).first()
        else:
            return self.db.scalars(select(table).where(col == value, table.type_data == 'movie')).first()


    def _get_all_data(self, value: int, table, column: str = "id"):
        col = getattr(table, column)
        return self.db.scalars(select(table).where(col == value)).all()