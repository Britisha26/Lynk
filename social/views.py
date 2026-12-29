from django.shortcuts import render,redirect
from django.db.models import Q
from django.views import View
from django.http import HttpResponseRedirect
from .models import Post, Comment, UserProfile
from .forms import PostForm, CommentForm
from django.views.generic.edit import UpdateView,DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin

#view class to handle http requests

class PostPage(LoginRequiredMixin,View):

    def get(self,request,*args,**kwargs):
        posts=Post.objects.all().order_by('-created_on')
        form= PostForm()
        context={
            'post_list':posts,
            'form':form,
        }
        return render(request, 'social/feed.html',context)

    
    def post(self,request,*args,**kwargs):
        posts=Post.objects.all().order_by('-created_on')
        form=PostForm(request.POST)

        if form.is_valid():
            newpost=form.save(commit=False)
            newpost.author=request.user
            newpost.save()

        context={
            'post_list':posts,
            'form':form,
        }
        return render(request, 'social/feed.html',context)

class FollowingPostPage(LoginRequiredMixin, View):
    def get(self,request,*args,**kwargs):
        followposts=Post.objects.filter(
            author__profile__followers__in=[request.user.id]
        ).order_by('-created_on')
        form=PostForm()

        context={
            'followposts':followposts,
            'form':form,
        }
        return render(request,'social/feedfollowers.html',context)

    def post(self,request,*args,**kwargs):
        followposts=Post.objects.filter(
            author__profile__followers__in=[request.user.id]
        ).order_by('-created_on')
        form=PostForm()

        if form.is_valid:
            newpost=form.save(commit=False)
            newpost.author=newpost.request.user
            newpost.save()

        context={
            'followposts':followposts,
            'form':form,
        }
        return render(request,'social/feedfollowers.html',context)
        

class PostInfo(LoginRequiredMixin, View):
    def get(self,request,pk,*args,**kwargs):
        post=Post.objects.get(pk=pk)
        form=CommentForm()

        comments=Comment.objects.filter(post=post).order_by('-created_on')

        context= {
            'post':post,
            'form':form,
            'comments':comments,
        }
        return render(request, 'social/postinfo.html',context)

    def post(self, request, pk, *args, **kwargs):
        post=Post.objects.get(pk=pk)
        form=CommentForm(request.POST)

        if form.is_valid():
            newcomment=form.save(commit=False)
            newcomment.author=request.user
            newcomment.post=post
            newcomment.save()

        comments=Comment.objects.filter(post=post).order_by('-created_on')

        context= {
            'post':post,
            'form':form,
            'comments':comments
        }
        return render(request, 'social/postinfo.html',context)

class PostEdit(UserPassesTestMixin, LoginRequiredMixin, UpdateView):
    model = Post
    fields= ['body']
    template_name= 'social/postedit.html'

    def get_success_url(self):
        pk=self.kwargs['pk']
        return reverse_lazy('post-info',kwargs={'pk':pk})

    def test_func(self):
        post=self.get_object()
        return self.request.user==post.author

class PostDelete(UserPassesTestMixin, LoginRequiredMixin, DeleteView):
    model= Post
    template_name= 'social/postdelete.html'
    success_url=reverse_lazy('feed-page')

    def test_func(self):
        post=self.get_object()
        return self.request.user==post.author

class CommentDelete(UserPassesTestMixin, LoginRequiredMixin, DeleteView):
    model=Comment
    template_name= 'social/commentdelete.html'

    def get_success_url(self):
        pk=self.kwargs['post_pk']
        return reverse_lazy('post-info',kwargs={'pk':pk})

    def test_func(self):
        post=self.get_object()
        return self.request.user==post.author

class CommentEdit(UserPassesTestMixin, LoginRequiredMixin, UpdateView):
    model=Comment
    fields=['comment']
    template_name= 'social/commentedit.html'

    def get_success_url(self):
        pk=self.kwargs['post_pk']
        return reverse_lazy('post-info',kwargs={'pk':pk})

    def test_func(self):
        post=self.get_object()
        return self.request.user==post.author


