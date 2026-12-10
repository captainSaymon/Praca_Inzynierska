from database.model.movie.movie import MovieModel
from database.model.movie.genre import GenreModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.production import ProductionModel
from database.model.movie.movie_production import MovieProductionModel
from functions.info.movie import Movie

from sqlalchemy import exists, extract, or_, select




def movie_pages(db, page, number_per_page, genre: str | None = None, decade: int | None = None, year: int | None = None, new: bool | None = False, production: str | None = None):
    pages_result = []
    skip = page * number_per_page
    table = MovieModel

    query = select(table.id)
    conditions = []

    # sortowanie po gatunku 
    if genre:
        search_in_db = f"%{genre.strip()}%"
        movie_genre_model = MovieGenresModel
        genres_model = GenreModel

        conditions = [ table.title.ilike(search_in_db), table.original_title.ilike(search_in_db), 
                        exists(select(1).select_from(movie_genre_model).join(genres_model, movie_genre_model.id_genre == genres_model.id)
                            .where(movie_genre_model.id_movie == table.id, genres_model.name.ilike(search_in_db))),
                     ]

    # sortowanie po produkcji
    if production:
        search_in_db = f"%{production.strip()}%"
        movie_production_model = MovieProductionModel
        production_model = ProductionModel

        conditions = [ table.title.ilike(search_in_db), table.original_title.ilike(search_in_db), 
                        exists(select(1).select_from(movie_production_model).join(production_model, movie_production_model.id_production == production_model.id)
                            .where(movie_production_model.id_movie == table.id, production_model.name.ilike(search_in_db)))
                     ]

    # sortowanie po dekadzie
    if decade:
        decade_end = decade + (10 - decade%10)
        query = query.where(extract('year', table.release_date).between(decade, decade_end))

    # sortowanie po roku
    if year:
        query = query.where(extract('year', table.release_date) == year)

    if new:
        query = query.order_by(table.release_date.desc())

    pages_result = (query.where(or_(*conditions)).order_by(table.popularity.desc()).offset(skip).limit(number_per_page))
    pages_result = db.scalars(pages_result).all()
    pages_result = _get_all_details(db, pages_result)
    return pages_result


def _get_all_details(db, movies):
    result = []

    for id in movies:
        movie = Movie(db, id)
        result.append(movie.data())

    return result 


def _page_data(db, id: int, table):
    return db.scalars(select(table).where(table.id == id)).first()


def movie_page_data(db, id: int):
    return _page_data(db, id, MovieModel)
