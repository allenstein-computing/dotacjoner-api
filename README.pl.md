# dotacjoner-api

Nabory dotacji w Polsce w formacie JSON: klient API [Dotacjonera](https://dotacjoner.pl), program do terminala i plugin do Claude Code. Wersja angielska: [README.md](README.md).

Klient to 1 plik, [dotacjoner.py](dotacjoner.py). Klient używa tylko biblioteki standardowej Pythona.

## Pierwsze zapytanie

Klucz demo `dk_demo` działa bez konta. Odpowiedź z kluczem demo zawiera co najwyżej 5 naborów i nie podaje linku do źródła.

```sh
git clone https://github.com/allenstein-computing/dotacjoner-api && cd dotacjoner-api
python3 dotacjoner.py dopasuj --kto firmy --wojewodztwo mazowieckie --cele innowacje
```

| Komenda | Wynik |
|---|---|
| `dopasuj --firma NUMER` | nabory dla firmy o podanym numerze NIP albo KRS |
| `szukaj fotowoltaika --wojewodztwo mazowieckie` | wyszukiwanie |
| `pokaz ID` | 1 nabór |
| `zmiany 2026-12-23` | nabory nowe lub zmienione od podanego dnia |

Opcja `--json` przed nazwą komendy wypisuje pełną odpowiedź API.

## Użycie w programie

```python
from dotacjoner import Dotacjoner

api = Dotacjoner()  # klucz ze zmiennej DOTACJONER_API_KEY albo klucz demo

for nabor in api.match(kto="firmy", wojewodztwo="mazowieckie", cele=["innowacje"])["nabory"]:
    print(nabor["score"], nabor["deadline"], nabor["title"])
```

Opis maszynowy API zawiera plik [openapi.json](openapi.json).

## Claude Code

```text
/plugin marketplace add allenstein-computing/dotacjoner-api
/plugin install dotacjoner@dotacjoner-api
```

Opis pluginu: [plugin/README.md](plugin/README.md). Inny program AI łączy się z serwerem MCP pod adresem `https://dotacjoner.pl/api/mcp`.

## Granice

- Ocena od 0 do 100 opisuje zgodność naboru z warunkami klienta. Ocena nie jest szansą na pieniądze.
- Pole `deadline` jest puste, gdy źródło nie podaje dnia. Pole `deadline_basis` zawiera cytat ze źródła.
- API tylko odczytuje dane. Wniosek przyjmuje instytucja we własnym systemie.
- Baza naborów i silnik dopasowania działają na serwerze i nie należą do tego repozytorium. Klucz: <https://dotacjoner.pl/klucze-api>.

## Licencja

[MIT](LICENSE), Maciej Szulia. Licencja obejmuje kod. Licencja nie obejmuje danych z API. Dotacjoner jest serwisem prywatnym, nie urzędem.
