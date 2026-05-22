from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from .models import ComplaintEvidence, ComplaintReport, SafetyProfile


def admin_required(view_func):
    return user_passes_test(lambda user: user.is_authenticated and user.is_staff, login_url="dashboard")(view_func)


def home(request):
    return render(request, "index.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Login successful.")
            if user.is_staff:
                return redirect("admin_overview")
            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        address = request.POST.get("address")
        district = request.POST.get("district")
        state = request.POST.get("state")
        country = request.POST.get("country")
        pincode = request.POST.get("pincode")
        contact_person_1 = request.POST.get("contact_person_1")
        contact_person_2 = request.POST.get("contact_person_2")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        elif not contact_person_1 and not contact_person_2:
            messages.error(request, "Please add at least one emergency contact number.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            SafetyProfile.objects.create(
                user=user,
                address=address,
                district=district,
                state=state,
                country=country,
                pincode=pincode,
                contact_person_1=contact_person_1,
                contact_person_2=contact_person_2,
                nearby_police_number="112",
            )
            login(request, user)
            messages.success(request, "Account created successfully. Welcome to your dashboard.")
            return redirect("dashboard")

    return render(request, "signup.html")


@login_required
def dashboard_view(request):
    if request.user.is_staff:
        return redirect("admin_overview")
    return render(request, "dashboard.html")


def save_safety_profile(user, request):
    SafetyProfile.objects.update_or_create(
        user=user,
        defaults={
            "address": request.POST.get("address", ""),
            "district": request.POST.get("district", ""),
            "state": request.POST.get("state", ""),
            "country": request.POST.get("country", "India"),
            "pincode": request.POST.get("pincode", ""),
            "contact_person_1": request.POST.get("contact_person_1", ""),
            "contact_person_2": request.POST.get("contact_person_2", ""),
            "nearby_police_number": request.POST.get("nearby_police_number", "112") or "112",
        },
    )


@admin_required
def admin_overview_view(request):
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    total_complaints = ComplaintReport.objects.count()
    pending_complaints = ComplaintReport.objects.filter(status=ComplaintReport.STATUS_PENDING).count()
    reviewing_complaints = ComplaintReport.objects.filter(status=ComplaintReport.STATUS_REVIEWING).count()
    resolved_complaints = ComplaintReport.objects.filter(status=ComplaintReport.STATUS_RESOLVED).count()
    profile_count = SafetyProfile.objects.count()
    recent_complaints = ComplaintReport.objects.select_related("user").order_by("-created_at")[:5]
    category_rows = ComplaintReport.objects.values("category").annotate(total=Count("id")).order_by("-total")[:6]

    context = {
        "total_users": total_users,
        "active_users": active_users,
        "staff_users": staff_users,
        "total_complaints": total_complaints,
        "pending_complaints": pending_complaints,
        "reviewing_complaints": reviewing_complaints,
        "resolved_complaints": resolved_complaints,
        "profile_count": profile_count,
        "recent_complaints": recent_complaints,
        "category_rows": category_rows,
    }
    return render(request, "admin_overview.html", context)


@admin_required
def user_management_view(request):
    users = User.objects.select_related("safety_profile").order_by("-is_staff", "username")
    search_query = request.GET.get("q", "").strip()
    role_filter = request.GET.get("role", "").strip().lower()
    status_filter = request.GET.get("status", "").strip().lower()

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(safety_profile__district__icontains=search_query)
            | Q(safety_profile__contact_person_1__icontains=search_query)
            | Q(safety_profile__contact_person_2__icontains=search_query)
        )
    if role_filter == "admin":
        users = users.filter(is_staff=True)
    elif role_filter == "user":
        users = users.filter(is_staff=False)
    if status_filter == "active":
        users = users.filter(is_active=True)
    elif status_filter == "inactive":
        users = users.filter(is_active=False)

    users = users.distinct()

    return render(
        request,
        "user_management.html",
        {
            "users": users,
            "search_query": search_query,
            "role_filter": role_filter,
            "status_filter": status_filter,
        },
    )


@admin_required
def user_detail_view(request, user_id):
    managed_user = get_object_or_404(
        User.objects.select_related("safety_profile"),
        id=user_id,
    )
    return render(
        request,
        "user_detail.html",
        {
            "managed_user": managed_user,
            "profile": getattr(managed_user, "safety_profile", None),
        },
    )


