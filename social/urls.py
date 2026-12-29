from django.urls import path

from . import views

urlpatterns = [
    path('', views.Feed.as_view(), name='feed-page'),
    path('personalfeed/<int:pk>', views.FollowingFeed.as_view(), name='followers-feed'),
    path('post/<int:pk>/', views.PostInfo.as_view(), name='post-info'),
    path('post/edit/<int:pk>/', views.PostEdit.as_view(), name='post-edit'),
    path('post/delete/<int:pk>/', views.PostDelete.as_view(), name='post-delete'),
    path('post/<int:pk>/like/', views.PostReaction.as_view(add='likes', drop='dislikes'), name='like'),
    path('post/<int:pk>/dislike/', views.PostReaction.as_view(add='dislikes', drop='likes'), name='dislike'),
    path('post/<int:post_pk>/comment/edit/<int:pk>/', views.CommentEdit.as_view(), name='comment-edit'),
    path('post/<int:post_pk>/comment/delete/<int:pk>/', views.CommentDelete.as_view(), name='comment-delete'),
    path('post/<int:post_pk>/comment/<int:pk>/like/',
         views.CommentReaction.as_view(add='comment_likes', drop='comment_dislikes'), name='comment-like'),
    path('post/<int:post_pk>/comment/<int:pk>/dislike/',
         views.CommentReaction.as_view(add='comment_dislikes', drop='comment_likes'), name='comment-dislike'),
    path('profile/<int:pk>/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/<int:pk>/', views.ProfileEditView.as_view(), name='profile-edit'),
    path('profile/<int:pk>/followers/', views.Followers.as_view(), name='followers'),
    path('profile/<int:pk>/following/', views.Following.as_view(), name='following'),
    path('profile/<int:pk>/followers/add', views.AddFollower.as_view(), name='add-follower'),
    path('profile/<int:pk>/followers/remove', views.RemoveFollower.as_view(), name='remove-follower'),
    path('search/', views.ProfileSearch.as_view(), name='profile-search'),
]
