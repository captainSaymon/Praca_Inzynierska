from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.cast import CastModel
from database.model.movie.genre import GenreModel
from database.model.movie.movie_genres import MovieGenresModel
from database.model.movie.production import ProductionModel
from database.model.movie.movie_production import MovieProductionModel
from database.model.user.users import UsersModel

from sqlalchemy import exists, extract, or_, select



def search_data(db, quote, limit_elements: int = 100):
    query = select(MovieModel)
    movieData = _searching_movie(query, quote, db, limit_elements)

    query = select(PersonModel)
    personData = _searching_person(query, quote, db, limit_elements)

    query = select(UsersModel)
    usersData = _searching_user(query, quote, db, limit_elements)

    return {"movie": movieData, "person": personData, "user": usersData}


def _searching_movie(query, quote, db, limit_elements):
    table, cast_model, genres_model, movie_genre_model, production_model, movie_production_model, person_model = MovieModel, CastModel, GenreModel, MovieGenresModel, ProductionModel, MovieProductionModel, PersonModel
    search_in_db = f"%{quote.strip()}%"

    # wyszukiwanie nazwy
    title = or_(table.title.ilike(search_in_db), table.original_title.ilike(search_in_db))

    # wyszkiwanie po nazwie postaci filmów
    character = exists(select(1).where(cast_model.id_movie == table.id, cast_model.character.ilike(search_in_db)))

    # wyszukana osoba dosatje pakiet powiazanych filmow
    person = exists(select(1).select_from(cast_model).join(person_model, cast_model.id_person == person_model.id).where(cast_model.id_movie == table.id, person_model.name.ilike(search_in_db)))

    # wyszikwianie po gatunku
    genre = exists(select(1).select_from(movie_genre_model).join(genres_model, movie_genre_model.id_genre == genres_model.id).where(movie_genre_model.id_movie == table.id, genres_model.name.ilike(search_in_db)))

    # wyszkiwanie po produkcji
    production = exists(select(1).select_from(movie_production_model).join(production_model, movie_production_model.id_production == production_model.id).where(movie_production_model.id_movie == table.id, production_model.name.ilike(search_in_db)))



    conditions = [title, character, person, genre, production]

    if quote.isdigit():
        conditions.append(extract("year", table.release_date) == int(quote))

    result = (query.where(or_(*conditions)).order_by(table.popularity.desc()).limit(limit_elements))
    return db.scalars(result).all()


def _searching_person(query, quote, db, limit_elements):
    table, cast_model, movie_model = PersonModel, CastModel, MovieModel
    search_in_db = f"%{quote.strip()}%"

    # wyszukiwanie po imieniu i nazwisku
    person = table.name.ilike(search_in_db)

    # wyszukiwanie po posatci z filmu
    character = cast_model.character.ilike(search_in_db)

    # wyszukana film dosatje pakiet osób
    cast = exists(select(1).select_from(cast_model).join(movie_model, cast_model.id_movie == movie_model.id).where(cast_model.id_person == table.id,movie_model.title.ilike(search_in_db)))

    conditions = [person, character, cast]

    if quote.isdigit():
        conditions.append(extract('year', table.birthday) == int(quote))

    result = (query.join(cast_model, table.id == cast_model.id_person).where(or_(*conditions)).distinct().order_by(table.popularity.desc()).limit(limit_elements))
    return db.scalars(result).all()


def _searching_user(query, quote, db, limit_elements):
    table = UsersModel
    search_in_db = f"%{quote.strip()}%"

    conditions = [table.name.ilike(search_in_db), table.nickname.ilike(search_in_db)]

    result = (query.where(or_(*conditions)).distinct().order_by(table.nickname.desc()).limit(limit_elements))
    return db.scalars(result).all()