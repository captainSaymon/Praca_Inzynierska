from pydantic import BaseModel


class RefreshTokenRequest(BaseModel):
  refresh_token: str
  token_type: str = "bearer"

class TokenResponse(BaseModel):
  access_token: str
  token_type: str = "bearer"

class TokenData(BaseModel):
  token: str