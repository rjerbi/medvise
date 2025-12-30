from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from .analyzer import analyser_image
from .utils import generer_pdf_bilan
from datetime import datetime


from .forms import SignUpForm, SimplePasswordResetForm


def auth_view(request):
    """
    Vue unique pour :
      • Sign‑up
      • Login
    """
    if request.method == "POST":
        form_type = request.POST.get("form_type")

        # --- Sign Up ---
        if form_type == "signup":
            form = SignUpForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Account created – you can now sign in.")
                return redirect("auth")
            else:
                messages.error(request, "Signup failed. Please correct the errors.")
                return render(request, "accounts/auth.html", {
                    "signup_form": form,
                    "active_form": "signup"
                })

        # --- Login ---
        elif form_type == "login":
            email = request.POST.get("login_email")
            password = request.POST.get("login_password")
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

            if user:
                login(request, user)
                messages.success(request, "Logged in successfully.")
                return redirect("upload")
            else:
                messages.error(request, "Invalid credentials. Please try again.")
                return render(request, "accounts/auth.html", {
                    "signup_form": SignUpForm(),
                    "active_form": "login"
                })

    # GET request — page initiale
    return render(request, "accounts/auth.html", {
        "signup_form": SignUpForm(),
        "active_form": "login"
    })


def custom_password_reset(request):
    """
    Un seul formulaire : saisie email + nouveau mot de passe + confirmation.
    """
    if request.method == "POST":
        form = SimplePasswordResetForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Password reset successfully! You can now login with your new password."
            )
            return redirect("auth")
        else:
            messages.error(request, "Reset failed. Please correct the errors.")
            return render(request, "accounts/auth.html", {
                "signup_form": SignUpForm(),
                "reset_form": form,
                "active_form": "reset"
            })

    return redirect("auth")



@login_required
def upload_image(request):
    if request.method == "POST" and request.FILES.get("image"):
        img = request.FILES["image"]
        fs = FileSystemStorage()
        filename = fs.save(img.name, img)
        file_path = fs.path(filename)

        # Analyse
        data = analyser_image(file_path)

        # Générer PDF
        pdf_name = f"bilan_{request.user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_path = fs.path(pdf_name)
        generer_pdf_bilan(data, pdf_path)

        pdf_url = fs.url(pdf_name)
        return render(request, "accounts/upload.html", {
            "file_url": fs.url(filename),
            "pdf_url": pdf_url,
        })

    return render(request, "accounts/upload.html")
