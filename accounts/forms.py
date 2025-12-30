from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class SimplePasswordResetForm(forms.Form):
    email = forms.EmailField(label="Email")
    new_password1 = forms.CharField(
        label="New password", widget=forms.PasswordInput
    )
    new_password2 = forms.CharField(
        label="Confirm new password", widget=forms.PasswordInput
    )

    # --- Validation ---------------------------------------------------------
    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("new_password1"), cleaned.get("new_password2")

        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords do not match.")

        email = cleaned.get("email")
        if email and not User.objects.filter(email=email).exists():
            raise ValidationError("No user uses this email.")

        return cleaned

    # --- Sauvegarde ---------------------------------------------------------
    def save(self):
        """
        Modifie le mot de passe de l'utilisateur et retourne l'instance User.
        """
        user = User.objects.get(email=self.cleaned_data["email"])
        user.set_password(self.cleaned_data["new_password1"])
        user.save()
        return user
