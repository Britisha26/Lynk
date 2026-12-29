from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import Truncator
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django_countries.fields import CountryField

class Post(models.Model):
    body= models.TextField()
    created_on= models.DateTimeField(default=timezone.now)
    author=models.ForeignKey(User,on_delete=models.CASCADE)
    likes = models.ManyToManyField(User, blank=True, related_name='likes')
    dislikes = models.ManyToManyField(User, blank=True, related_name='dislikes')

    class Meta:
        ordering = ['-created_on', '-pk']

    def __str__(self):
        return Truncator(self.body).chars(60)

    def get_absolute_url(self):
        return reverse('post-info', kwargs={'pk': self.pk})

class Comment(models.Model):
    comment=models.TextField()
    created_on= models.DateTimeField(default=timezone.now)
    author=models.ForeignKey(User,on_delete=models.CASCADE)
    post=models.ForeignKey('Post',on_delete=models.CASCADE)
    comment_likes=models.ManyToManyField(User,blank=True,related_name='comment_likes')
    comment_dislikes=models.ManyToManyField(User,blank=True,related_name='comment_dislikes')

    class Meta:
        ordering = ['created_on', 'pk']

    def __str__(self):
        return Truncator(self.comment).chars(60)

class UserProfile(models.Model):
    user=models.OneToOneField(User, primary_key=True, verbose_name='user', related_name='profile', on_delete=models.CASCADE)
    name=models.CharField(max_length=30, blank=True, null=True)
    currentlyworking=models.TextField(blank=True, null=True)
    prevworked=models.TextField(blank=True, null=True)
    bio=models.TextField(max_length=500,blank=True, null=True )
    batch=models.SmallIntegerField(blank=True,null=True,help_text="Eg. 2020")
    birthday=models.DateField(blank=True, null=True)
    email=models.EmailField(unique=True,blank=True, null=True)
    location=CountryField(default="IN")
    picture = models.ImageField(upload_to='uploads/profile_pictures', default='uploads/profile_pictures/default.png', blank=True)
    followers=models.ManyToManyField(User,blank=True,related_name='followers')

    def __str__(self):
        return self.display_name

    def get_absolute_url(self):
        return reverse('profile', kwargs={'pk': self.pk})

    @property
    def display_name(self):
        return self.name or self.user.username

    @property
    def initials(self):
        words = [w for w in self.display_name.split() if not w.endswith('.')] or [self.user.username]
        return ''.join(word[0] for word in words[:2]).upper()

    @property
    def colour(self):
        """Index of the avatar background colour, stable for each member."""
        return self.pk % 6

    @property
    def photo_url(self):
        """URL of an uploaded photo, or '' when the member has none."""
        if not self.picture or self.picture.name == self._meta.get_field('picture').default:
            return ''
        return self.picture.url


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        UserProfile.objects.get_or_create(user=instance)
