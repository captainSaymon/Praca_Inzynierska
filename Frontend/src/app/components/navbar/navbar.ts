import { Component, inject } from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { SearchService } from '../../services/search/search.service';
import { AuthService } from '../../services/auth/auth.service';


@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './navbar.html',
  styleUrl: './navbar.scss',
})
export class NavbarComponent {
  readonly searchService = inject(SearchService);
  readonly searchControl = new FormControl('', { nonNullable: true });
  readonly authService = inject(AuthService);

  constructor() {
    this.searchControl.valueChanges.subscribe((value) => {
      this.searchService.setQuery(value);
    });
  }

  logout(): void {
    this.clearSearch();
    this.authService.logOut();
  }

  clearSearch() {
    this.searchControl.setValue('');
  }
}