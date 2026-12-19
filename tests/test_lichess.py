#!/usr/bin/env python3
"""Simple connectivity test for the Lichess API using berserk.

Reads the personal token from the repo-root .lichess_token file,
checks account connectivity, and lists the latest games.

Run from the repo root (or anywhere):
    python tests/test_lichess.py
"""

from pathlib import Path

import berserk


TOKEN_PATH = Path(__file__).resolve().parents[1] / ".lichess_token"


def load_token(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(
            f"Lichess token not found at {path}. "
            "Create the file and paste your personal API token into it."
        )

    token = path.read_text(encoding="utf-8").strip()
    if not token:
        raise ValueError(f"Lichess token file is empty: {path}")

    return token


def format_result(game: dict) -> str:
    winner = game.get("winner")
    if winner == "white":
        return "1-0"
    if winner == "black":
        return "0-1"
    if game.get("status") == "draw":
        return "1/2-1/2"
    return "*"


def player_name(players: dict, color: str) -> str:
    player = players.get(color, {})
    user = player.get("user") or {}
    # Bots/AI games may not have a "user" field with a name.
    return user.get("name") or player.get("name") or player.get("aiLevel") and f"AI level {player['aiLevel']}" or "anonymous"


def main() -> None:
    token = load_token(TOKEN_PATH)

    session = berserk.TokenSession(token)
    client = berserk.Client(session=session)

    # Connectivity / identity check
    account = client.account.get()
    username = account.get("username", "<unknown>")
    print(f"Connected to Lichess as: {username}")
    print(f"Profile: https://lichess.org/@/{username}")
    print()

    # List latest games
    print("Latest games:")
    games = client.games.export_by_player(username, max=10, as_pgn=False)

    count = 0
    for game in games:
        count += 1
        game_id = game.get("id", "?")
        status = game.get("status", "?")
        speed = game.get("speed", "?")
        created = game.get("createdAt", "?")
        players = game.get("players", {})

        white = player_name(players, "white")
        black = player_name(players, "black")
        result = format_result(game)

        print(f"{count:2d}. [{speed}] {white} vs {black}  {result}  ({status})")
        print(f"    created: {created}")
        print(f"    url: https://lichess.org/{game_id}")

    if count == 0:
        print("No games found.")


if __name__ == "__main__":
    try:
        main()
    except berserk.exceptions.ResponseError as exc:
        # Common case: invalid/expired token or missing scopes.
        print(f"Lichess API error: {exc}")
        raise SystemExit(1)
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)
