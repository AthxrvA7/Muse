# Muse 🎧

[![CI](https://github.com/AthxrvA7/Muse/actions/workflows/ci.yml/badge.svg)](https://github.com/AthxrvA7/Muse/actions/workflows/ci.yml)
[![Live demo](https://img.shields.io/badge/live-demo-E4572E)](https://muse-api-mu05.onrender.com/app/)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Playlists for how you feel, from the music you love.**

Tell Muse how you feel, with a few mood chips or in your own words. It reads the mood, mixes songs you already love with ones you're likely to love, explains every pick, and saves the playlist to your Spotify with its own cover art. Over time it learns from your 👍 and 👎, shows how your moods change, and wraps it all into a shareable PDF.

**Live:** [muse-api-mu05.onrender.com/app](https://muse-api-mu05.onrender.com/app/) · **API docs:** [/docs](https://muse-api-mu05.onrender.com/docs)

![Muse playlist page](docs/screenshots/web/playlist.jpg)

> The live app runs in Spotify's Development Mode, so logging in works only for allowlisted Spotify accounts. Everything else (mood reading, the website, the API docs) is open to try. The free server sleeps when idle; the first visit can take about a minute.

---

## Why Muse

Music apps recommend from your long-term listening, so they're great at "more of the same" but blind to how you feel today. Mood playlists go the other way: one "Sad Hours" for everyone, not your artists, not your language.

Muse sits in between. Spotify is used only for login, catalogue search and saving playlists; the mood reading, scoring, explanations and learning are Muse's own.

## Features

**Know your music**

- Taste profile: favourite artists, genres, languages, styles and reference songs, or import it from your Spotify top artists in one click
- Music DNA: your genres placed on the same mood map Muse uses, so you can see your taste's centre

**Curate for me**

- 20 mood chips, or free text read by a trained emotion classifier (never stored)
- Playlists of 10 to 30 songs: one language, one consistent genre, a familiar ↔ new slider, real BPM on every song
- An explanation for every song ("Picked because it feels calm and low-energy like your mood, and it's by Prateek Kuhad, one of your favourites")
- 30-second previews with a mini player, "Give me another" for a fresh set
- Saved to your Spotify with cover art painted from the mood

**Learn from me**

- 👍/👎 on any song shapes the next playlists, with small capped nudges you can see in the reasons
- Opt-in mood trajectory: a mood map and an over-time chart of how your moods moved (numbers and mood words only)
- History of saved playlists and recent curations

**Share and play**

- **Muse Rewind**: a colourful, Wrapped-style PDF of your month: mood of the month, your Muse personality, mood journey, golden hour, top artists, taste × mood match
- **Room mode**: a group scans a QR code and taps their moods on their phones; the screen shows the live mood map and Muse plays the room
- An interactive presentation deck built into the app (`/app/#/present`)

**Everywhere**

- Light and dark themes, phone to desktop, respects "reduce motion"
- Download all your data, or delete your account, in one click

## Screenshots

| Pick a mood | Music DNA |
|---|---|
| ![Discover page with mood chips](docs/screenshots/web/discover.jpg) | ![Music DNA page](docs/screenshots/web/music-dna.jpg) |
| **Mood trajectory** | **Muse Rewind** |
| ![History page with the mood map](docs/screenshots/web/mood-trajectory.jpg) | ![Rewind page with the PDF preview](docs/screenshots/web/rewind.jpg) |

<p align="center"><img src="docs/screenshots/web/phone.webp" alt="Muse on a phone, in light and dark themes" width="720"></p>

<sub>Screenshots use the website's demo data.</sub>

## How it works

```mermaid
flowchart LR
    A["Mood chips<br/>or your words"] --> B["Mood engine<br/>valence + energy"]
    T["Your taste<br/>or Spotify top artists"] --> P
    B --> P["Plan searches"]
    P --> G["Gather candidates<br/>(Spotify search)"]
    G --> R["Profile each song<br/>(Last.fm listener tags)"]
    R --> S["Score<br/>mood fit + taste fit"]
    S --> L["Apply your 👍/👎"]
    L --> F["One language,<br/>one genre, BPM<br/>(Deezer)"]
    F --> M["Mix familiar + new,<br/>explain every pick"]
    M --> SP["Save to Spotify<br/>+ cover art"]
```

- **Mood engine.** Every mood is a point on a valence × energy map (Russell's circumplex). Chips map to fixed points; free text goes through a TF-IDF + logistic regression classifier trained on 18,000 labelled sentences (0.88 accuracy, 0.84 macro-F1). Below 50% confidence it doesn't guess: it falls back to known mood words. A wellbeing check shows a helpline when text suggests distress.
- **Recommender.** Spotify no longer offers audio features or recommendations to new apps, so Muse builds its own signals: Last.fm listener tags for each song's mood, genre and language, a 60-genre knowledge base, and Deezer tempo matched by ISRC. Each song scores `mood_weight × mood_fit + taste_weight × taste_fit`, where mood fit is the distance on the map and the weights depend on what you want the music to do.
- **Explainable by design.** Every reason names only the factors that actually scored the song, including what Muse learned from your ratings.

The full design, with every decision and its alternatives, is in [Architecture](docs/ARCHITECTURE.md) and the [decision records](docs/adr/).

## Tech stack

| Layer | Technology |
|---|---|
| Website | React 19, TypeScript, Vite, Tailwind CSS 4, framer-motion, Recharts |
| Backend | Python 3.12, FastAPI, Pydantic, async PyMongo |
| AI / data | scikit-learn (emotion classifier), Pandas (training), Pillow (cover art, Rewind PDF) |
| Data | MongoDB Atlas (TTL indexes for expiring data) |
| Music services | Spotify Web API, Last.fm API, Deezer API |
| DevOps | Git + GitHub Flow, GitHub Actions, Docker + Docker Compose, Dependabot, Render |
| Testing | pytest (400+ tests, 90% coverage gate), Node test runner, ESLint, TypeScript, Ruff |

## Engineering highlights

- **Modular monolith** ([ADR-0001](docs/adr/0001-modular-monolith.md)): one FastAPI service with clear layers (API, services, clients, repositories), serving the built website at `/app`.
- **Security:** OAuth 2.0 authorisation-code login with single-use state; Spotify tokens encrypted at rest (Fernet); only hashed session IDs stored; httpOnly `SameSite=Lax` cookies with an Origin check; strict Content-Security-Policy; per-IP rate limits; request size limits. A hard allow-list means Muse can only create new playlists, never touch existing ones.
- **Privacy:** mood text is never stored; mood history is opt-in and expires after 90 days; full data export and account deletion. See [Security, privacy & wellbeing](docs/SECURITY_PRIVACY.md).
- **Resilience:** Spotify searches cached for 6 hours, rate-limit responses respected with `Retry-After`, partial results still make a playlist, separate liveness (`/health`) and readiness (`/ready`) checks, structured JSON logs with request IDs.
- **CI/CD:** every push runs five GitHub Actions jobs; merges to `main` deploy automatically to Render.

## Run it locally

### Everything with Docker (one command)

```bash
git clone https://github.com/AthxrvA7/Muse.git
cd Muse
cp .env.example .env        # Windows: Copy-Item .env.example .env
docker compose up --build
```

Open http://127.0.0.1:8000/app/ for the website and http://127.0.0.1:8000/docs for the API. Without Spotify keys the app still starts; search and login are then off. `docker compose down -v` also deletes the local database.

### Backend and website separately (for development)

```powershell
# Backend (Windows PowerShell; on macOS/Linux use `source .venv/bin/activate`)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

```bash
# Website, in a second terminal (needs Node 22)
cd frontend
npm ci
npm run dev        # http://localhost:5173/app/, API calls go to the backend on port 8000
npm run dev:demo   # or: the website alone, with demo data and no backend
```

### Configuration

All settings come from environment variables (`.env` locally, the hosting dashboard in production). Never commit `.env`.

| Variable | Needed for |
|---|---|
| `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REDIRECT_URI` | Spotify search and login |
| `MONGODB_URI`, `MONGODB_DB` | Accounts, saved taste, playlists, ratings |
| `TOKEN_ENCRYPTION_KEY` | Encrypting Spotify tokens (generate below) |
| `LASTFM_API_KEY` | Song moods, genres and languages from listener tags (optional but recommended) |

<details>
<summary><b>Step-by-step: Spotify, MongoDB Atlas and the encryption key</b></summary>

**Spotify**
1. Create an app at https://developer.spotify.com/dashboard (API: Web API).
2. Add the Redirect URI exactly: `http://127.0.0.1:8000/api/v1/auth/callback`
3. Under **User Management**, add the Spotify accounts that will log in (Development Mode allows 5).
4. Put the client ID and secret in `.env`.

**MongoDB Atlas**
1. Create a free **M0** cluster at https://cloud.mongodb.com (AWS, Mumbai `ap-south-1`).
2. **Database Access:** add a user with an auto-generated password (letters and digits only, so the connection string needs no escaping).
3. **Network Access:** add your IP address.
4. **Connect → Drivers:** copy the connection string into `MONGODB_URI`, with the password in place of `<db_password>`.
5. Start the backend and open http://127.0.0.1:8000/ready: it should show `"database": "ok"`. Muse creates its indexes on startup.

**Encryption key**
```bash
cd backend
python -c "from app.core.crypto import generate_key; print(generate_key())"
```
Put the printed value in `TOKEN_ENCRYPTION_KEY`.

**Log in:** open http://127.0.0.1:8000/api/v1/auth/login (use `127.0.0.1`, not `localhost`, so the cookie matches). The browser only ever receives a random session ID; Spotify tokens stay on the server, encrypted.

</details>

## API

Interactive docs at `/docs`. The main endpoints:

| Endpoint | What it does |
|---|---|
| `POST /api/v1/mood/analyze` | Mood chips and/or text → valence, energy, tempo, mode, labels |
| `POST /api/v1/curate` | Mood + taste → a ranked, explained playlist |
| `POST /api/v1/playlists` | Save a playlist (with cover art) to your Spotify |
| `GET/PUT /api/v1/preferences`, `GET /api/v1/preferences/dna` | Your taste profile and Music DNA |
| `PUT/GET/DELETE /api/v1/feedback` | Rate songs 👍/👎, see or forget what Muse learned |
| `GET /api/v1/moods/trajectory` | Your opt-in mood history and its summary |
| `GET /api/v1/me/rewind` | Your Muse Rewind as a PDF |
| `POST /api/v1/rooms`, `POST /api/v1/rooms/{code}/votes` | Room mode |
| `GET /api/v1/me/data`, `DELETE /api/v1/me` | Download your data, delete your account |

Try the mood engine without logging in:

```json
POST /api/v1/mood/analyze
{"chips": ["anxious", "low"], "text": "exams tomorrow, need to study"}
```

```json
{"valence": 0.23, "energy": 0.5, "tempo": "medium", "mode": "focus",
 "labels": ["anxious", "low"], "confidence": 0.9, "text_analysis": "keywords", "support": null}
```

## Tests and CI

```bash
cd backend
ruff check . && ruff format --check .
pytest              # unit and API tests, with a 90% coverage gate in CI
pytest --db         # also the database tests, in a throwaway database on MONGODB_URI

cd ../frontend
npm run lint && npm run typecheck && npm test && npm run build
```

Tests never call the real Spotify, Last.fm or Deezer: services are injected, so tests swap in fakes. Every push and pull request runs:

| CI job | What it checks |
|---|---|
| Lint | Ruff lint and format check |
| Tests | pytest with a 90% coverage gate, then the database tests against a temporary MongoDB container |
| Website | ESLint, TypeScript type check, unit tests, production build |
| Docker | Builds the image, starts it with MongoDB and smoke-tests `/health`, `/ready`, `/app/` and the non-root user |
| Dependency audit | `pip-audit` and `npm audit` |

GitHub Actions are pinned to commit SHAs, and Dependabot opens weekly update PRs for pip, npm, Actions and Docker images.

## Deployment

`main` deploys automatically to **Render** using the Blueprint in [`render.yaml`](render.yaml), with **MongoDB Atlas** as the database. Secrets live only in Render's dashboard. Setup, rollback and troubleshooting: [deployment runbook](docs/DEPLOYMENT.md).

The Docker image (two stages: Node builds the website, a slim Python image runs FastAPI as a non-root user with a healthcheck) runs anywhere containers do.

## Workflow

- **GitHub Flow:** `main` is protected and always deployable; every change is a short-lived branch (`feature/…`, `fix/…`, `docs/…`) merged through a pull request once all CI checks pass.
- **Conventional Commits** (`feat(curate): …`, `fix(frontend): …`), a [changelog](CHANGELOG.md), and [architecture decision records](docs/adr/) for every significant choice.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Requirements & risks](docs/REQUIREMENTS.md)
- [Security, privacy & wellbeing](docs/SECURITY_PRIVACY.md)
- [Deployment runbook](docs/DEPLOYMENT.md)
- [Architecture decision records](docs/adr/)
- [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md)

## Disclaimer

Muse suggests music for how you feel. It is not a medical or mental-health tool. Muse is not affiliated with or endorsed by Spotify.

## License

[MIT](LICENSE)
