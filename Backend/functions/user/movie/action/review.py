from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException

from schema.user.review import ReviewCreateDetailsSchema, ReviewEditDetailsSchema
from database.model.user.review import ReviewModel


class Review:
    def __init__(self, db: Session, id_user: int, id_movie: int | None = None, data: ReviewCreateDetailsSchema | None = None, edit_data: ReviewEditDetailsSchema | None = None):
        self.db = db
        self.data = data
        self.id_user = id_user
        self.edit_data = edit_data

        if data:
            self.id_movie = data.id_movie
        else:
            self.id_movie = id_movie

    def create(self):
        self._exsist()

        # tworzenie recenzji
        new_review = ReviewModel(id_user=self.id_user, id_movie=self.id_movie, text_review=self.data.text_review)

        try:
            self.db.add(new_review)
            self.db.commit()
            self.db.refresh(new_review)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=404, detail="Nie znaleziono wskazanego filmu/uzytkownika")


    def search(self):
        # sprawdzanie czy dane dwa id sa w bazie
        return self.db.get(ReviewModel, (self.id_user, self.id_movie))

    def _not_exsist(self):
        if self.search():
            raise HTTPException(status_code=404, detail="Nie ma takiej recenzji")

    def _exsist(self):
        if self.search():
            raise HTTPException(status_code=409, detail="Taka recenzja istnieje")

    def search_all(self, page: int = 0, number_per_page: int = 10):
        skip = page * number_per_page
        
        # sprawdzanie czy uzytkwonika dal jakas recenzje
        query = (select(ReviewModel).where(ReviewModel.id_user == self.id_user).offset(skip).limit(number_per_page))
        reviews = self.db.execute(query).scalars().all()

        if not reviews:
            raise HTTPException(status_code=404, detail="Użytkownik nie posaida żadnych recenzji")

        return reviews


    def edit(self):
        review = self.search()

        review.text_review = self.edit_data.text_review
        self.db.commit()
        self.db.refresh(review)
        return review


    def delete(self):
        review = self.db.execute(select(ReviewModel).where(ReviewModel.id_user == self.id_user, ReviewModel.id_movie == self.id_movie)).scalars().first()

        if not review:
            raise HTTPException(status_code=404, detail="Nie istnieje taka recenzja")

        self.db.delete(review)
        self.db.commit()