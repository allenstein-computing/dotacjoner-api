#!/bin/sh
# Prints the deadline of each watched call. The list: .dotacjoner/obserwowane.txt, 1 call id per line.
# Without the file the hook does nothing and sends nothing. It sends only the call id and the API key.
LIST="${CLAUDE_PROJECT_DIR:-.}/.dotacjoner/obserwowane.txt"
API="${DOTACJONER_API:-https://dotacjoner.pl/api/v1/nabory}"
KEY="${CLAUDE_PLUGIN_OPTION_API_KEY:-${DOTACJONER_API_KEY:-dk_demo}}"
[ -r "$LIST" ] || exit 0
command -v curl >/dev/null 2>&1 || exit 0

head -n 10 "$LIST" | while IFS= read -r id || [ -n "$id" ]; do
  case "$id" in '' | *[!A-Za-z0-9_-]*) continue ;; esac
  body=$(curl -fsS -m 2 -H "Authorization: Bearer $KEY" "$API/$id" 2>/dev/null) || {
    echo "Dotacjoner: brak odpowiedzi dla naboru $id. Sprawdź termin na stronie instytucji."
    continue
  }
  first() { printf '%s' "$body" | grep -oE "\"$1\":\"([^\"\\\\]|\\\\.)*\"" | head -n 1 | sed "s/^\"$1\":\"//; s/\"\$//"; }
  title=$(first title)
  day=$(first deadline)
  status=$(first status)
  if [ "$status" = "closed" ]; then
    echo "Dotacjoner: nabór zakończony: ${title:-$id}."
  else
    echo "Dotacjoner: ${title:-$id}: termin ${day:-bez podanej daty}."
  fi
done
exit 0
