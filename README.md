# Haley & Tevon: Non-Clinical Date Night

A two-player card game for one shared phone. Docker Compose runs the game, a
read-only API and a PostgreSQL database that holds the cards.

## Run it

1. `cp .env.example .env`, then set `DB_ADMIN_PASSWORD` and `DB_PASSWORD`.
2. `docker login`, if the images are private, then `docker compose up -d`
3. Open `http://<this computer's address>:7070` on a phone on the same network.

The `seed` service runs at each start and loads
`db/date_night_complete_schema_and_seed.sql` only if a card table is missing or empty. `docker compose logs seed` shows what it did. The database is reachable
only from the other containers, and the game's user can only read.

**Reload the cards** after editing the seed script. This deletes the database first:

    docker compose down -v && docker compose up -d

The script is inside the `seed` image, so build that again first.

**Use an external PostgreSQL** by setting `DATABASE_URL`, then start only the game:

    docker compose up -d --no-deps game

It needs both tables described in `schemas/`; the game only runs `SELECT` on it.
For a database on the Docker host itself, use `host.docker.internal` as the host.

There is no sign-in: anyone who can reach the port can play and read the cards.
On a machine with a public address, set `BIND_ADDRESS` in `.env` to limit that.
Scores and cards players write themselves stay in that phone's browser.

## Publish a new version

Compose pulls two tags from the `terrybrooks/date-nite` Docker Hub repository:
`game-latest` and `seed-latest`. From this source folder, build and push both with:

    docker compose -f compose.yaml -f compose.build.yaml build --push

Then, on the machine that runs the game:

    docker compose pull && docker compose up -d

Set `TAG` on both sides to use a version other than `latest`. To run from source
without Docker Hub, set `COMPOSE_FILE=compose.yaml:compose.build.yaml` in `.env`
and use `docker compose up -d --build`.

## TLS certificates

Put certificate files in `certs/`, or set `CERT_DIR` to another folder. The
container sees that folder, read-only, as `/certs`. Git ignores its contents.

**Serve the game over HTTPS.** In `.env`, set the certificate (with any
intermediate certificates after it in the same file) and its unencrypted key:

    TLS_CERT=/certs/fullchain.pem
    TLS_KEY=/certs/privkey.pem

The game is then at `https://<host>:7070`; plain HTTP stops working on that port.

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

## Behind Traefik

These steps are for a machine where Traefik v3 runs in Docker with a network named
`proxy`, an HTTPS entrypoint named `websecure`, a certificate resolver named `le`
and the file provider.

1. Copy `compose.vm.yaml` and `.env.example` there, and run
   `cp .env.example .env`.
2. In `.env`, set both database passwords and uncomment the `COMPOSE_FILE` line.
3. `docker login`, if the images are private, then `docker compose up -d`
4. Point DNS for `date-nite.live` at the machine, and wait until it resolves.
5. Copy `traefik/date-nite.yaml` into Traefik's dynamic folder, such as
   `/opt/traefik/dynamic/`. Traefik loads it without a restart.

`compose.vm.yaml` is complete on its own. The game joins two networks: `default` to
reach the database, and `proxy` for Traefik. It also publishes port 7070, which skips
Traefik's HTTPS. Remove its `ports` lines once Traefik uses `http://date-nite:8000`.

Leave `TLS_CERT` and `TLS_KEY` empty in `.env`: Traefik handles HTTPS. The game has
no sign-in, so turn on `date-nite-login` in that file to keep a public address private.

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
