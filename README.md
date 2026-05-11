# Songster

A real-time multiplayer music timeline party game inspired by Hitster. Players listen to Spotify track previews and compete to build the most accurate chronological timeline of songs.

## Tech Stack

**Frontend**: React 18 · TypeScript · Vite · TailwindCSS · Zustand · TanStack Query · Socket.IO · Framer Motion  
**Backend**: Python 3.12 · FastAPI · SQLAlchemy (async) · PostgreSQL · Redis · python-socketio  
**Auth**: Spotify OAuth 2.0 · JWT (httpOnly cookies) · Fernet encryption for tokens at rest  
**Infrastructure**: Docker Compose · Nginx · GitHub Actions CI

## Quick Start

### 1. Prerequisites
- Docker & Docker Compose
- A [Spotify Developer App](https://developer.spotify.com/dashboard) with:
  - Redirect URI: `http://localhost:8000/api/v1/auth/spotify/callback`
  - Scopes: `user-read-private`, `user-read-email`

### 2. Setup environment

```bash
make setup-env
# Edit .env with your Spotify credentials
make generate-keys   # generates JWT_SECRET_KEY and ENCRYPTION_KEY
```

### 3. Run

```bash
make dev
```

- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/api/docs
- WebSocket: ws://localhost:8000/ws/socket.io

### 4. Run migrations (first time)

```bash
make migrate
```

## Game Flow

1. Sign in with Spotify
2. Create or join a room with a 6-character code
3. Players ready up in the lobby
4. Host starts the game
5. Each turn: current player listens to a 30-second preview
6. Player places the card in their timeline at the correct year position
7. Correct placement = card stays + 1 point. Wrong = card discarded
8. First to reach the target score wins

## Project Structure

```
SongsterWeb/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST endpoints
│   │   ├── auth/            # JWT helpers
│   │   ├── core/            # Config, DB, Redis, Security
│   │   ├── game_engine/     # Pure stateless game logic + timeline validator
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── repositories/    # Data access layer
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Business logic orchestration
│   │   ├── spotify/         # Spotify API client + OAuth flow
│   │   └── websocket/       # Socket.IO server + event handlers
│   ├── alembic/             # DB migrations
│   └── tests/
├── frontend/
│   └── src/
│       ├── components/      # UI, game, layout components
│       ├── hooks/           # React custom hooks
│       ├── layouts/         # Page shell layouts
│       ├── pages/           # Route-level pages
│       ├── services/        # API service calls
│       ├── stores/          # Zustand global state
│       ├── types/           # TypeScript interfaces
│       └── websocket/       # Socket.IO client
├── docker-compose.yml
├── docker-compose.prod.yml
└── Makefile
```

## Architecture Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Game state store | Redis | Sub-millisecond reads; survives process restarts |
| WebSocket lib | python-socketio | ASGI-native, rooms, reconnect support |
| Token storage | httpOnly cookies | XSS-safe; no localStorage tokens |
| Spotify token at rest | Fernet-encrypted in Postgres | Never exposed to frontend |
| Game engine | Pure stateless module | Fully unit-testable, no I/O |
| Frontend state | Zustand (WS) + TanStack Query (REST) | Right tool for each data type |

## Makefile Commands

```
make dev                     Start development environment
make migrate                 Run DB migrations
make migrate-create name=x   Create a new migration
make test                    Run all tests
make lint                    Lint backend + frontend
make format                  Auto-format code
make generate-keys           Generate JWT + encryption keys
make clean                   Remove containers and volumes
```

## Future Roadmap

- QR code room joining
- Decade mode filter
- Spectator mode
- In-game chat (architecture already wired)
- Achievements + leaderboards
- PWA offline support
- AI player opponent
- Ranked matchmaking
- Statistics dashboard
