from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select, func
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

    def _not_exsist(self):
        if self.search():
            raise HTTPException(status_code=404, detail="Nie ma takiej oceny")

    def _exsist(self):
        if self.search():
            raise HTTPException(status_code=409, detail="Taka ocena istnieje")

    def search_all(self, page: int = 0, number_per_page: int = 10):
        skip = page * number_per_page

        query = (select(RatingModel).where(RatingModel.id_user == self.id_user).offset(skip).limit(number_per_page))
        rates = self.db.execute(query).scalars().all()

        if not rates:
            raise HTTPException(status_code=404, detail="Użytkownik nie posaida żadnych ocen")

        return {"rates": rates}

    def search(self): 
        rate = self.db.execute(select(RatingModel).where(RatingModel.id_user == self.id_user, RatingModel.id_movie == self.id_movie)).scalars().first()

        if not rate:
            raise HTTPException(status_code=404, detail="Użytkownik nie posaida żadnych ocen dla danego filmu")

        return rate

    def count_rates(self):
        result = self.db.execute(select(func.count()).select_from(RatingModel).where(RatingModel.id_user == self.id_user)).scalar_one()
        
        if not result:
            raise HTTPException(status_code=404, detail="Użytkownik nie posaida żadnych ocen")

        return {"user_amount_rates": result}