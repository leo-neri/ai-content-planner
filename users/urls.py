from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('account/', views.AccountView.as_view(), name='account'),
    path('canva/connect/', views.CanvaConnectView.as_view(), name='canva_connect'),
    path('canva/callback/', views.CanvaCallbackView.as_view(), name='canva_callback'),
    path('canva/disconnect/', views.CanvaDisconnectView.as_view(), name='canva_disconnect'),
]
