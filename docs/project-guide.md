# How the project is organised

## Folders

| Path | What it holds |
| --- | --- |
| `Lynk/` | Settings, the main URL list and static file versioning |
| `landing/` | The home page, plus the page frame and menu every page uses |
| `social/` | Posts, comments, profiles, follows, search and the tests |
| `templates/account/` | Sign up, log in and password pages |
| `templates/includes/` | Shared pieces: post card, avatar, reactions, page links |
| `static/` | `style.css`, the logo, the tab icon and `site.js` |
| `media/` | Uploaded profile photos (kept out of git) |

## Data

The models are in `social/models.py`.

- **Post:** text, author, date, likes and dislikes.
- **Comment:** text, author, date, the post it belongs to, likes and dislikes.
- **UserProfile:** one per account, created automatically at sign-up. Holds the name, bio, work, birthday, country, photo and followers.

`UserProfile.batch` is left over from an earlier version of the site. Nothing shows it any more.

## Pages

| Address | Page |
| --- | --- |
| `/` | Home |
| `/social/` | Lynk Feed: everyone's posts |
| `/social/personalfeed/<id>` | Your Feed: posts from people you follow |
| `/social/post/<id>/` | One post and its comments |
| `/social/profile/<id>/` | A profile |
| `/social/search/` | People, and search results |
| `/accounts/login/`, `/accounts/signup/` | Log in, sign up |
| `/admin/` | Django admin |

Everything under `/social/` needs you to be logged in. Only the author can edit or delete a post or comment.

## Design

All styling is in `static/style.css`.

- **Colours:** navy to purple, set once as `--lynk-gradient`.
- **Spacing:** the variables `--s4` to `--s64`. Use these for new spacing so the pages stay even.
- **Buttons:** the `b1` class.
- **Fonts:** Abril Fatface for headings, Playball for the Lynk name, Roboto for the rest.

## Sample data

`python manage.py seed_demo` adds the made-up people. `python manage.py seed_demo --reset` replaces them and their posts, and keeps every other account.

To use the admin, make yourself an admin account with `python manage.py createsuperuser`.
