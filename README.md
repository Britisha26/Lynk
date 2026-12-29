# Lynk

A small social network for graduates and professors, built with Django. Members can post, comment, like or dislike, follow each other, and search for people by name, employer, graduation year or country.

The people, companies and stories in this repository are made up.

## Run it

```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # optional: made-up members and posts
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. To sign in as a made-up member, use any username in `social/management/commands/seed_demo.py` with the `DEMO_PASSWORD` set there.

`seed_demo --reset` starts over. It deletes all posts and every account that is not a superuser.

Emails, such as password resets, are printed in the terminal running the server.

## Test it

```
python manage.py test
```

## Settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `LYNK_DEBUG` | `1` | Set to `0` in production |
| `LYNK_SECRET_KEY` | none | Required when debug is off |
| `LYNK_ALLOWED_HOSTS` | empty | Comma-separated hostnames |

With debug off, your web server must serve `/static/` (after `collectstatic`) and `/media/`.
