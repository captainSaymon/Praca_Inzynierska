from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from schema.movie.rating import RatingCreateDetailsSchema
from database.model.user.rating import RatingModel


class Rating:
    def __init__(self, db: Session, id_user: int, id_movie: int | None = None, data: RatingCreateDetailsSchema | None = None):
        self.db = db
        self.id_user = id_user
        self.data = data

        if data:
            self.id_movie = data.id_movie
        else:
            self.id_movie = id_movie

    def create(self):
        if not (1 <= self.data.rate <= 10):
            raise HTTPException(status_code=422, detail="Ocena musi mieścić się w przedziale od 1 do 10")

        self._exsist()

        # tworzenie oceny
        new_rating = RatingModel(id_user=self.id_user, id_movie=self.data.id_movie, rate=self.data.rate)

        try:
            self.db.add(new_rating)
            self.db.commit()
            self.db.refresh(new_rating)

        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=404, detail="Nie znaleziono wskazanego filmu/uzytkownika")
        
        return new_rating


    def search(self):
        # sprawdzanie czy dane dwa id sa w bazie
        return self.db.get(RatingModel, (self.id_user, self.id_movie))

    def _not_exsist(self):
        if self.search():
            raise HTTPException(status_code=404, detail="Nie ma takiej oceny")

    def _exsist(self):
        if self.search():
            raise HTTPException(status_code=409, detail="Taka ocena istnieje")

    def search_all(self):
        # sprawdzanie czy nazwa uzytkwonika jest w bazie
        rates = self.db.execute(select(RatingModel).where((RatingModel.id_user == self.id_user))).scalars().all()

        if not rates:
            raise HTTPException(status_code=404, detail="Użytkownik nie posaida żadnych ocen")

        return rates