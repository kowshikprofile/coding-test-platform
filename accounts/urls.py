from django.urls import path
from .views import signup, MyLoginView, MyLogoutView, admin_login
from .views import login_redirect

app_name = 'accounts'

urlpatterns = [
    path('signup/', signup, name='signup'),
    path('login/', MyLoginView.as_view(), name='login'),
    path('logout/', MyLogoutView.as_view(), name='logout'),
    path("login-redirect/", login_redirect, name="login_redirect"),

]
