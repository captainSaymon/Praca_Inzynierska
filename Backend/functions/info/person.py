from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.image import ImageModel
from database.model.movie.cast import CastModel
from functions.basic import change_to_base64

from sqlalchemy import select

    
def person_data(db, id: int):
    person = _get_data(db, id, PersonModel)
    known_for_data = _person_in_movies(db, id)
    known_for_movies = []

    for el in known_for_data:
        movie = _saerch_movie_by_id(db, el.id_movie)
        if not movie:
            continue

        known_for_movies.append({
            "character": el.character,
            "credit_order": el.credit_order,
            "department": el.department,
            "title": movie.title,
            "release_date": movie.release_date,
        })

    glossary = {k: v for k, v in person.__dict__.items() if not k.startswith("_")}
    glossary["known_for"] = known_for_movies
    
    return glossary

def person_image(db, id: int):
    image = _get_data(db, id, ImageModel, type=True)
    if not image:
        return None
    
    glossary: dict = {"image": change_to_base64(image.image_data)}
    return glossary


def _get_data(db, id: int, table, type: bool = False):
    if not type:
        return db.scalars(select(table).where(table.id == id)).first()
    else:
        return db.scalars(select(table).where(table.id == id, table.type_data == 'person')).first()

def _person_in_movies(db, id: int):
    result = select(CastModel).where(CastModel.id_person == id)
    return db.execute(result).scalars().all()

def _saerch_movie_by_id(db, id: int):
    result = select(MovieModel).where(MovieModel.id == id)
    return db.execute(result).scalars().first()