from datetime import date, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from social.models import Comment, Post

# For the made-up members below, on a local machine only.
DEMO_PASSWORD = 'lynk-demo-2026'

# username, name, class, works at, previously at, country, birthday, bio
MEMBERS = [
    ('mira', 'Mira Okonjo', 2012, 'Fernway Systems', 'Quillstone Labs', 'NG', (1990, 4, 12), 'Product lead. Started in testing and never stopped breaking things.'),
    ('elias', 'Elias Varga', 2016, 'Tidemark Robotics', '', 'PT', (1994, 11, 3), 'I build robot arms that are gentle with fruit.'),
    ('dalia', 'Dr. Dalia Renn', 1998, 'Harrow Lane Institute', 'Coppergate Materials', 'DE', (1976, 2, 27), 'Professor of materials science. Office hours never really end.'),
    ('arjo', 'Arjo Kessel', 2019, 'Bluebarn Energy', '', 'NL', (1997, 7, 19), 'Wind farm planning by day, sourdough by night.'),
    ('tamsin', 'Tamsin Brook', 2015, 'Marrowby Studio', 'Pinecone Press', 'GB', (1993, 9, 8), 'Illustrator and occasional teacher.'),
    ('nilo', 'Nilo Santacruz', 2020, 'Lanternfish Games', '', 'PH', (1998, 1, 30), 'Gameplay programmer. Ask me about frame timing.'),
    ('ines', 'Ines Halvorsen', 2008, 'Northpier Health', 'Oakwell Clinic Group', 'NO', (1986, 6, 14), 'Runs a data team that helps hospitals plan staffing.'),
    ('kavi', 'Kavi Dorrance', 2022, 'Peppermill Analytics', '', 'IN', (2000, 12, 5), 'Two years into my first job and full of questions.'),
]

# author, days ago, text, liked by, disliked by, [(comment author, text, liked by)]
POSTS = [
    ('kavi', 0.1, 'I have my first performance review next week. What do you wish you had known before yours?', 'mira ines tamsin', '', [
        ('mira', 'Bring your own list of what you shipped. Nobody remembers February.', 'kavi ines elias'),
        ('ines', 'Ask what “great” looks like for the next six months, and write down the answer.', 'kavi')]),
    ('elias', 0.6, 'Tidemark Robotics is hiring two controls engineers in Lisbon. Junior is fine if you like hardware. Reply here and I will tell you what the work is really like.', 'arjo nilo kavi mira', '', [
        ('nilo', 'Would you consider someone coming from game physics?', 'elias')]),
    ('dalia', 1.2, 'I am updating the second-year lab course. Graduates: which experiment taught you the most, and which one was a waste of an afternoon?', 'elias ines tamsin arjo', '', [
        ('elias', 'The tensile testing one. I still think about it when a gripper fails.', 'dalia'),
        ('arjo', 'Waste of an afternoon: copying the same graph by hand three times.', 'elias kavi')]),
    ('tamsin', 2, 'Finished a picture book about a lighthouse that is afraid of the dark. It took fourteen months and one very patient editor.', 'mira dalia ines nilo kavi elias', '', [
        ('dalia', 'My niece needs this immediately.', 'tamsin')]),
    ('arjo', 3.1, 'Unpopular opinion: open-plan offices are fine if everyone gets two library days a week.', 'tamsin', 'mira nilo ines', [
        ('nilo', 'Counterpoint: five library days.', 'mira ines tamsin')]),
    ('nilo', 4.5, 'Our small game reached ten thousand players this weekend. We fixed the save bug at 3 a.m. and nobody noticed, which is the best outcome.', 'elias kavi tamsin arjo', '', []),
    ('ines', 6, 'Moving from engineer to manager: the hardest part was accepting that a day of conversations counts as work.', 'mira dalia kavi', '', [
        ('mira', 'It took me a year to stop opening the code editor out of guilt.', 'ines')]),
    ('mira', 7.3, 'Is anyone from the class of 2012 around in Lagos this month? I would like to get a dinner going.', 'dalia', '', []),
    ('kavi', 9, 'I wrote my first useful SQL window function today. I understand the hype now.', 'ines nilo', '', []),
    ('elias', 11, 'If you are moving to Portugal, start the paperwork earlier than you think. Then start it a month before that.', 'arjo tamsin', '', []),
    ('dalia', 14, 'Reading recommendations for a long train journey? No materials science, please. I am on holiday.', 'tamsin ines', '', [
        ('tamsin', 'Anything with a map printed inside the cover.', 'dalia arjo')]),
    ('tamsin', 18, 'I am running a free online sketching hour on Thursday evening. Bring a pencil and low expectations.', 'kavi dalia mira', '', []),
]

FOLLOWS = {
    'mira': 'ines kavi dalia', 'elias': 'mira dalia arjo nilo', 'dalia': 'elias tamsin',
    'arjo': 'elias ines', 'tamsin': 'dalia mira nilo', 'nilo': 'elias tamsin',
    'ines': 'mira dalia', 'kavi': 'mira ines elias dalia nilo',
}


class Command(BaseCommand):
    help = 'Fill a local database with made-up members, posts and comments.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='first delete ALL posts and comments, and every account that is not a superuser')

    @transaction.atomic
    def handle(self, *args, reset, **options):
        if not settings.DEBUG:
            raise CommandError('Refusing to run with DEBUG off: the demo password is public.')
        User = get_user_model()
        if reset:
            Post.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
        if User.objects.filter(username__in=[m[0] for m in MEMBERS]).exists():
            raise CommandError('Some demo members already exist. Use --reset to start over.')

        users = {}
        for username, name, batch, now, before, country, birthday, bio in MEMBERS:
            user = User.objects.create_user(username, f'{username}@example.com', DEMO_PASSWORD)
            profile = user.profile
            profile.name, profile.batch, profile.bio = name, batch, bio
            profile.currentlyworking, profile.prevworked = now, before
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
        self.stdout.write(self.style.SUCCESS(f'Added {len(MEMBERS)} members and {len(POSTS)} posts.'))
