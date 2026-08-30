# KitchenSync

QR-code table ordering for restaurants. A customer scans the code on their
table, browses the menu, places an order, and watches its status update
live as kitchen staff work through it, no polling, no page refresh.

FastAPI backend, Next.js customer app, Postgres for storage, Redis for
table sessions, WebSockets for the live status updates.

## Why this exists

Most CRUD side projects (blogs, todo apps) don't really touch real-time
systems. This one does: an order's status has to move across two separate
clients the instant staff change it, the customer's phone and the kitchen's
screen, so the interesting part of building this was the session and
WebSocket layer, not the menu forms.

A table session isn't a login. It's a short-lived, scoped token created the
moment a QR code is scanned, tying that browser to that table so the cart
and order status survive a page reload. It lives in Redis with two
expiries stacked on top of each other: a sliding idle timeout that resets on
every request (so an active table never expires mid-order), and a hard cap
from the moment it was created that nothing can extend, so a forgotten
table can't hold a session open indefinitely if staff forget to close it.
Rescanning the same table's QR code resumes the existing session instead of
creating a second one.

Order status changes broadcast over two WebSocket rooms, a kitchen room
that gets every new order and status change across the restaurant, and a
per-table room that only gets updates for that customer's own order. Right
now the broadcast is in-process (a set of open connections held in memory),
which is fine for one backend instance. Running more than one replica would
need the broadcast to go through Redis pub/sub instead so every replica's
connections hear about it, that's a known next step, not something this
needs yet at this scale.

## Status

The customer-facing path works end to end: scan → session → browse menu →
cart → place order → live status. What's not built yet is the staff side,
there's no dashboard UI and no staff auth, right now advancing an order's
status is just a REST call. That's the next piece.

## Running it locally

```bash
git clone <repo>
cd kitchen-sync

# infra
docker compose up -d postgres redis

# backend
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

# frontend (separate terminal)
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Backend runs at `localhost:8000`, frontend at `localhost:3000`. There's no
QR-scanning UI to test locally, since there's no seeded table yet, seed one
by hand:

```python
# from backend/, with the venv active
from app.db import SessionLocal
from app.models import Restaurant, Table

db = SessionLocal()
r = Restaurant(name="Test Diner")
db.add(r)
db.flush()
t = Table(restaurant_id=r.id, label="Table 1", qr_token="test-token")
db.add(t)
db.commit()
print(t.qr_token)
```

Then visit `localhost:3000/t/test-token` to land on that table's menu.

## Stack

FastAPI · SQLAlchemy 2.0 + Alembic · PostgreSQL · Redis · Next.js ·
Tailwind CSS · Docker
