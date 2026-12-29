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

## TLS certificates

Put certificate files in `certs/`, or set `CERT_DIR` to another folder. The
container sees that folder, read-only, as `/certs`. Git ignores its contents.

**Serve the game over HTTPS.** In `.env`, set the certificate (with any
intermediate certificates after it in the same file) and its unencrypted key:

    TLS_CERT=/certs/fullchain.pem
    TLS_KEY=/certs/privkey.pem

The game is then at `https://<host>:8080`; plain HTTP stops working on that port.

**Verify the database's certificate.** Add its CA certificate to `DATABASE_URL`:

    DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=verify-full&sslrootcert=/certs/db-ca.pem

If the database asks for a client certificate, also add
`&sslcert=/certs/client.pem&sslkey=/certs/client.key`.

**Private keys** are usually readable only by their owner. Instead of loosening
that, run the container as the owner: set `RUN_AS` to the output of
`echo $(id -u):$(id -g)`.

Run `docker compose up -d` after changing `.env`, and `docker compose restart`
after renewing a certificate. If `certs/` holds links to files elsewhere, as
Let's Encrypt's `live/` folder does, copy the real files in.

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
