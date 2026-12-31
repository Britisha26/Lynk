<p align="center"><img src="static/favicon.svg" width="96" alt="Lynk logo: a lynx"></p>

<h1 align="center">Lynk</h1>

<p align="center">A full-stack social network built with Python and Django.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white" alt="Django 5.2">
  <img src="https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white" alt="Bootstrap 5">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
</p>

![The Lynk home page](docs/screenshots/home.jpg)

## Overview

Lynk is a social network where members publish posts, reply to each other, react, and follow people to build a personal feed. It covers the whole path from sign-up to password reset, with server-rendered pages, a responsive custom design and an automated test suite.

[Features](#features) · [Engineering highlights](#engineering-highlights) · [Data model](#data-model) · [Getting started](#getting-started) · [Tests](#tests) · [Documentation](#documentation)

## Features

| Area | What members can do |
| --- | --- |
| **Posts and comments** | Publish, edit and delete their own posts and replies |
| **Reactions** | Like or dislike any post or comment |
| **Feeds** | Switch between everyone's posts and only the people they follow |
| **Profiles** | Add a photo, bio, workplace, country and birthday; members without a photo get a coloured avatar with their initials |
| **People** | Follow others, browse followers and following, see suggestions, and search by name, workplace or country |
| **Accounts** | Sign up, log in with a username or email, and change or reset a password |

| Feed | Profile | People |
| --- | --- | --- |
| ![Feed](docs/screenshots/feed.jpg) | ![Profile](docs/screenshots/profile.jpg) | ![People](docs/screenshots/people.jpg) |

## Engineering highlights

- **Efficient feeds.** Authors, reaction counts, comment counts and the reader's own reactions are loaded with each page of posts in a single query, using `select_related`, `Count` and `Exists`, which avoids an N+1 problem.
- **Server-side permissions.** Member pages require a login, and only the author can edit or delete a post or comment. Shared mixins enforce this in the views, so hiding a button is never the only safeguard.
- **Safe state changes.** Reactions and follows accept only CSRF-protected POST requests, and redirects are checked so they cannot send a member to another site.
- **Validated uploads.** Profile photos must be real images of 5 MB or less.
- **Reusable code.** Post and comment reactions share one class-based view, and post cards, avatars and pagination are shared templates.
- **Production safeguards.** Key settings come from environment variables. With debug off, the app will not start without a secret key, and the demo data command refuses to run.
- **Accessible details.** Reaction buttons expose their state and count to screen readers, and the styles respect the reduced-motion setting.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django 5.2 |
| Authentication | django-allauth |
| Frontend | Django templates, Bootstrap 5, custom CSS, a little plain JavaScript |
| Forms and media | django-crispy-forms, Pillow, django-countries |
| Database | SQLite |

## Data model

```mermaid
erDiagram
    USER ||--|| USERPROFILE : has
    USER ||--o{ POST : writes
    USER ||--o{ COMMENT : writes
    POST ||--o{ COMMENT : receives
    USER }o--o{ USERPROFILE : follows
    USER }o--o{ POST : "likes or dislikes"
    USER }o--o{ COMMENT : "likes or dislikes"
```

A profile is created automatically for every new account.

## Getting started

You need Python 3.10 or newer. No other configuration is required to run Lynk locally.

**1. Get the code and create a virtual environment**

```
git clone https://github.com/Britisha26/Lynk.git
cd Lynk
python -m venv .venv
```

**2. Activate it**

```
.venv\Scripts\activate
```

On macOS or Linux, use `source .venv/bin/activate` instead.

**3. Install, set up and run**

```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Then open http://127.0.0.1:8000/.

`seed_demo` is optional and fills the site with fictional people and posts. To explore as one of them, log in as `mira` with the `DEMO_PASSWORD` from [seed_demo.py](social/management/commands/seed_demo.py). That password is public, so use the demo data only on your own computer.

## Tests

```
python manage.py test
```

The 20 tests cover posting, commenting, reactions, follows, search, photo uploads, permissions, redirect safety and the sign-up and password reset flows. Two of them crawl the site, signed in and signed out, and check that every internal link they find loads.

## Documentation

- [Project guide](docs/project-guide.md): folders, data, pages and design
- [Deployment guide](docs/deployment.md): settings and steps for going live

All people and stories in the demo data are fictional.
