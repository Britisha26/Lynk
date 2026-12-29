from datetime import date, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from social.models import Comment, Post

# For the made-up people below, on a local machine only.
DEMO_PASSWORD = 'lynk-demo-2026'

# username, name, days since joining, works at, previously at, country, birthday, bio
PEOPLE = [
    ('mira', 'Mira Okonjo', 640, 'Fernway Systems', 'Quillstone Labs', 'NG', (1990, 4, 12), 'I will travel an hour for good pepper soup. Ask me where.'),
    ('elias', 'Elias Varga', 580, 'Tidemark Robotics', '', 'PT', (1994, 11, 3), 'I build small robots and film them falling over.'),
    ('dalia', 'Dalia Renn', 510, 'Harrow Lane Books', 'Coppergate Library', 'DE', (1976, 2, 27), 'Night trains, long books, window seats.'),
    ('arjo', 'Arjo Kessel', 430, 'Bluebarn Energy', '', 'NL', (1997, 7, 19), 'Sourdough, bikes and weather complaints.'),
    ('tamsin', 'Tamsin Brook', 390, 'Marrowby Studio', 'Pinecone Press', 'GB', (1993, 9, 8), 'I draw birds. Sometimes the birds wear hats.'),
    ('nilo', 'Nilo Santacruz', 300, 'Lanternfish Games', '', 'PH', (1998, 1, 30), 'Making tiny games after midnight.'),
    ('ines', 'Ines Halvorsen', 220, 'Northpier Health', 'Oakwell Clinic Group', 'NO', (1986, 6, 14), 'Cold water swimmer. The soup afterwards is the point.'),
    ('kavi', 'Kavi Dorrance', 95, 'Peppermill Records', '', 'IN', (2000, 12, 5), 'One new album every Friday. No skipping.'),
]

# author, days ago, text, liked by, disliked by, [(comment author, text, liked by)]
POSTS = [
    ('kavi', 0.1, 'Friday album time. I need something I have never heard before. Any genre, no greatest hits.', 'mira ines tamsin', '', [
        ('mira', 'Anything with a talking drum on it. Start loud.', 'kavi ines elias'),
        ('ines', 'Norwegian folk recorded in an empty water tank. I am serious.', 'kavi')]),
    ('elias', 0.6, 'The robot can now climb stairs. It cannot come back down. We live with the choices we make.', 'arjo nilo kavi mira', '', [
        ('nilo', 'That is not a bug, that is an upstairs robot.', 'elias')]),
    ('dalia', 1.2, 'Eleven hours on a night train, one book finished, one stranger who shared their plums with me. A very good day.', 'elias ines tamsin arjo', '', [
        ('elias', 'What was the book?', 'dalia'),
        ('arjo', 'What kind of plums?', 'elias kavi')]),
    ('tamsin', 2, 'Drew a heron in a raincoat this morning. He looks like he is late for a meeting he did not want to go to.', 'mira dalia ines nilo kavi elias', '', [
        ('dalia', 'I have worked with this heron.', 'tamsin')]),
    ('arjo', 3.1, 'Unpopular opinion: cold pizza is better than hot pizza.', 'tamsin', 'mira nilo ines', [
        ('nilo', 'I am telling everyone you said this.', 'mira ines tamsin')]),
    ('nilo', 4.5, 'My tiny game about a lost sock reached ten thousand players this weekend. The sock is still lost.', 'elias kavi tamsin arjo', '', []),
    ('ines', 6, 'Water was four degrees this morning. I made a sound I have never made before. Going again tomorrow.', 'mira dalia kavi', '', [
        ('mira', 'I got cold reading this.', 'ines')]),
    ('mira', 7.3, 'Is anyone around in Lagos this weekend? I want to try the new place by the market and I refuse to order only one thing.', 'dalia', '', []),
    ('kavi', 9, 'Found a box of cassettes at a flea market. Side A is jazz. Side B is somebody practising the same song for forty minutes. I love them.', 'ines nilo', '', []),
    ('elias', 11, 'Best place in Lisbon to watch the sunset? Wrong answers are also welcome.', 'arjo tamsin', '', []),
    ('dalia', 14, 'Looking for a book for a long journey. No detectives, please. I need a rest from detectives.', 'tamsin ines', '', [
        ('tamsin', 'Anything with a map printed inside the cover.', 'dalia arjo')]),
    ('tamsin', 18, 'Free online sketching hour on Thursday evening. Bring a pencil and low expectations.', 'kavi dalia mira', '', []),
]

FOLLOWS = {
    'mira': 'ines kavi dalia', 'elias': 'mira dalia arjo nilo', 'dalia': 'elias tamsin',
    'arjo': 'elias ines', 'tamsin': 'dalia mira nilo', 'nilo': 'elias tamsin',
    'ines': 'mira dalia', 'kavi': 'mira ines elias dalia nilo',
}


class Command(BaseCommand):
    help = 'Fill a local database with made-up people, posts and comments.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='first delete the made-up people below, with their posts and comments; other accounts are kept')

    @transaction.atomic
    def handle(self, *args, reset, **options):
        if not settings.DEBUG:
            raise CommandError('Refusing to run with DEBUG off: the demo password is public.')
        User = get_user_model()
        if reset:
            User.objects.filter(username__in=[p[0] for p in PEOPLE], email__endswith='@example.com').delete()
        if User.objects.filter(username__in=[p[0] for p in PEOPLE]).exists():
            raise CommandError('Some of the demo people already exist. Use --reset to start over.')

        users = {}
        for username, name, days, works, before, country, birthday, bio in PEOPLE:
            user = User.objects.create_user(username, f'{username}@example.com', DEMO_PASSWORD,
                                            date_joined=timezone.now() - timedelta(days=days))
            profile = user.profile
            profile.name, profile.bio = name, bio
            profile.currentlyworking, profile.prevworked = works, before
            profile.location, profile.birthday = country, date(*birthday)
            profile.save()
            users[username] = user

        def named(names):
            return [users[name] for name in names.split()]

        for follower, followed in FOLLOWS.items():
            for user in named(followed):
                user.profile.followers.add(users[follower])

        now = timezone.now()
        for author, days, body, likes, dislikes, comments in POSTS:
            posted = now - timedelta(days=days)
            post = Post.objects.create(author=users[author], body=body, created_on=posted)
            post.likes.set(named(likes))
            post.dislikes.set(named(dislikes))
            for i, (commenter, text, comment_likes) in enumerate(comments, 1):
                comment = Comment.objects.create(
                    post=post, author=users[commenter], comment=text, created_on=posted + timedelta(minutes=25 * i))
                comment.comment_likes.set(named(comment_likes))
        self.stdout.write(self.style.SUCCESS(f'Added {len(PEOPLE)} people and {len(POSTS)} posts.'))
