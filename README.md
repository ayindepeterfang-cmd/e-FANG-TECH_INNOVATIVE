# FANG-TECH_INNOVATIVE

**Think Today. Innovate Tomorrow. Transform the Future.**

A community starter website for sharing technology ideas, discovering emerging technologies, learning, and discussing innovation.

## Included features

- Account registration, sign-in, and sign-out
- Submit and browse technology ideas
- Search ideas by title, summary, or category
- Comment on ideas
- Learning topic directory
- Basic administrator review/status workflow
- Responsive dark technology-inspired interface

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Configuration before deployment

Set a strong, unique `SECRET_KEY` environment variable. Do not deploy using the development fallback key.

Set `DATABASE_URL` to a persistent database connection string in production. The default SQLite database is suitable only for local development or a persistent single-instance host.

For production, use HTTPS, backups, database migrations, rate limiting, email verification, and a managed database. Review hosting-provider requirements before deploying.

## Create an administrator

Register an account first. Then, from a trusted local Python shell in the project directory:

```bash
python
```

```python
from app import app, db, User
with app.app_context():
    user = User.query.filter_by(email="your-email@example.com").first()
    user.is_admin = True
    db.session.commit()
```

Replace the email with the account you registered. Do not expose administrative access publicly.

## Product development workflow

The project is intended to evolve through these six stages:

1. Discover
2. Define
3. Design
4. Develop
5. Validate
6. Deploy & Evolve

This is a starter implementation, not a completed production security audit. Validate features and configure production infrastructure before launching publicly.
