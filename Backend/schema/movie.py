from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import date

# Dane o gatunkach
class GenreItem(BaseModel):
    id: int
    name: str

class ProductionItem(BaseModel):
    id: int
    logo_path: Optional[str] = None
    name: str

class CastMemberItem(BaseModel):
    id: int
    name: str
    character: Optional[str] = None
    known_for_department: Optional[str] = None
    job: Optional[str] = None
    order: Optional[int] = Field(default=None, alias="credit_order")

    model_config = ConfigDict(populate_by_name=True)

    
# Dane o filmach
class MovieDetailsSchema(BaseModel):
    adult: bool
    backdrop_path: Optional[str] = None
    budget: Optional[int] = 0
    genres: List[GenreItem] = Field(default_factory=list)
    homepage: Optional[str] = None
    id: int
    origin_country: List[str] = Field(default_factory=list)
    original_title: Optional[str] = None
    overview: Optional[str] = None
    popularity: float = None
    poster_path: Optional[str] = None
    production_companies: List[ProductionItem] = Field(default_factory=list)
    release_date: Optional[date] = None
    revenue: Optional[int] = None
    runtime: Optional[int] = None
    status: Optional[str] = None
    title: str
    vote_average: Optional[float] = None
    vote_count: Optional[int] = None
    cast: List[CastMemberItem] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)