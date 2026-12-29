from django import forms
from .models import Post,Comment

class PostForm(forms.ModelForm):
    body=forms.CharField(
        label='',widget=forms.Textarea(attrs={
            'rows':'3',
            'cols' :'5',
            'placeholder':'Say Something...',
            'class':'class-postform'
        })
    )

    class Meta:
        model=Post
        fields=['body']

class CommentForm(forms.ModelForm):
    comment=forms.CharField(
        label='',widget=forms.Textarea(attrs={
            'rows':'1',
            'cols' :'5',
            'placeholder':'Add a comment...',
            'style':'color:purple;width:80vh;box-shadow:0 0 5px grey;margin-bottom:2vh;',
        })
    )

    class Meta:
        model=Comment
        fields=['comment']


        #widget={'country':CountrySelectWidget()}