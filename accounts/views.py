from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from .forms import SignUpForm
from django.contrib.auth.views import LoginView, LogoutView

def admin_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.groups.filter(name="Admin").exists():
                login(request, user)
                return redirect('quiz:admin_upload')  # admin_upload.html
            else:
                messages.error(request, "Not authorized as Admin")
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'accounts/login.html')

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
        
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            return redirect('accounts:login')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})

class MyLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.groups.filter(name='Admin').exists():
            return '/quiz/admin_upload/'
        else:
            return '/quiz/test/'

class MyLogoutView(LogoutView):
    next_page = '/accounts/login/'

def login_redirect(request):
    user = request.user
    if user.groups.filter(name="Admin").exists():
        return redirect("/admin/")  
    elif user.groups.filter(name="Student").exists():
        return redirect("/quiz/test/")  
    else:
        return redirect("/")  
