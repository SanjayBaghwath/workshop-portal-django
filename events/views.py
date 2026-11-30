from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProfileUpdateForm, SignUpForm, WorkshopForm
from .models import UserProfile, Workshop


def workshop_list(request):
    queryset = Workshop.objects.select_related("created_by").all()
    paginator = Paginator(queryset, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "events/workshop_list.html", {"page_obj": page_obj})


def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(request, "events/workshop_detail.html", {"workshop": workshop})


@login_required
def workshop_create(request):
    if request.method == "POST":
        form = WorkshopForm(request.POST)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.created_by = request.user
            workshop.save()
            messages.success(request, "Workshop proposal created successfully!")
            return redirect("workshop_detail", pk=workshop.pk)
    else:
        form = WorkshopForm()
    return render(request, "events/workshop_form.html", {"form": form, "mode": "Create"})


@login_required
def workshop_update(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == "POST":
        form = WorkshopForm(request.POST, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, "Workshop updated successfully!")
            return redirect("workshop_detail", pk=workshop.pk)
    else:
        form = WorkshopForm(instance=workshop)
    return render(request, "events/workshop_form.html", {"form": form, "mode": "Update"})


@login_required
def workshop_delete(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == "POST":
        workshop.delete()
        messages.success(request, "Workshop deleted.")
        return redirect("workshop_list")
    return render(request, "events/workshop_confirm_delete.html", {"workshop": workshop})


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome to the Workshop Portal.")
            return redirect("workshop_list")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


class CustomLoginView(LoginView):
    template_name = "registration/login.html"


class CustomLogoutView(LogoutView):
    next_page = "workshop_list"


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect("profile")
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, "events/profile.html", {"form": form, "profile": profile})