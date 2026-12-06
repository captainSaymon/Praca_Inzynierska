from database.model.movie.movie import MovieModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.cast import CastModel
from database.model.movie.movie_production import MovieProductionModel
from database.model.movie.person import PersonModel
from database.model.movie.production import ProductionModel
from database.model.movie.genre import GenreModel
from database.model.movie.image import ImageModel
from functions.basic import change_to_base64

from sqlalchemy import select

    
def movie_data(db, id: int):
    movie = _get_first_data(db, id, MovieModel)
    production = _get_first_data(db, id, MovieProductionModel, "id_movie")
    genres = _get_all_data(db, id, MovieGenresModel, "id_movie")
    cast = _get_all_data(db, id, CastModel, "id_movie")

    if not movie:
        return None

    production_result = _get_first_data(db, production.id_production, ProductionModel)
    production_name = production_result.name

    genres_result = []
    for genre in genres:
        result = _get_first_data(db, genre.id_genre, GenreModel)
        if not result:
            continue
        
        genres_result.append(result.name)

    cast_result = []
    for person in cast:
        result = _get_first_data(db, person.id_person, PersonModel)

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



def movie_image(db, id: int):
    movie = _get_first_data(db, id, ImageModel, type=True)
    if not movie:
        return None
    
    glossary: dict = {"image": change_to_base64(movie.image_data)}
    return glossary


def _get_first_data(db, value: int, table, column: str = "id", type: bool = False):
    col = getattr(table, column)
    if not type:
        return db.scalars(select(table).where(col == value)).first()
    else:
        return db.scalars(select(table).where(col == value, table.type_data == 'movie')).first()


def _get_all_data(db, value: int, table, column: str = "id"):
    col = getattr(table, column)
    return db.scalars(select(table).where(col == value)).all()