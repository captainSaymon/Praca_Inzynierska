export interface LoginRequest {
  nickname: string;
  password: string;
}

export interface LoginResponse {
  id: number;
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
  verification_id: string;
}

export interface VerificationRequest {
  code: number;
  verification_id: string;
}

export interface VerificationResponse {
  id: number;
  access_token: string;
  token_type?: string;
}