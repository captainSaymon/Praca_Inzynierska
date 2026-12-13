from database.model.movie.movie import MovieModel
from database.model.movie.person import PersonModel
from database.model.movie.image import ImageModel
from database.model.movie.cast import CastModel

from sqlalchemy.orm import Session
from sqlalchemy import select


class Person:
    def __init__(self, db: Session, id: int):
        self.db = db
        self.id = id
    
    def data(self):
        person = self._get_data(table=PersonModel)
        known_for_data = self._person_in_movies()
        known_for_movies = []

        for el in known_for_data:
            movie = self._saerch_movies_by_id(el.id_movie)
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

    def image(self):
        image = self._get_data(table = ImageModel, type=True)
        if not image:
            return None
        
        return image.image_data


    def _get_data(self, table, type: bool = False):
        if not type:
            return self.db.scalars(select(table).where(table.id == self.id)).first()
        else:
            return self.db.scalars(select(table).where(table.id == self.id, table.type_data == 'person')).first()

    def _person_in_movies(self):
        result = select(CastModel).where(CastModel.id_person == self.id)
        return self.db.execute(result).scalars().all()

    def _saerch_movies_by_id(self, target_id: int):
        result = select(MovieModel).where(MovieModel.id == target_id)
        return self.db.execute(result).scalars().first()