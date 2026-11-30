from datetime import date
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Item(BaseModel):
    id: int
    name: str


class CastMemberItem(BaseModel):
    id: int
    name: str
    role_type: Optional[str] = None
    character: Optional[str] = None
    known_for_department: Optional[str] = None
    job: Optional[str] = None
    order: Optional[int] = Field(default=None, alias="credit_order")

    model_config = ConfigDict(populate_by_name=True)


class MovieDetailsSchema(BaseModel):
    adult: bool
    budget: Optional[int] = 0
    id: int
    origin_country: List[str] = Field(default_factory=list)
    original_title: Optional[str] = None
    overview: Optional[str] = None
    popularity: float
    poster_path: Optional[str] = None
    release_date: Optional[date] = None
    revenue: Optional[int] = None
    runtime: Optional[int] = None
    status: Optional[str] = None
    title: str
    vote_average: Optional[float] = None
    vote_count: Optional[int] = None
    moviecheck_sum: Optional[float] = None
    moviecheck_count: Optional[int] = None

    genres: List[Item] = Field(default_factory=list)
    cast: List[CastMemberItem] = Field(default_factory=list)
    production: Optional[Item] = None



    model_config = ConfigDict(populate_by_name=True)

    @model_validator(mode="before")
    @classmethod
    def extract_first_production(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        raw_companies = data.get("production_companies")
        if isinstance(raw_companies, list):
            first = next((item for item in raw_companies if isinstance(item, dict)), None)
            data = {
                **data,
                "production": (
                    {"id": first["id"], "name": first["name"]}
                    if first and "id" in first and "name" in first
                    else None
                ),
            }
        elif isinstance(data.get("production"), dict):
            single = data["production"]
            data = {
                **data,
                "production": (
                    {"id": single["id"], "name": single["name"]}
                    if "id" in single and "name" in single
                    else None
                ),
            }

        return data

    @model_validator(mode="before")
    @classmethod
    def merge_cast_and_crew(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        source = data.get("credits") if isinstance(data.get("credits"), dict) else data
        raw_cast = source.get("cast")
        raw_crew = source.get("crew")

        if isinstance(raw_cast, list) and raw_crew is None:
            return data

        merged: List[dict] = []

        if isinstance(raw_cast, list):
            for member in raw_cast:
                if isinstance(member, dict):
                    merged.append({**member, "role_type": member.get("role_type", "cast")})

        if isinstance(raw_crew, list):
            for member in raw_crew:
                if isinstance(member, dict):
                    merged.append({**member, "role_type": member.get("role_type", "crew")})

        if merged or "cast" in source or "crew" in source:
            data = {**data, "cast": merged}

        return data