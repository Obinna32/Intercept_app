# users/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm # Django's built-in login form
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, HealthProfileForm, StudentProfileForm, CustomUserChangeForm # Our custom signup form
from django.contrib import messages

def signup_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Log the user in immediately after signup
            messages.success(request, "Registration successful!")
            return redirect("home") # Redirect to the home dashboard
        else:
            for field in form:
                for error in field.errors:
                    messages.error(request, f"{field.label}: {error}")
            messages.error(request, "Unsuccessful registration. Invalid information.")
    else:
        form = CustomUserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"You are now logged in as {username}.")
                return redirect("home") # Redirect to the home dashboard
            else:
                messages.error(request,"Invalid username or password.")
        else:
            messages.error(request,"Invalid username or password.")
    form = AuthenticationForm()
    return render(request, "registration/login.html", {"form": form})

@login_required # This decorator ensures only logged-in users can access
def home_view(request):
    # This will be the main dashboard after login
    return render(request, "home.html")

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect("login") # Redirect to the login page after logout

@login_required
def home_view(request):
    if request.user.user_type == 'link':
        return redirect('link_dashboard') # Redirect Link users to their dashboard
    # For other user types (e.g., student), render the regular home dashboard
    return render(request, "home.html")

@login_required
def profile_view(request):
    # Initialize forms with current user data or empty if not present
    user_form = CustomUserChangeForm(instance=request.user)
    health_form = None
    student_form = None

    if request.user.user_type == 'student':
        # Student Profile
        if hasattr(request.user, 'student_profile'):
            student_form = StudentProfileForm(instance=request.user.student_profile)
        else:
            # If student_profile doesn't exist (unlikely with our signup flow, but good for robustness)
            student_form = StudentProfileForm()
        
        # Health Profile
        if hasattr(request.user, 'health_profile'):
            health_form = HealthProfileForm(instance=request.user.health_profile)
        else:
            # Create a blank one if it doesn't exist for some reason
            health_form = HealthProfileForm()
    
    # No specific forms for LinkProfile to edit via this view yet.
    # You could add a LinkProfileForm if Link agents have editable fields other than User fields.
    
    if request.method == 'POST':
        # Handle User form submission
        user_form = CustomUserChangeForm(request.POST, instance=request.user)
        if user_form.is_valid():
            user_form.save()
            messages.success(request, "Your account details updated successfully!")
        else:
            messages.error(request, "Error updating account details. Please check the form.")
        
        # Handle StudentProfile form submission (only if user is student)
        if request.user.user_type == 'student' and 'student_submit' in request.POST:
            if hasattr(request.user, 'student_profile'):
                student_form = StudentProfileForm(request.POST, instance=request.user.student_profile)
            else:
                student_form = StudentProfileForm(request.POST) # For creating if it was missing
            
            if student_form.is_valid():
                student_profile = student_form.save(commit=False)
                student_profile.user = request.user # Link to user
                student_profile.save()
                messages.success(request, "Your student profile updated successfully!")
            else:
                messages.error(request, "Error updating student profile. Please check the form.")
        
        # Handle HealthProfile form submission (only if user is student)
        if request.user.user_type == 'student' and 'health_submit' in request.POST:
            if hasattr(request.user, 'health_profile'):
                health_form = HealthProfileForm(request.POST, instance=request.user.health_profile)
            else:
                health_form = HealthProfileForm(request.POST) # For creating new if it was missing
                
                if health_form.is_valid():
                    health_profile = health_form.save(commit=False)
                    health_profile.user = request.user # Link to user
                    health_profile.save()
                    messages.success(request, "Your health profile updated successfully!")
                else:
                    messages.error(request, "Error updating health profile. Please check the form.")
            
            return redirect('profile_view') # Redirect to prevent form resubmission

    context = {
        'user_form': user_form,
        'health_form': health_form,
        'student_form': student_form,
    }
    return render(request, 'users/profile.html', context)