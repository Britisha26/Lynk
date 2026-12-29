# Settings and going live

Lynk runs with no configuration on your own computer. On a public server, set these environment variables:

| Variable | Default | What it does |
| --- | --- | --- |
| `LYNK_DEBUG` | `1` | Set to `0` on a public server |
| `LYNK_SECRET_KEY` | none | A long random string. Required when debug is off |
| `LYNK_ALLOWED_HOSTS` | empty | Your site's hostnames, separated by commas |

Before you go live:

1. Run `python manage.py migrate` and `python manage.py collectstatic`.
2. Have your web server serve `/static/` from `staticfiles/` and `/media/` from `media/`. Django does not serve them when debug is off.
3. Set up a real email service. For now, emails such as password resets are only printed in the terminal (`EMAIL_BACKEND` in `Lynk/settings.py`).
4. Use HTTPS, and review the output of `python manage.py check --deploy`.
5. Do not run `seed_demo`. Its password is public.