@admin_required
def complaint_management_view(request):
    complaints = ComplaintReport.objects.select_related("user").prefetch_related("files").order_by("-created_at")
    search_query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()
    urgency_filter = request.GET.get("urgency", "").strip()

    if search_query:
        complaints = complaints.filter(
            Q(subject__icontains=search_query)
            | Q(user__username__icontains=search_query)
            | Q(user__email__icontains=search_query)
            | Q(category__icontains=search_query)
            | Q(urgency__icontains=search_query)
            | Q(status__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(contact__icontains=search_query)
            | Q(details__icontains=search_query)
        )
    if status_filter:
        complaints = complaints.filter(status__iexact=status_filter)
    if urgency_filter:
        complaints = complaints.filter(urgency__iexact=urgency_filter)

    complaints = complaints.distinct()

    context = {
        "complaints": complaints,
        "search_query": search_query,
        "status_choices": ComplaintReport.STATUS_CHOICES,
        "status_filter": status_filter,
        "urgency_filter": urgency_filter,
        "urgency_choices": ["Normal", "Important", "Urgent"],
    }
    return render(request, "complaint_management.html", context)


@admin_required
def complaint_detail_view(request, complaint_id):
    complaint = get_object_or_404(
        ComplaintReport.objects.select_related("user").prefetch_related("files"),
        id=complaint_id,
    )

    if request.method == "POST":
        status = request.POST.get("status")
        valid_statuses = [choice[0] for choice in ComplaintReport.STATUS_CHOICES]
        if status in valid_statuses:
            complaint.status = status
            complaint.save(update_fields=["status"])
            messages.success(request, "Complaint status updated successfully.")
            return redirect("complaint_detail", complaint_id=complaint.id)
        messages.error(request, "Please choose a valid complaint status.")

    return render(
        request,
        "complaint_detail.html",
        {"complaint": complaint, "status_choices": ComplaintReport.STATUS_CHOICES},
    )


@admin_required
def complaint_delete_view(request, complaint_id):
    complaint = get_object_or_404(ComplaintReport, id=complaint_id)

    if request.method == "POST":
        complaint.delete()
        messages.success(request, "Complaint deleted successfully.")
    else:
        messages.error(request, "Invalid delete request.")

    return redirect("complaint_management")


@admin_required
def safety_profiles_admin_view(request):
    profiles = SafetyProfile.objects.select_related("user").order_by("district", "user__username")
    return render(request, "safety_profiles_admin.html", {"profiles": profiles})


@admin_required
def user_create_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        contact_person_1 = request.POST.get("contact_person_1")
        contact_person_2 = request.POST.get("contact_person_2")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        elif not password:
            messages.error(request, "Password is required.")
        elif not contact_person_1 and not contact_person_2:
            messages.error(request, "Please add at least one emergency contact number.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.is_staff = request.POST.get("is_staff") == "on"
            user.is_active = request.POST.get("is_active") == "on"
            user.save()
            save_safety_profile(user, request)
            messages.success(request, "User created successfully.")
            return redirect("user_management")

    return render(request, "user_form.html", {"mode": "Create", "managed_user": None, "profile": None})


@admin_required
def user_update_view(request, user_id):
    managed_user = get_object_or_404(User, id=user_id)
    profile = getattr(managed_user, "safety_profile", None)

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        contact_person_1 = request.POST.get("contact_person_1")
        contact_person_2 = request.POST.get("contact_person_2")

        if User.objects.exclude(id=managed_user.id).filter(username=username).exists():
            messages.error(request, "Username already exists.")
        elif not contact_person_1 and not contact_person_2:
            messages.error(request, "Please add at least one emergency contact number.")
        else:
            managed_user.username = username
            managed_user.email = email
            managed_user.is_staff = request.POST.get("is_staff") == "on"
            managed_user.is_active = request.POST.get("is_active") == "on"
            if password:
                managed_user.set_password(password)
            managed_user.save()
            save_safety_profile(managed_user, request)
            messages.success(request, "User updated successfully.")
            return redirect("user_management")

    return render(request, "user_form.html", {"mode": "Edit", "managed_user": managed_user, "profile": profile})


@admin_required
def user_delete_view(request, user_id):
    managed_user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        if managed_user == request.user:
            messages.error(request, "You cannot delete your own admin account.")
        else:
            managed_user.delete()
            messages.success(request, "User deleted successfully.")
        return redirect("user_management")

    return render(request, "user_confirm_delete.html", {"managed_user": managed_user})


@login_required
def profile_view(request):
    profile = getattr(request.user, "safety_profile", None)
    return render(request, "profile.html", {"profile": profile})


def emergency_view(request):
    return render(request, "emergency.html")


@login_required
def legal_view(request):
    return render(request, "legal.html")


@login_required
def safety_tips_view(request):
    return render(request, "safety_tips.html")


@login_required
def community_view(request):
    return render(request, "community.html")


@login_required
def report_view(request):
    if request.method == "POST":
        complaint = ComplaintReport.objects.create(
            user=request.user,
            category=request.POST.get("category"),
            urgency=request.POST.get("urgency"),
            subject=request.POST.get("subject"),
            location=request.POST.get("location", ""),
            contact=request.POST.get("contact", ""),
            details=request.POST.get("details"),
            evidence_details=request.POST.get("evidence", ""),
        )

        for evidence_file in request.FILES.getlist("evidence_files"):
            ComplaintEvidence.objects.create(complaint=complaint, file=evidence_file)

        file_count = complaint.files.count()
        if file_count:
            messages.success(request, f"Complaint submitted successfully with {file_count} evidence file(s).")
        else:
            messages.success(request, "Complaint submitted successfully.")
        return redirect("dashboard")
    return render(request, "report.html")


@login_required
def technology_view(request):
    return render(request, "technology.html")


@login_required
def location_view(request):
    profile = getattr(request.user, "safety_profile", None)
    return render(request, "location.html", {"profile": profile})


def success_view(request):
    return redirect("dashboard" if request.user.is_authenticated else "login")


def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("home")
