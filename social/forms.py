from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile

from .models import Comment, Post, UserProfile

MAX_PHOTO_MB = 5


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['body']
        labels = {'body': ''}
        widgets = {'body': forms.Textarea(attrs={
            'rows': 3, 'maxlength': 2000,
            'placeholder': 'Say Something...', 'aria-label': 'Your post', 'class': 'class-postform',
        })}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['comment']
        labels = {'comment': ''}
        widgets = {'comment': forms.Textarea(attrs={
            'rows': 2, 'maxlength': 1000, 'placeholder': 'Add a comment...',
            'aria-label': 'Your comment', 'class': 'class-postform',
        })}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['picture', 'name', 'bio', 'batch', 'currentlyworking', 'prevworked', 'location', 'birthday']
        labels = {
            'picture': 'Photo',
            'name': 'Full name',
            'bio': 'About you',
            'batch': 'Graduation year',
            'currentlyworking': 'Works at',
            'prevworked': 'Previously at',
            'location': 'Country',
        }
        help_texts = {
            'picture': f'JPG, PNG or WebP, up to {MAX_PHOTO_MB} MB.',
            'batch': '',
            'birthday': 'Other members see the day and month, not the year.',
        }
        widgets = {
            'picture': forms.FileInput(attrs={'accept': 'image/*'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'maxlength': 500}),
            'currentlyworking': forms.TextInput(),
            'prevworked': forms.TextInput(),
            # type=date only accepts ISO values, whatever the active locale is.
            'birthday': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        }

    remove_photo = forms.BooleanField(required=False, label='Remove my current photo')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['batch'].widget.attrs.update(min=1950, max=2100)
        if not self.instance.photo_url:
            del self.fields['remove_photo']
        else:
            self.order_fields(['picture', 'remove_photo'])

    def clean_batch(self):
        batch = self.cleaned_data['batch']
        if batch is not None and not 1950 <= batch <= 2100:
            raise ValidationError('Enter a year between 1950 and 2100.')
        return batch

    def clean_picture(self):
        picture = self.cleaned_data.get('picture')
        if isinstance(picture, UploadedFile) and picture.size > MAX_PHOTO_MB * 1024 * 1024:
            raise ValidationError(f'Choose a photo smaller than {MAX_PHOTO_MB} MB.')
        return picture

    def save(self, commit=True):
        if self.cleaned_data.get('remove_photo') and 'picture' not in self.changed_data:
            self.instance.picture = self._meta.model._meta.get_field('picture').default
        return super().save(commit)
