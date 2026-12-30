import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth/auth.service';

@Component({
  selector: 'app-verification',
  standalone: true,
  imports: [],
  styleUrl: './verification.scss',
  templateUrl: './verification.html',
})
export class VerificationComponent {
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  readonly loading = signal(false);
  readonly error = signal<string|null>(null);

  submit(code: string) {
    if (!this.auth.getVerificationId()){
      this.error.set('Brak id weryfikacji. Spróbuj ponownie się zarejestrować.');
      return;
    }

    this.loading.set(true);
    this.error.set(null);
    this.auth.verification(code).subscribe({
      next: () => {
        this.loading.set(false);
        this.router.navigate(['/']);
      },
      error: () => {
        this.loading.set(false);
        this.error.set('Nieprawidłowy kod lub błąd weryfikacji.');
      },
    });
  }
}
