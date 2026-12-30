import { inject, Injectable, PLATFORM_ID, signal } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../env/env';
import { LoginRequest, LoginResponse, RegisterRequest, RegisterResponse, VerificationRequest, VerificationResponse } from '../../model/auth/auth.model';



const ACCESS_TOKEN = 'access_token';
const VERIFICATION_ID = 'verification_id';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly platformId = inject(PLATFORM_ID);
  private readonly isBrowser = isPlatformBrowser(this.platformId);
  private readonly authUrl = `${environment.url}/user`;

  readonly isAuthenticated = signal<boolean>(this.hasStoredToken());

  login(credentials: LoginRequest): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${this.authUrl}/login`, credentials).pipe(
      tap((response) => {
        if (response.access_token && this.isBrowser) {
            localStorage.setItem(ACCESS_TOKEN, response.access_token);
            this.isAuthenticated.set(true);
        }
      })
    );
  }

  register(paylaod: RegisterRequest): Observable<RegisterResponse> {
    return this.http.post<RegisterResponse>(`${this.authUrl}/register`, paylaod).pipe(
      tap((response) => {
        if (response.verification_id && this.isBrowser) {
          localStorage.setItem(VERIFICATION_ID, response.verification_id);        }
      })
    );
  }

  verification(code: string): Observable<VerificationResponse> {
    const id = this.getVerificationId();
    if (!id) {
      throw new Error('Brak id weryfikacji')
    }

    const data: VerificationRequest = {code: code, id: id};
    return this.http.post<VerificationResponse>(`${this.authUrl}/verification/account`, data).pipe(
      tap((response) => {
        this.clearVerificationId();
        if (response.access_token && this.isBrowser) {
            localStorage.setItem(ACCESS_TOKEN, response.access_token);
            this.isAuthenticated.set(true);
        }
      })
    );
  }


  getVerificationId() {
    if (!this.isBrowser)
      return null;
    return localStorage.getItem(VERIFICATION_ID);
  }

  clearVerificationId() {
    if (!this.isBrowser)
      return;
    localStorage.removeItem(VERIFICATION_ID);
  }

  logOut() {
    if (this.isBrowser) {
      localStorage.removeItem(ACCESS_TOKEN);
    }
    this.isAuthenticated.set(false);
  }

  getToken() {
    if (!this.isBrowser) {
      return null;
    }
    return localStorage.getItem(ACCESS_TOKEN);
  }

  private hasStoredToken() {
    return Boolean(this.getToken());
  }
}