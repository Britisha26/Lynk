from django.contrib import admin

from .models import Comment, Post, UserProfile


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'author', 'created_on']
    search_fields = ['body', 'author__username']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'author', 'post', 'created_on']
    search_fields = ['comment', 'author__username']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'user', 'batch', 'location']
    search_fields = ['name', 'user__username']
