# dotacjoner-api

Open grant calls in Poland as JSON: a client for the [Dotacjoner](https://dotacjoner.pl) API, a command line and a plugin for Claude Code. Polish version: [README.pl.md](README.pl.md).

The client is one file, [dotacjoner.py](dotacjoner.py), and needs only the Python standard library.

## Try it

The demo key `dk_demo` needs no account. It returns at most five calls per answer, without the link to the source.

```sh
git clone https://github.com/allenstein-computing/dotacjoner-api && cd dotacjoner-api
python3 dotacjoner.py dopasuj --kto firmy --wojewodztwo mazowieckie --cele innowacje
```

```text
2027-03-31  Granty na Eurogranty (FENG 02.12)
            PARP  [start-08]
2027-12-16  EIC Accelerator: wsparcie innowacji w MŚP i startupach (HORIZON-EIC-2027-ACCELERATOR-01)
            Komisja Europejska: Horizon Europe (HORIZON)  [eu-ft-horizon-eic-2027-accelerator-01]
```

(first two of five results, 2026-12-24)

| Command | Result |
|---|---|
| `dopasuj --firma NUMBER` | calls that fit a company, by its NIP or KRS number |
| `szukaj fotowoltaika --wojewodztwo mazowieckie` | search |
| `pokaz ID` | one call |
| `zmiany 2026-12-23` | calls that are new or changed since a day |

Put `--json` before the command to get the full answer.

## In a program

```python
from dotacjoner import ApiError, Dotacjoner

api = Dotacjoner()  # key from DOTACJONER_API_KEY, otherwise the demo key

for call in api.match(kto="firmy", wojewodztwo="mazowieckie", cele=["innowacje"])["nabory"]:
    print(call["score"], call["deadline"], call["title"], call["reasons"])

for call in api.changes("2026-12-23"):  # reads every page
    print(call["id"], call["deadline"])
```

`ApiError` carries the HTTP status, the error code and the name of the wrong parameter. When the API answers 429, the client waits as long as `Retry-After` says and repeats the request twice. It does not follow redirects, so the key never reaches another host.

The machine-readable description is [openapi.json](openapi.json), a copy of <https://dotacjoner.pl/api/v1/openapi.json>.

## In Claude Code

```text
/plugin marketplace add allenstein-computing/dotacjoner-api
/plugin install dotacjoner@dotacjoner-api
```

The [plugin](plugin/README.md) adds three read-only tools (`match_grants`, `search_grants`, `get_grant`), two skills and a deadline reminder. Other programs connect to the MCP server at `https://dotacjoner.pl/api/mcp`.

## Limits

- The score from 0 to 100 says how a call fits the conditions. It is not the chance of getting money.
- Titles and conditions stay in the language of the source, usually Polish.
- `deadline` is empty when the source gives no day. `deadline_basis` holds the quote that the date comes from.
- The API is read-only. The institution takes the application in its own system.
- The base of calls and the matching engine run on the server and are not part of this repository. A key: <https://dotacjoner.pl/klucze-api>.

## Tests

```sh
python3 -m unittest discover -s tests
```

The tests use a local server, so they need no network and no key.

## License

[MIT](LICENSE), Maciej Szulia. The license covers this code, not the data that the API returns. Dotacjoner is a private service, not a government site.
