from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Citizen
from .models import Report

# Create your views here.
def home(request):
    citizen_id = request.session.get('citizen_id', None)
    citizen_name = request.session.get('citizen_name', None)
    return render(request, 'home.html', {"citizen_id": citizen_id, "citizen_name": citizen_name})

def login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not email or not password:
            messages.error(request, 'Please fill all required fields.')
            return render(request, 'login.html')

        try:
            citizen = Citizen.objects.get(email=email)
            if check_password(password, citizen.password):
                # Store user info in session
                request.session['citizen_id'] = citizen.id
                request.session['citizen_name'] = citizen.name
                request.session['citizen_email'] = citizen.email
                messages.success(request, f'Welcome, {citizen.name}!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid email or password.')
        except Citizen.DoesNotExist:
            messages.error(request, 'Invalid email or password.')

        return render(request, 'login.html')

    return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm = request.POST.get('confirm_password', '')

        if not name or not email or not password:
            messages.error(request, 'Please fill all required fields.')
            return render(request, 'register.html')

        if password != confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')

        if Citizen.objects.filter(email=email).exists():
            messages.info(request, 'You already have an account. Please log in.')
            return redirect('login')

        # Hash password before saving
        citizen = Citizen(name=name, email=email, password=make_password(password))
        citizen.save()
        messages.success(request, 'Registration successful. Please log in.')

    return render(request, 'register.html')

def logout(request):
    """Logout user and clear session"""
    request.session.flush()
    messages.success(request, 'You have been logged out successfully.')
    # After logout, redirect to the public home page
    return redirect('home')


def profile(request):
    """Show simple profile page for the logged-in citizen"""
    if 'citizen_id' not in request.session:
        messages.info(request, 'Please log in to view your profile.')
        return redirect('login')

    citizen_id = request.session.get('citizen_id')
    citizen_name = request.session.get('citizen_name')
    citizen_email = request.session.get('citizen_email')

    context = {
        'citizen_id': citizen_id,
        'citizen_name': citizen_name,
        'citizen_email': citizen_email,
    }
    return render(request, 'profile.html', context)

def report_problem(request):
    # require login: only registered users may open the form
    if 'citizen_id' in request.session:
        # departments with example options per location type
        departments = {
            'village': [
                'Water Supply',
                'Roads',
                'Sanitation',
                'Electricity',
            ],
            'city': [
                'Traffic & Transport',
                'Public Health',
                'Waste Management',
                'Street Lighting',
            ]
        }

        if request.method == 'POST':
            name = request.POST.get('name', '').strip()
            location = request.POST.get('location', '').strip()
            location_type = request.POST.get('location_type', 'village')
            problem_faced = request.POST.get('problem_faced', '').strip()
            problem_description = request.POST.get('problem_description', '').strip()
            department = request.POST.get('department', '').strip()
            problem_image = request.FILES.get("problem_image")

            # Basic validation
            if not (name and location and problem_faced and problem_description and department):
                messages.error(request, 'Please fill all required fields.')
                return render(request, 'form.html', {'departments': departments, 'selected': location_type})

            # Save report
            report = Report(
                name=name,
                location=location,
                location_type=location_type,
                problem_faced=problem_faced,
                problem_description=problem_description,
                department=department,
            )
            report.save()
            messages.success(request, 'Report submitted successfully.')
            return redirect('report_problem')
        return render(request, 'form.html', {'departments': departments, 'selected': 'village'})

    else:
        messages.info(request, 'Please log in or register to submit a report.')
        return redirect('login')
    
    


def report_issue_info(request):
    """Show information about reporting issues"""
    # True when a citizen is logged in, False otherwise
    logged_in = 'citizen_id' in request.session
    return render(request, 'report_issue_info.html', {'logged_in': logged_in})


def track_issue(request):
    """View all reported issues by all users"""
    # Show all reports from all users, ordered by most recent
    all_reports = Report.objects.all().order_by('-created_at')
    is_authenticated = 'citizen_id' in request.session
    return render(request, 'track_issue.html', {'reports': all_reports, 'is_authenticated': is_authenticated})


def dashboard(request):
    """Display community statistics and recent reports on the dashboard."""
    total_reports = Report.objects.count()
    village_reports = Report.objects.filter(location_type='village').count()
    city_reports = Report.objects.filter(location_type='city').count()

    from django.db.models import Count
    top_departments = Report.objects.values('department').annotate(count=Count('id')).order_by('-count')[:5]

    recent_reports = Report.objects.all().order_by('-created_at')[:5]

    context = {
        'total_reports': total_reports,
        'village_reports': village_reports,
        'city_reports': city_reports,
        'top_departments': top_departments,
        'recent_reports': recent_reports,
    }
    return render(request, 'dashboard.html', context)