from django.urls import path
from .views import PostPage,FollowingPostPage,PostInfo,PostEdit,PostDelete,CommentDelete,CommentEdit
from .views import ProfileView,ProfileEditView,AddFollower,RemoveFollower,AddLike,DisLike,ProfileSearch


urlpatterns=[
    path('',PostPage.as_view(), name='feed-page'),
    path('personalfeed/<int:pk>',FollowingPostPage.as_view(),name='followers-feed'),
    path('post/<int:pk>/',PostInfo.as_view(), name='post-info'),
    path('post/edit/<int:pk>/',PostEdit.as_view(), name='post-edit'),
    path('post/delete/<int:pk>/',PostDelete.as_view(), name='post-delete'),
    path('post/<int:pk>/like/',AddLike.as_view(), name='like'),
    path('post/<int:pk>/dislike/',DisLike.as_view(), name='dislike'),
    path('post/<int:post_pk>/comment/delete/<int:pk>/',CommentDelete.as_view(), name='comment-delete'),
    path('post/<int:post_pk>/comment/edit/<int:pk>/',CommentEdit.as_view(),name='comment-edit'),
    path('profile/<int:pk>/', ProfileView.as_view(), name='profile'),
    path('profile/edit/<int:pk>/', ProfileEditView.as_view(), name='profile-edit'),
    path('profile/<int:pk>/followers/add', AddFollower.as_view(), name='add-follower'),
    path('profile/<int:pk>/followers/remove', RemoveFollower.as_view(), name='remove-follower'),
    path('search/',ProfileSearch.as_view(),name='profile-search')

]

