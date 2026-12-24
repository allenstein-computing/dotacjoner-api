"""Client and command line for the Dotacjoner API: open grant calls in Poland. Standard library only."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterator

BASE_URL = "https://dotacjoner.pl/api/v1"
DEMO_KEY = "dk_demo"
PAGE = 100


class ApiError(Exception):
    """An error answer of the API: HTTP status, error code and the name of the wrong parameter."""

    def __init__(self, status: int, code: str, parameter: str | None = None):
        super().__init__(f"{status} {code}" + (f" ({parameter})" if parameter else ""))
        self.status, self.code, self.parameter = status, code, parameter


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """urllib would send the key on to the new host, so a redirect is an error."""

    def redirect_request(self, *args, **kwargs):
        return None


class Dotacjoner:
    def __init__(self, key: str | None = None, base_url: str = BASE_URL, timeout: float = 30, retries: int = 2):
        self.key = key or os.environ.get("DOTACJONER_API_KEY") or DEMO_KEY
        if not base_url.startswith("https://") and "://127.0.0.1" not in base_url:
            raise ValueError("base_url must use https, because each request carries the key")
        self.base_url, self.timeout, self.retries = base_url.rstrip("/"), timeout, retries
        self._open = urllib.request.build_opener(_NoRedirect).open

    def _call(self, path: str, params: dict | None = None, body: dict | None = None) -> dict:
        url = self.base_url + path
        params = {k: v for k, v in (params or {}).items() if v is not None}
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"Authorization": f"Bearer {self.key}", "Accept": "application/json", "User-Agent": "dotacjoner-api/1.0"}
        data = None
        if body is not None:
            data = json.dumps({k: v for k, v in body.items() if v is not None}).encode()
            headers["Content-Type"] = "application/json"
        for attempt in range(self.retries + 1):
            try:
                with self._open(urllib.request.Request(url, data, headers), timeout=self.timeout) as answer:
                    return json.load(answer)
            except urllib.error.HTTPError as error:
                with error:
                    if error.code == 429 and attempt < self.retries:
                        wait = error.headers.get("Retry-After", "")
                        time.sleep(min(int(wait) if wait.isdigit() else 5, 60))
                        continue
                    try:
                        detail = json.load(error)
                    except ValueError:
                        detail = {}
                raise ApiError(error.code, detail.get("error", "http_error"), detail.get("parameter")) from None
        raise AssertionError("unreachable")

    def search(self, **filters) -> dict:
        """One page of calls. Filters: q, kto, wojewodztwo, kategoria, status, updated_since, limit, offset…"""
        return self._call("/nabory", filters)

    def get(self, call_id: str) -> dict:
        """One call by its id or slug."""
        return self._call("/nabory/" + urllib.parse.quote(call_id, safe=""))["data"]

    def match(self, **profile) -> dict:
        """Calls for one client. Give firma (a NIP or KRS number) or kto; add wojewodztwo, cele, koszt, opis…"""
        return self._call("/dopasowanie", body=profile)["data"]

    def changes(self, since: str, **filters) -> Iterator[dict]:
        """Each call that is new or changed since the day (YYYY-MM-DD). The demo key gives the first page only."""
        offset = 0
        while True:
            page = self.search(updated_since=since, limit=PAGE, offset=offset, **filters)
            yield from page["data"]
            offset += len(page["data"])
            if self.key == DEMO_KEY or not page["data"] or offset >= page["total"]:
                return


def _line(call: dict) -> str:
    return f"{call.get('deadline') or 'bez daty':10}  {call['title']}\n{'':12}{call.get('funder') or ''}  [{call['id']}]"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dotacjoner", description="Nabory dotacji w Polsce z API Dotacjonera.")
    parser.add_argument("--json", action="store_true", help="pełna odpowiedź API")
    commands = parser.add_subparsers(dest="command", required=True)

    search = commands.add_parser("szukaj", help="lista naborów")
    search.add_argument("q", nargs="?", help="szukane słowa")
    match = commands.add_parser("dopasuj", help="nabory dla jednego klienta")
    match.add_argument("--firma", help="numer NIP albo KRS")
    match.add_argument("--cele", nargs="+", help="np. innowacje inwestycja")
    match.add_argument("--koszt", type=float)
    match.add_argument("--opis")
    for sub in (search, match):
        sub.add_argument("--kto", help="np. firmy, rolnicy, zakladajacy-firme")
        sub.add_argument("--wojewodztwo")
        sub.add_argument("--limit", type=int, default=20)
    commands.add_parser("pokaz", help="jeden nabór").add_argument("id")
    commands.add_parser("zmiany", help="nabory nowe albo zmienione").add_argument("od", help="RRRR-MM-DD")

    args = vars(parser.parse_args(argv))
    command, as_json = args.pop("command"), args.pop("json")
    if command == "dopasuj" and not (args["firma"] or args["kto"]):
        parser.error("podaj --firma albo --kto")
    api = Dotacjoner()
    try:
        if command == "pokaz":
            answer = api.get(args["id"])
            calls = [answer]
        elif command == "zmiany":
            calls = answer = list(api.changes(args["od"]))
        elif command == "dopasuj":
            answer = api.match(**args)
            calls = answer["nabory"]
        else:
            answer = api.search(**args)
            calls = answer["data"]
    except ApiError as error:
        print(f"Błąd API: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Brak połączenia z API: {error}", file=sys.stderr)
        return 1
    if as_json:
        print(json.dumps(answer, ensure_ascii=False, indent=2))
    else:
        print("\n".join(map(_line, calls)) or "Brak naborów dla tych warunków.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
