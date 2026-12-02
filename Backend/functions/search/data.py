from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel

from sqlalchemy import select, or_
from sqlalchemy import extract

def search_data(db, quote, page, number_per_page):
    table = MovieModel
    query = select(table)
    movieData = _searching_movie(query, quote, table, db, page, number_per_page)

    table = PersonModel
    query = select(table)
    personData = _searching_person(query, quote, table, db, page, number_per_page)

    return {"movie": movieData, "person": personData}


def _searching_movie(query, quote, table, db, page, number_per_page):
    skip = page * number_per_page
    search_in_db = f"%{quote.strip()}%"

    conditions = [table.title.ilike(search_in_db), table.original_title.ilike(search_in_db)]

    if quote.isdigit():
        conditions.append(extract('year', table.release_date) == int(quote))

    result = query.where(or_(*conditions)).order_by(table.popularity.desc()).offset(skip).limit(number_per_page)
    return db.scalars(result).all()


def _searching_person(query, quote, table, db, page, number_per_page):
    skip = page * number_per_page
    search_in_db = f"%{quote.strip()}%"

    conditions = [table.name.ilike(search_in_db)]
    
    if quote.isdigit():
        conditions.append(extract('year', table.birthday) == int(quote))

    result = query.where(or_(*conditions)).order_by(table.popularity.desc()).offset(skip).limit(number_per_page)
    return db.scalars(result).all()
