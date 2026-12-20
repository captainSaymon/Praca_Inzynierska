from sqlalchemy.orm import Session
from sqlalchemy import select, func

from database.model.user.rating import RatingModel



def count_rates(id_movie: int, db: Session):
    result = db.execute(select(func.count()).select_from(RatingModel).where(RatingModel.id_movie == id_movie)).scalar_one()
    return {"moive_rates_amount": result}