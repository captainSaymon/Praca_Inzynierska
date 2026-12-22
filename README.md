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


## Swagger
FastAPI automatycznie generuje dokumentacje na podstawie wszystkich zapytań w stworzonym API. Spis ten można znaleźć po poprawnym uruchomieniu Backendu pod tym adresem:
~~~
http://localhost:8000/docs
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



## Scenariusze testowe


### Rejestracja
| **ID** | TC001 |
| :--- | :--- |
| **Tytuł** | Rejestracja |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. Wcześniej nie zostało utworzone konto o takich samych danych jak email i nickname |
| **Kroki testowe** | 1. Naciśnij przycisk **Rejestracja** na stronie głównej lub skorzytsanie z przycisku **Zarejestruj się** po wejściu w opcje logowania.<br>2. Wprowadź poprawne dane w polach **Email**, **Nickname**, **Hasło** oraz wprowadź **Date urodzenia**.<br>3. Naciśnij przycisk **Zarejestruj się**.
| **Oczekiwany rezultat** | Nastąpi przekierowanie do ekeranu głównego z opcją wylogowania z konta. |

### Logowanie
| **ID** | TC002 |
| :--- | :--- |
| **Tytuł** | Logowanie |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. Wcześniej powinno zostać utworozne konto |
| **Kroki testowe** | 1. Naciśnij przycisk **Logowanie** na stronie startowej albo skorzystaj z przycisku **Zaloguj się** po przejściu do rejestracji.<br>2. Wprowadź poprawne dane w polach **Nickname** i **Hasło**.<br>3. Naciśnij przycisk **Zaloguj się**.
| **Oczekiwany rezultat** | Zrobi przekierowanie do ekeranu głównego z opcją wylogowania z konta. |

### Wylogowanie
| **ID** | TC003 |
| :--- | :--- |
| **Tytuł** | Wylogowanie |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. Wcześniej powinno zostać utworozne konto |
| **Kroki testowe** | 1. Naciśnij przycisk **Wyloguj**.
| **Oczekiwany rezultat** | Powstanie przekierowanie do ekeranu głównego z opcjami rejestracji konta lub zalogowania. Token zostanie usunięty z localstorage oraz z cookies |

### Paginacja
| **ID** | TC004 |
| :--- | :--- |
| **Tytuł** | Paginacja |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | 1. Zjedź na sam dół strony. <br>2. przjedź do kolejnej strony albo do poprzedniej.
| **Oczekiwany rezultat** | Nastąpi przekierowanie do nastęnej albo poprzedniej strony. |

### Ilość elementów na strone
| **ID** | TC005 |
| :--- | :--- |
| **Tytuł** | Ilość elementów na strone |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | 1. Zjedź na sam dół strony. <br>2. Wybeirz z opcji **na strone** jedną z 3 opcji.
| **Oczekiwany rezultat** | Zostanie odświeżona strona z odpowiednią ilością elementów na strone. |

### Wyszukiwanie filmu
| **ID** | TC006 |
| :--- | :--- |
| **Tytuł** | Wyszukiwanie filmu |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | W pasku do wyszukiwania wpisz tytuł filmu.
| **Oczekiwany rezultat** | Na stronie pojawi się tytuł filmu wraz z aktorami oraz twórcami. Dodatkowo wyszuka profile o podobnej nazwie co film |

### Wyszukiwanie osób
| **ID** | TC007 |
| :--- | :--- |
| **Tytuł** | Wyszukiwanie osób |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | W pasku do wyszukiwania wpisz imie osoby albo nazwy posatci.
| **Oczekiwany rezultat** | Na stronie pojawią się tytuły powiązanych filmów z osobą. |

### Wyszukiwanie produkcji
| **ID** | TC008 |
| :--- | :--- |
| **Tytuł** | Wyszukiwanie produkcji |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | W pasku do wyszukiwania wpisz nazwe produkcji.
| **Oczekiwany rezultat** | Na stronie pojawią się tytuły filmów i osób powiązanych z danych produkcją. |

### Wyszukiwanie gatunku
| **ID** | TC009 |
| :--- | :--- |
| **Tytuł** | Wyszukiwanie gatunku |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | W pasku do wyszukiwania wpisz nazwe gatunku.
| **Oczekiwany rezultat** | Na stronie pojawią się tytuły filmów powiązanych z gatunkiem. |

### Wyszukiwanie profili
| **ID** | TC010 |
| :--- | :--- |
| **Tytuł** | Wyszukiwanie profili |
| **Warunki początkowe** | Uruchomiony jest backend oraz forntend. |
| **Kroki testowe** | W pasku do wyszukiwania wpisz nazwe profilu.
| **Oczekiwany rezultat** | Na stronie pojawią się nazwy profili pasującymi do wyszukanej frazy. |