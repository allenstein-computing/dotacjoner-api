# Dotacjoner dla programów AI

Dotacje, pożyczki i ulgi w Polsce prosto w Claude Code: dopasowanie po numerze NIP albo KRS, pytania prawdziwego wniosku i pilnowanie terminów.

## Instalacja w Claude Code

```text
/plugin marketplace add https://dotacjoner.pl/marketplace.json
/plugin install dotacjoner@dotacjoner
```

Klucz demo `dk_demo` działa bez konta i zwraca do pięciu naborów. Pełny klucz: https://dotacjoner.pl/klucze-api. Inne programy: https://dotacjoner.pl/integracje.

## Co jest w środku

| Część                     | Co robi                                                                                    |
| ------------------------- | ------------------------------------------------------------------------------------------ |
| Serwer MCP `dotacjoner`   | Trzy narzędzia tylko do odczytu: `match_grants`, `search_grants`, `get_grant`.             |
| Skill `dotacje`           | Ustala, kim jest klient, dobiera nabory i pokazuje tabelę z terminami.                     |
| Skill `wniosek-o-dotacje` | Pisze szkic wniosku z pytań prawdziwego formularza i zaznacza braki.                       |
| Hook na początku sesji    | Podaje terminy naborów z pliku `.dotacjoner/obserwowane.txt`. Bez tego pliku nic nie robi. |

## Jakie dane wychodzą z komputera

Narzędzia wysyłają do dotacjoner.pl tylko to, co program wpisze w pola zapytania, na przykład numer firmy. Hook wysyła klucz API i identyfikator naboru.

Dotacjoner jest serwisem prywatnym, nie urzędem. Prywatność: https://dotacjoner.pl/polityka-prywatnosci
