from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.db.models import Count, Exists, OuterRef, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from django_countries import countries

from .forms import CommentForm, PostForm, ProfileForm
from .models import Comment, Post, UserProfile

PAGE_SIZE = 10


def posts_for(user):
    """Posts with the counts and flags the post card needs, in one query."""
    return Post.objects.select_related('author__profile').annotate(
        like_count=Count('likes', distinct=True),
        dislike_count=Count('dislikes', distinct=True),
        comment_count=Count('comment', distinct=True),
        liked=Exists(Post.likes.through.objects.filter(post=OuterRef('pk'), user=user)),
        disliked=Exists(Post.dislikes.through.objects.filter(post=OuterRef('pk'), user=user)),
    ).order_by('-created_on', '-pk')  # explicit: Meta.ordering is dropped once counts group the query


def members():
    return UserProfile.objects.select_related('user').annotate(
        follower_count=Count('followers', distinct=True)
    ).filter(user__is_active=True).order_by('name', 'user__username')


def redirect_back(request, fallback):
    """Return to the page the form was on, refusing links to other sites."""
    target = request.POST.get('next', '')
    if not url_has_allowed_host_and_scheme(target, {request.get_host()}, request.is_secure()):
        target = fallback
    return HttpResponseRedirect(target)


class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user == self.get_object().author


# Feeds

class Feed(LoginRequiredMixin, CreateView):
    """A page of posts with a form for writing a new one."""
    form_class = PostForm
    template_name = 'social/feed.html'
    success_url = reverse_lazy('feed-page')

    def get_posts(self):
        return posts_for(self.request.user)

    def get_context_data(self, **kwargs):
        page = Paginator(self.get_posts(), PAGE_SIZE).get_page(self.request.GET.get('page'))
        me = self.request.user
        suggestions = members().exclude(user=me).exclude(followers=me).order_by('-follower_count', 'name')[:4]
        return super().get_context_data(page_obj=page, suggestions=suggestions, **kwargs)

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Your post is live.')
        return super().form_valid(form)


class FollowingFeed(Feed):
    template_name = 'social/feedfollowers.html'

    def get_posts(self):
        me = self.request.user
        followed = UserProfile.objects.filter(followers=me).values('user')
        return posts_for(me).filter(author__in=followed)


# Posts

class PostInfo(LoginRequiredMixin, CreateView):
    """One post, its comments and a form for adding a comment."""
    form_class = CommentForm
    template_name = 'social/postinfo.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.post_shown = get_object_or_404(posts_for(request.user), pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        me = self.request.user
        comments = Comment.objects.filter(post=self.post_shown).select_related('author__profile').annotate(
            like_count=Count('comment_likes', distinct=True),
            dislike_count=Count('comment_dislikes', distinct=True),
            liked=Exists(Comment.comment_likes.through.objects.filter(comment=OuterRef('pk'), user=me)),
            disliked=Exists(Comment.comment_dislikes.through.objects.filter(comment=OuterRef('pk'), user=me)),
        ).order_by('created_on', 'pk')
        return super().get_context_data(post=self.post_shown, comments=comments, **kwargs)

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.post = self.post_shown
        return super().form_valid(form)

    def get_success_url(self):
        return f'{self.post_shown.get_absolute_url()}#comment-{self.object.pk}'


