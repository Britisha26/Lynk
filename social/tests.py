import re
import shutil
import tempfile
from io import BytesIO, StringIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Comment, Post


def png():
    data = BytesIO()
    Image.new('RGB', (20, 20), 'purple').save(data, 'PNG')
    return SimpleUploadedFile('me.png', data.getvalue(), 'image/png')


@override_settings(DEBUG=True, PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class LynkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with override_settings(DEBUG=True):
            call_command('seed_demo', verbosity=0, stdout=StringIO())
        cls.mira = User.objects.get(username='mira')
        cls.elias = User.objects.get(username='elias')
        cls.post_ = Post.objects.filter(author=cls.mira).first()
        cls.other = Post.objects.filter(author=cls.elias, comment__isnull=False).first()

    def setUp(self):
        self.client.force_login(self.mira)

    def crawl(self, start):
        """Follow every internal link and check that each page and file loads."""
        seen, queue = set(), [start]
        while queue:
            url = queue.pop().split('#')[0]
            if url in seen or not url.startswith('/') or url.startswith('/admin'):
                continue
            seen.add(url)
            if url.startswith(settings.STATIC_URL):
                self.assertTrue(finders.find(url[len(settings.STATIC_URL):].split('?')[0]), url)
                continue
            response = self.client.get(url, follow=True)
            self.assertEqual(response.status_code, 200, url)
            html = response.content.decode()
            queue += [u.replace('&amp;', '&') for u in re.findall(r'(?:href|src)="([^"]+)"', html)]
        return seen

    def test_every_link_works_signed_in(self):
        self.assertGreater(len(self.crawl('/')), 45)

    def test_every_link_works_signed_out(self):
        self.client.logout()
        self.assertIn(reverse('account_reset_password'), self.crawl('/'))

    def test_member_pages_need_sign_in(self):
        self.client.logout()
        pk = self.mira.pk
        for name, args in [('feed-page', []), ('followers-feed', [pk]), ('profile-search', []), ('profile', [pk]),
                           ('followers', [pk]), ('post-info', [self.post_.pk]), ('post-edit', [self.post_.pk])]:
            url = reverse(name, args=args)
            self.assertRedirects(self.client.get(url), f'{reverse("account_login")}?next={url}')

    def test_post_from_both_feeds(self):
        for name, args in [('feed-page', []), ('followers-feed', [self.mira.pk])]:
            self.assertRedirects(self.client.post(reverse(name, args=args), {'body': f'via {name}'}), reverse('feed-page'))
            self.assertTrue(Post.objects.filter(body=f'via {name}', author=self.mira).exists())
        self.assertContains(self.client.post(reverse('feed-page'), {'body': ' '}), 'This field is required')

    def test_following_feed_only_shows_followed(self):
        posts = self.client.get(reverse('followers-feed', args=[self.mira.pk])).context['page_obj']
        self.assertEqual({p.author.username for p in posts}, {'ines', 'kavi', 'dalia'})

    def test_newest_posts_first(self):
        dates = [p.created_on for p in self.client.get(reverse('feed-page')).context['page_obj']]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_edit_and_delete_own_post_only(self):
        self.client.post(reverse('post-edit', args=[self.post_.pk]), {'body': 'changed'})
        self.post_.refresh_from_db()
        self.assertEqual(self.post_.body, 'changed')
        for name in ['post-edit', 'post-delete']:
            self.assertEqual(self.client.post(reverse(name, args=[self.other.pk]), {'body': 'x'}).status_code, 403)
        self.client.post(reverse('post-delete', args=[self.post_.pk]))
        self.assertFalse(Post.objects.filter(pk=self.post_.pk).exists())

    def test_comment_lifecycle(self):
        self.client.post(reverse('post-info', args=[self.other.pk]), {'comment': 'hi'})
        comment = Comment.objects.get(comment='hi')
        args = [self.other.pk, comment.pk]
        self.client.post(reverse('comment-edit', args=args), {'comment': 'hello'})
        comment.refresh_from_db()
        self.assertEqual(comment.comment, 'hello')
        self.client.force_login(self.elias)
        self.assertEqual(self.client.post(reverse('comment-delete', args=args)).status_code, 403)
        self.client.force_login(self.mira)
        self.client.post(reverse('comment-delete', args=args))
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())

    def test_reactions_toggle_and_exclude_each_other(self):
        post = Post.objects.create(author=self.elias, body='x')
        comment = Comment.objects.create(author=self.elias, post=post, comment='y')
        for item, likes, dislikes, prefix, args in [
            (post, post.likes, post.dislikes, '', [post.pk]),
            (comment, comment.comment_likes, comment.comment_dislikes, 'comment-', [post.pk, comment.pk]),
        ]:
            for action, expected in [('like', (1, 0)), ('dislike', (0, 1)), ('dislike', (0, 0)), ('like', (1, 0)), ('like', (0, 0))]:
                self.client.post(reverse(prefix + action, args=args))
                self.assertEqual((likes.count(), dislikes.count()), expected)

    def test_redirect_stays_on_site(self):
        url = reverse('like', args=[self.other.pk])
        self.assertRedirects(self.client.post(url, {'next': 'https://evil.example/'}), self.other.get_absolute_url())
        self.assertRedirects(self.client.post(url, {'next': '/social/'}), '/social/')

    def test_follow_unfollow(self):
        followers = self.elias.profile.followers
        self.client.post(reverse('add-follower', args=[self.elias.pk]))
        self.assertIn(self.mira, followers.all())
        self.client.post(reverse('remove-follower', args=[self.elias.pk]))
        self.assertNotIn(self.mira, followers.all())
        self.client.post(reverse('add-follower', args=[self.mira.pk]))
        self.assertNotIn(self.mira, self.mira.profile.followers.all())

    def test_profile_keeps_signed_in_user_in_navbar(self):
        response = self.client.get(self.elias.profile.get_absolute_url())
        self.assertEqual(response.context['user'], self.mira)
        self.assertContains(response, 'Follow</button>')

    def test_search(self):
        def names(query):
            page = self.client.get(reverse('profile-search'), {'query': query}).context['page_obj']
            return {p.user.username for p in page}
        self.assertEqual(names('varga'), {'elias'})
        self.assertEqual(names('@mira'), {'mira'})
        self.assertEqual(names('Portugal'), {'elias'})
        self.assertEqual(names('northpier'), {'ines'})
        self.assertEqual(names('zzz'), set())
        self.assertEqual(len(names('')), 8)

    def test_photo_upload_and_removal(self):
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media, ignore_errors=True)
        url = reverse('profile-edit', args=[self.mira.pk])
        data = {'name': 'Mira Okonjo', 'location': 'NG', 'birthday': '1990-04-12'}
        with override_settings(MEDIA_ROOT=media):
            self.assertRedirects(self.client.post(url, {**data, 'picture': png()}), self.mira.profile.get_absolute_url())
            profile = type(self.mira.profile).objects.get(pk=self.mira.pk)
            self.assertTrue(Path(media, profile.picture.name).exists())
            self.assertContains(self.client.get(profile.get_absolute_url()), profile.photo_url)
            self.assertContains(self.client.get(url), 'value="1990-04-12"')
            self.client.post(url, {**data, 'remove_photo': 'on'})
            profile.refresh_from_db()
            self.assertEqual(profile.photo_url, '')
            bad = SimpleUploadedFile('x.png', b'not an image', 'image/png')
            self.assertContains(self.client.post(url, {**data, 'picture': bad}), 'Upload a valid image')
        self.assertEqual(self.client.get(reverse('profile-edit', args=[self.elias.pk])).status_code, 403)

    def test_account_pages_outside_the_menus(self):
        for name in ['socialaccount_connections', 'account_logout', 'account_reset_password', 'account_inactive',
                     'account_email_verification_sent', 'socialaccount_login_cancelled', 'socialaccount_login_error',
                     'account_reset_password_from_key_done', 'account_reauthenticate']:
            self.assertEqual(self.client.get(reverse(name), follow=True).status_code, 200, name)

    def test_stylesheet_address_changes_with_the_file(self):
        self.assertRegex(self.client.get('/').content.decode(), r'/static/style\.css\?v=\d+')

    def test_reseeding_keeps_real_accounts(self):
        real = User.objects.create_user('real', 'real@mail.test', 'x')
        Post.objects.create(author=real, body='mine')
        call_command('seed_demo', reset=True, stdout=StringIO())
        self.assertTrue(Post.objects.filter(author=real, body='mine').exists())
        self.assertEqual(User.objects.filter(username='mira').count(), 1)

    def test_missing_pages_are_404(self):
        for name in ['post-info', 'profile', 'followers']:
            self.assertEqual(self.client.get(reverse(name, args=[99999])).status_code, 404)

    def test_sign_up_sign_out_and_reset_password(self):
        self.client.logout()
        password = 'a-long-Passphrase-9'
        response = self.client.post(reverse('account_signup'), {
            'email': 'new@example.com', 'username': 'newbie', 'password1': password, 'password2': password})
        self.assertRedirects(response, reverse('feed-page'))
        self.assertContains(self.client.get(reverse('profile', args=[User.objects.get(username='newbie').pk])), 'newbie')
        self.assertRedirects(self.client.post(reverse('account_logout')), reverse('index'))
        self.assertRedirects(self.client.post(reverse('account_login'), {'login': 'new@example.com', 'password': password}), reverse('feed-page'))
        self.client.logout()
        mail.outbox.clear()
        self.client.post(reverse('account_reset_password'), {'email': 'new@example.com'})
        link = re.search(r'http://[^/]+(/\S+)', mail.outbox[0].body)[1]
        self.assertContains(self.client.get(link, follow=True), 'password1')

    @override_settings(DEBUG=False)
    def test_seed_refuses_in_production(self):
        with self.assertRaises(CommandError):
            call_command('seed_demo')
