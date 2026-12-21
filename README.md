# Praca Inżynierska
### Szymon Pietruszka
Głównym założeniem pracy jest stworzenie aplikacji webowej pozwalającej użytkownikom na przeglądanie, ocenianie i odkrywanie filmów dostosowanych do ich indywidualnych gustów.

System oferuje również możliwość dodawania recenzji oraz przeglądania opinii innych użytkowników. Dostępne są również listy w których można dodwać listy: do obejrzenia oraz ulubione filmy.

Baza danych filmów jest oparta na publicznym API serwisu TMDB. Dostarcza ono bogaty i stale aktualizowany zbiór informacji o produkcjach filmowych, w tym o najnowszych premiarach kinowych na świecie, zapewniając codzienne odświeżanie danych.

## Technologie

Projekt jest podzielony na dwa główne moduły: Frontend i Backend. Poszczególne części systemu opierają się na następujących technologiach:

* **Angular 21** - główna struktura aplikacji.
* **TypeScript 6.0** - logika biznesowa komponentów oraz komunikacja z API.
* **HTML5** - szkielet interfejsu użytkownika.
* **SCSS** - oprawa wizualna i arkusze stylów.
* **Node.js 26** - środowisko uruchomieniowe.
* **Python 3.15** - obsługa API oraz algorytm rekomendacji filmowych.
* **PostgreSQL 18.6** - relacyjny system do przechowywania i zarządzania bazą danych.

## Uruchamianie
Część systemu który zawiera interfjes użytkownika należy wykonać: 

~~~
cd .\Frontend
ng serve --open
~~~

Silnik aplikacji znajduje się w innym folderze i uruchamia się go poleceniem:

~~~
cd .\Backend
uvicorn main:app --reload
~~~

W celu uruchomienia pełnego zestawu testów należy wykonać komendy:

~~~
cd .\Backend
python -m pytest test/integration
python -m pytest test/unit
~~~

## Testy jednostkowe
Sprawdzają odizolowane fragmenty kodu takie jak pojedyncze funkcje. Zadaniem tych testów jest sprawdzenie czy dana część programu z podstawionymi danymi zwraca wyniki założone wcześniej. W projekcie testy skupiły się wyłącznie na koncie użytkownika.

- [usuwanie konta](./Backend/test/unit/user/test_delete.py) - zalogoway użytkownik ma możliwość usuwania swojego konta. Sprawdzone zostało czy konto istnieje, poprawne hasło zostało wprowadzone oraz czy profil nie posiada żadnych relacji co by przeszladzało w usunięciu konta.

- [edycja konta](./Backend/test/unit/user/test_edit.py) - użytkownik może edytować swoje dane, ale są zasady. Zmiana emailu podlega sprawdzeniu poprawności a wprowadzenie tych samych danych jak nickname czy też email muszą być unikalne.

- [dane konta](./Backend/test/unit/user/test_get_data.py) - każdy ma dostęp do publicznych danych profilów. Jedyną zasadę jaką musi spełnić ta funkcja to szukane konto musi istnieć.

- [logowanie](./Backend/test/unit/user/test_login.py) - odwiedzający strone ma możliwośc zalogowania się do platformy, jeśli zarejestrował się wcześniej. Do poprawnego przejścia potrzbne są dane hasła i nazwy profilu. W teście dodatkowo testowana jest poprawność haszowania hasła.

- [rejestracja](./Backend/test/unit/user/test_register.py) - gość strony może zarejstrować konto. Nie da się utworzyć takich samych kont. Unikalnymi wartościami są nickname oraz email. Testowane są wprowadzane dane pod względem braku duplikatów oraz poprawnej formy email.


## Testy integracyjne
Zadaniem tych testów jest sprawdzanie poprawnej współpracy połączonych ze sobą funkcji, modułów czy też warstwy aplikacji. Przeprowadzone testy obejmują konto profilowe wraz z autoryzacją tokenów. 

- [obraz profilowy](./Backend/test/integration/user/test_image.py) - profil może posiadać własne zdjecie użytkownika które może edytować oraz zmieniać, ale tylko gdy zgadza się token.

- [logowanie](./Backend/test/integration/user/test_login.py) - sprawdzana jest poprawnośc logowania oraz czy endpoint zwrócił tokeny i zapisał refresh token do ciasteczek.

- [usuwanie konta](./Backend/test/integration/user/test_other.py) - zalogowany użytkownik może usunać swoje konto. Do potwierdzenia akcji endpoint wymaga otrzymania hasła oraz poprawny token.

- [rejestracja](./Backend/test/integration/user/test_register.py) - odwiedzajacy może skorzystać z opcji założenia konta, lecz konta są unikalne pod względem nazwy oraz emailu. Sprawdzane jest także przesyłanie wymaganych danych które nie moga zweirać pustych elementów. W odpowiedzi zapytanie zwraca token oraz ciasteczka, które są weryfikowane przez test.

- [dane](./Backend/test/integration/user/test_user.py) - możliwa jest edycja danych jak i ich publiczne wyświeltanie. Sprawdzane jest poprawność tokenu, przesyłnaych id konta oraz poprawności edytowanych nowych danych.

## Swagger
FastAPI automatycznie generuje dokumentacje na podstawie wszystkich zapytań w stworzonym API. Spis ten można znaleźć po poprawnym uruchomieniu Backendu pod tym adresem:
~~~
http://localhost:8000/docs
~~~