# Laura & Tevon: Non-Clinical Date Night

A two-player card game for one shared phone. One container serves the game and a
read-only API; the cards live in an external PostgreSQL database.

## Run it

1. Make sure the database has both tables described in `schemas/`, with cards in them.
2. `cp .env.example .env`, then set `DATABASE_URL`.
3. `docker compose up -d --build`
4. Open `http://<this computer's address>:8080` on a phone on the same network.

The app only runs `SELECT`. It never creates, seeds or changes tables.

There is no sign-in: anyone who can reach the port can read the cards.
Scores and cards players write themselves stay in that phone's browser.

## API

| Endpoint | Returns |
| --- | --- |
| `GET /api/health` | 200 when both card tables can be read, otherwise 503 |
| `GET /api/categories` | Categories and counts, labelled by `card_type` |
| `GET /api/cards/spill` | Spill cards (`question`) |
| `GET /api/cards/sip` | Sip cards (`challenge`) |

Card endpoints accept a repeatable `category` filter. Ids repeat between the two
tables, so use `card_key` (such as `spill:12`) to identify a card.

`schemas/*.schema.json` is the authoritative database contract.
