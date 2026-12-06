from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.cast import CastModel

from sqlalchemy import select, or_
from sqlalchemy import extract

def search_data(db, quote, limit_elements: int = 100):
    query = select(MovieModel)
    movieData = _searching_movie(query, quote, MovieModel, CastModel, db, limit_elements)

    query = select(PersonModel)
    personData = _searching_person(query, quote, PersonModel, CastModel, db, limit_elements)

    return {"movie": movieData, "person": personData}


def _searching_movie(query, quote, table, cast_model, db, limit_elements):
    search_in_db = f"%{quote.strip()}%"

    conditions = [table.title.ilike(search_in_db), table.original_title.ilike(search_in_db), cast_model.character.ilike(search_in_db)]

    if quote.isdigit():
        conditions.append(extract("year", table.release_date) == int(quote))

    result = (query.join(cast_model, table.id == cast_model.id_movie).where(or_(*conditions)).distinct().order_by(table.popularity.desc()).limit(limit_elements))
    return db.scalars(result).all()


def _searching_person(query, quote, table, cast_model, db, limit_elements):
    search_in_db = f"%{quote.strip()}%"

    conditions = [table.name.ilike(search_in_db), cast_model.character.ilike(search_in_db)]
    
    if quote.isdigit():
        conditions.append(extract('year', table.birthday) == int(quote))

    result = (query.join(cast_model, table.id == cast_model.id_person).where(or_(*conditions)).distinct().order_by(table.popularity.desc()).limit(limit_elements))
    return db.scalars(result).all()