export interface LoginRequest {
  nickname: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type?: string;
}

export interface RegisterRequest {
  email: string
  nickname: string;
  password: string;
  birthday: Date;
}

export interface RegisterResponse {
  access_token: string;
  token_type?: string;
}