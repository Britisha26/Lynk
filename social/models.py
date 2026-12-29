from django.db import models
from django.utils import timezone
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

class Comment(models.Model):
    comment=models.TextField()
    created_on= models.DateTimeField(default=timezone.now)
    author=models.ForeignKey(User,on_delete=models.CASCADE)
    post=models.ForeignKey('Post',on_delete=models.CASCADE)
    comment_likes=models.ManyToManyField(User,blank=True,related_name='comment_likes')
    comment_dislikes=models.ManyToManyField(User,blank=True,related_name='comment_dislikes')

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
    

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
	if created:
		UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
	instance.profile.save()


    
