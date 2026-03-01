from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):
    """Main dashboard view."""
    return render(request, 'main_app/dashboard.html')


@login_required
def main_app_home(request):
    """Placeholder view for main_app functionality (to be implemented later)."""
    return render(request, 'main_app/main_app.html')
