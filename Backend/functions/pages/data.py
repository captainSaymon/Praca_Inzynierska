from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.cast import CastModel

from sqlalchemy import select, func, or_
from sqlalchemy import extract



def movie_pages(db, page, number_per_page, genre: str | None = None, decade: int | None = None, year: int | None = None, new: bool | None = False):
    pages_result = []
    skip = page * number_per_page
    table = MovieModel

    query = select(table)

    # sortowanie po gatunku 
    if genre:
        query = query.where(table.genres.any(genre))

    # sortowanie po dekadzie
    if decade:
        decade_end = decade + (10 - decade%10)
        query = query.where(extract('year', table.release_date).between(decade, decade_end))

    # sortowanie po roku
    if year:
        query = query.where(extract('year', table.release_date) == year)

    if new:
        query = query.order_by(table.release_date.desc())

    pages_result = db.scalars(query.order_by(table.popularity.desc()).offset(skip).limit(number_per_page)).all()

    return pages_result



def page_data(db, id: int, table):
    return db.scalars(select(table).where(table.id == id)).first()


def movie_page_data(db, id: int):
    return page_data(db, id, MovieModel)

    
def person_page_data(db, id: int):
    person = page_data(db, id, PersonModel)
    known_for_data = person_in_movies(db, id)
    known_for_movies = []

    for el in known_for_data:
        movie = saerch_movie_by_id(db, el.id_movie)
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


def person_in_movies(db, id: int):
    result = select(CastModel).where(CastModel.id_person == id)
    return db.execute(result).scalars().all()

def saerch_movie_by_id(db, id: int):
    result = select(MovieModel).where(MovieModel.id == id)
    return db.execute(result).scalars().first()