class ProfileView(View):
    def get(self,request,pk,*args,**kwargs):
        profile=UserProfile.objects.get(pk=pk)
        user=profile.user
        posts=Post.objects.filter(author=user).order_by('-created_on')
        followers=profile.followers.all()
        numfollowers=len(followers)
        if numfollowers==0:
            is_following=False
        for follower in followers:
            if follower==request.user:
                is_following=True
                break
            else:
                is_following=False

        context={
            'user':user,
            'profile':profile,
            'posts':posts,
            'numfollowers':numfollowers,
            'is_following':is_following,
        } 
        return render(request,'social/profile.html',context)


class ProfileEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = UserProfile
    fields = ['name','currentlyworking','prevworked', 'batch','bio', 'birthday', 'location', 'picture']
    template_name = 'social/profileedit.html'

    def get_success_url(self):
        pk = self.kwargs['pk']
        return reverse_lazy('profile', kwargs={'pk': pk})

    def test_func(self):
        profile = self.get_object()
        return self.request.user == profile.user

class AddFollower(LoginRequiredMixin,View):
    def post( self,request, pk, *args,**kwargs):
        profile=UserProfile.objects.get(pk=pk)
        profile.followers.add(request.user)

        return redirect('profile',pk=profile.pk)

class RemoveFollower(LoginRequiredMixin,View):
    def post( self,request, pk, *args,**kwargs):
        profile=UserProfile.objects.get(pk=pk)
        profile.followers.remove(request.user)

        return redirect('profile',pk=profile.pk)

class AddLike(LoginRequiredMixin, View):
    def post( self,request, pk, *args,**kwargs):
        post=Post.objects.get(pk=pk)

        is_dislike=False
        for dislike in post.dislikes.all():
            if dislike==request.user:
                is_dislike=True
                break
        
        if is_dislike:
            post.dislikes.remove(request.user)

        is_like=False
        for like in post.likes.all():
            if like==request.user:
                is_like=True
                break
        
        if not is_like:
            post.likes.add(request.user)

        if is_like:
            post.likes.remove(request.user)

        next=request.POST.get('next','/')
        return HttpResponseRedirect(next)

class DisLike(LoginRequiredMixin, View):
    def post(self,request, pk, *args,**kwargs):
        post=Post.objects.get(pk=pk)

        is_like=False
        for like in post.likes.all():
            if like==request.user:
                is_like=True
                break
        
        if is_like:
            post.likes.remove(request.user)

        is_dislike=False
        for dislike in post.dislikes.all():
            if dislike==request.user:
                is_dislike=True
                break
        
        if not is_dislike:
            post.dislikes.add(request.user)

        if is_dislike:
            post.dislikes.remove(request.user)
        
        next=request.POST.get('next','/')
        return HttpResponseRedirect(next)

class ProfileSearch(View):
    def get(self,request,*args,**kwargs):
        query=self.request.GET.get('query')
        profile_list=UserProfile.objects.filter(
            Q(user__username__icontains=query)|
            Q(location__icontains=query) | 
            Q(batch__icontains=query)

        )

        context={
            'profile_list':profile_list
        }
        return render(request,'social/search.html',context)

class CommentLike(LoginRequiredMixin, View):
    def post(self,request,pk,*args,**kwargs):
        comment=Comment.objects.get(pk=pk)
        
        is_likedcomment=False
        for dislike in comment.comment_dislikes.all():
            if dislike==request.user:
                comment.comment_dislikes.remove(request.user)
                break

        for like in comment.comment_likes.all():
            if like==request.user:
                is_likedcomment=True
                break
                
        if is_likedcomment:
            comment.comment_likes.remove(request.user)

        if not is_likedcomment:
            comment.comment_likes.add(request.user)

class CommentDislike(LoginRequiredMixin,View):
    def post(self, request, pk, *args, **kwargs):
        comment=Comment.objects.get(pk=pk)

        is_dislikedcomment=False
        for like in comment.comment_likes.all():
            if like==request.user:
                comment.comment_likes.remove(request.user)
                break

        for dislike in comment.comment_dislikes.all():
            if dislike==request.user:
                is_dislikedcomment=True
                break

        if is_dislikedcomment:
            comment.comment_dislikes.remove(request.user)

        if is_dislikedcomment:
            comment.comment_dislikes.add(request.user)

        


