"""Forms for the Blog Website application."""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

from .models import Blog, Category, Comment, Profile


class UserRegisterForm(UserCreationForm):
    """Registration form with email + confirm password."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com"}),
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = (
            "150 characters or fewer. Letters, digits and @/./+/-/_ only."
        )
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data.get("email").lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """Login form that accepts username OR email."""

    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={"placeholder": "Username or Email"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["class"] = "form-control"
        self.fields["password"].widget.attrs["class"] = "form-control"
        self.fields["password"].widget.attrs["placeholder"] = "Password"


class BlogForm(forms.ModelForm):
    """Form for creating and editing blog posts."""

    class Meta:
        model = Blog
        fields = ["title", "category", "short_description", "content", "image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.fields["category"].queryset = Category.objects.all()
        self.fields["category"].empty_label = "Choose a category..."
        self.fields["image"].widget.attrs["class"] = "form-control-file"
        self.fields["content"].widget.attrs["rows"] = 12


class CommentForm(forms.ModelForm):
    """Form for leaving a comment on a blog post."""

    class Meta:
        model = Comment
        fields = ["content"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["content"].widget.attrs.update(
            {
                "class": "form-control",
                "rows": 3,
                "placeholder": "Write your comment...",
            }
        )
        self.fields["content"].label = ""

    def clean_content(self):
        content = self.cleaned_data.get("content", "").strip()
        if not content:
            raise forms.ValidationError("Comment cannot be empty.")
        return content


class ProfileForm(forms.ModelForm):
    """Form to update the user profile."""

    class Meta:
        model = Profile
        fields = ["avatar", "bio", "location"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.fields["avatar"].widget.attrs["class"] = "form-control-file"


class UserUpdateForm(forms.ModelForm):
    """Form to update the user account details."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data.get("email", "").lower()
        instance = getattr(self, "instance", None)
        qs = User.objects.filter(email__iexact=email)
        if instance and instance.pk:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise forms.ValidationError("This email is already in use.")
        return email
