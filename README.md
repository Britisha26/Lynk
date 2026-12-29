<p align="center"><img src="static/favicon.svg" width="96" alt="Lynk logo: a lynx"></p>

<h1 align="center">Lynk</h1>

<p align="center">A social network built with Django. Share what's on your mind, follow people you like and join the conversation.</p>

![The Lynk home page](docs/screenshots/home.jpg)

## Features

- **Posts:** write, edit and delete your own posts.
- **Comments:** reply to any post, and edit or delete your replies.
- **Reactions:** like or dislike posts and comments.
- **Two feeds:** Lynk Feed shows everyone, Your Feed shows the people you follow.
- **Profiles:** a photo, a bio, where you work and where you are. Without a photo, you get your initials on a coloured circle.
- **People:** follow others, see who follows whom, and search by name, workplace or country.
- **Accounts:** sign up, log in with a username or email, and reset or change your password.
- **Phones too:** every page adapts to small screens.

| Feed | Profile | People |
| --- | --- | --- |
| ![Feed](docs/screenshots/feed.jpg) | ![Profile](docs/screenshots/profile.jpg) | ![People](docs/screenshots/people.jpg) |

## Built with

Python, Django 5.2, django-allauth, Bootstrap 5, django-crispy-forms, SQLite, and hand-written CSS.

## Run it on your computer

You need Python 3.10 or newer.

```
git clone https://github.com/Britisha26/Lynk.git
cd Lynk
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

On macOS or Linux, activate with `source .venv/bin/activate` instead.

Then open http://127.0.0.1:8000/.

`seed_demo` is optional. It fills the site with made-up people and posts. To look around as one of them, log in as `mira` with the `DEMO_PASSWORD` from [seed_demo.py](social/management/commands/seed_demo.py). Only use it on your own computer, because that password is public.

## Run the tests

```
python manage.py test
```

## More

- [How the project is organised](docs/project-guide.md): folders, data, pages and design
- [Settings and going live](docs/deployment.md)

The people and stories in this project are made up.
