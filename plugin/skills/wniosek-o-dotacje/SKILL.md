---
name: wniosek-o-dotacje
description: Przygotowuje szkic wniosku o dotację z pytań prawdziwego formularza naboru (get_grant z Dotacjonera). Użyj, gdy ktoś mówi „napisz wniosek”, „wypełnij wniosek o dotację”, „przygotuj opis projektu do naboru”.
---

# Szkic wniosku o dotację

Cel: klient dostaje plik ze wszystkimi polami wniosku, który przepisze albo wklei do systemu instytucji.

## Kroki

1. Wywołaj `get_grant` dla wybranego naboru. Pole `application_form` zawiera sekcje, pytania, limity znaków i załączniki. Gdy pola nie ma, powiedz, że instytucja nie publikuje formularza, i pracuj na regulaminie, który poda klient.
2. Zbierz fakty z plików projektu i z rozmowy. Potem zadaj klientowi pytania tylko o brakujące fakty, najwyżej pięć naraz.
3. Napisz odpowiedzi do pliku `wniosek-<id>.md`: nagłówek to pytanie, pod nim odpowiedź i licznik znaków względem limitu.
4. Brakujący fakt zostaw jako `[UZUPEŁNIJ: czego brakuje]`. Nie zgaduj kwoty, daty, ceny, przychodu ani uprawnienia.
5. Na końcu pliku dodaj trzy listy: pola do uzupełnienia, pola ponad limitem znaków, załączniki do przygotowania.
6. Sprawdź spójność: ta sama kwota, ten sam termin i ta sama nazwa projektu w każdym polu.

## Zasady

- Nie składaj wniosku, nie podpisuj go i nie zakładaj kont. Robi to klient w systemie instytucji.
- Nie wpisuj numeru PESEL, numeru konta ani haseł. Zostaw `[UZUPEŁNIJ]`.
- Pisz prosto i konkretnie: co klient kupi, po co, kto z tego skorzysta i jak to zmierzy.
- Nie obiecuj przyznania dotacji.
