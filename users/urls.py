# users/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views # Import Django's default auth views for logout

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'), # Use our custom logout view for messages
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'), # Alternative if no custom message needed
    path('', views.home_view, name='home'), # This will be the root of the app once logged in
    path('profile/', views.profile_view, name='profile_view'),
]