class PostEdit(AuthorRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'social/postedit.html'


class PostDelete(AuthorRequiredMixin, DeleteView):
    model = Post
    template_name = 'social/postdelete.html'
    success_url = reverse_lazy('feed-page')

    def form_valid(self, form):
        messages.success(self.request, 'Post deleted.')
        return super().form_valid(form)


class CommentOwnerMixin(AuthorRequiredMixin):
    def get_queryset(self):
        return Comment.objects.filter(post=self.kwargs['post_pk'])

    def get_success_url(self):
        return reverse('post-info', kwargs={'pk': self.kwargs['post_pk']})


class CommentEdit(CommentOwnerMixin, UpdateView):
    form_class = CommentForm
    template_name = 'social/commentedit.html'


class CommentDelete(CommentOwnerMixin, DeleteView):
    template_name = 'social/commentdelete.html'

    def form_valid(self, form):
        messages.success(self.request, 'Comment deleted.')
        return super().form_valid(form)


# Reactions

class Reaction(LoginRequiredMixin, View):
    """Toggle one reaction and clear its opposite."""
    http_method_names = ['post']
    add = None
    drop = None

    def react(self, item):
        user = self.request.user
        chosen = getattr(item, self.add)
        if chosen.filter(pk=user.pk).exists():
            chosen.remove(user)
        else:
            getattr(item, self.drop).remove(user)
            chosen.add(user)


class PostReaction(Reaction):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        self.react(post)
        return redirect_back(request, post.get_absolute_url())


class CommentReaction(Reaction):
    def post(self, request, post_pk, pk):
        comment = get_object_or_404(Comment, pk=pk, post=post_pk)
        self.react(comment)
        return redirect_back(request, comment.post.get_absolute_url())


# Members

class ProfileView(LoginRequiredMixin, ListView):
    template_name = 'social/profile.html'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        self.profile = get_object_or_404(UserProfile.objects.select_related('user'), pk=self.kwargs['pk'])
        return posts_for(self.request.user).filter(author=self.profile.user)

    def get_context_data(self, **kwargs):
        # Named "profile", never "user": that would replace the signed-in user in the navbar.
        return super().get_context_data(
            profile=self.profile,
            follower_count=self.profile.followers.count(),
            following_count=UserProfile.objects.filter(followers=self.profile.user).count(),
            is_following=self.profile.followers.filter(pk=self.request.user.pk).exists(),
            **kwargs)


class ProfileEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = UserProfile
    form_class = ProfileForm
    template_name = 'social/profileedit.html'

    def test_func(self):
        return self.request.user == self.get_object().user

    def form_valid(self, form):
        messages.success(self.request, 'Profile saved.')
        return super().form_valid(form)


class AddFollower(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        profile = get_object_or_404(UserProfile, pk=pk)
        if profile.user != request.user:
            profile.followers.add(request.user)
        return redirect_back(request, profile.get_absolute_url())


class RemoveFollower(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        profile = get_object_or_404(UserProfile, pk=pk)
        profile.followers.remove(request.user)
        return redirect_back(request, profile.get_absolute_url())


class MemberList(LoginRequiredMixin, ListView):
    template_name = 'social/search.html'
    paginate_by = 12


class Followers(MemberList):
    def get_queryset(self):
        self.profile = get_object_or_404(UserProfile, pk=self.kwargs['pk'])
        return members().filter(user__in=self.profile.followers.all())

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            title=f'People following {self.profile.display_name}', profile=self.profile,
            empty='No followers yet.', **kwargs)


class Following(MemberList):
    def get_queryset(self):
        self.profile = get_object_or_404(UserProfile, pk=self.kwargs['pk'])
        followed = UserProfile.objects.filter(followers=self.profile.user).values('pk')
        return members().filter(pk__in=followed)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            title=f'People {self.profile.display_name} follows', profile=self.profile,
            empty='Not following anyone yet.', **kwargs)


class ProfileSearch(MemberList):
    """Every member, or those matching ?query= by name, work, year or country."""

    def get_queryset(self):
        self.query = self.request.GET.get('query', '').strip().lstrip('@')
        found = members()
        if self.query:
            wanted = self.query.lower()
            codes = [code for code, name in countries if wanted in name.lower()]
            match = (Q(user__username__icontains=self.query) | Q(name__icontains=self.query)
                     | Q(currentlyworking__icontains=self.query) | Q(location__in=codes))
            if self.query.isdecimal() and len(self.query) == 4:
                match |= Q(batch=int(self.query))
            found = found.filter(match)
        return found

    def get_context_data(self, **kwargs):
        title = f'Results for “{self.query}”' if self.query else 'Members'
        return super().get_context_data(
            title=title, query=self.query, searching=True,
            empty='No members match that search. Try a name, employer, graduation year or country.', **kwargs)
