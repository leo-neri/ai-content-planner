from django.contrib.auth.views import LoginView as BaseLoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, RedirectView
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.conf import settings
import requests

# Create your views here.

class LoginView(BaseLoginView):
    template_name = 'users/login.html'
    success_url = reverse_lazy('calendar')
    redirect_authenticated_user = True

class AccountView(LoginRequiredMixin, TemplateView):
    template_name = 'users/account.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Check if user has Canva token in their session or profile
        context['is_canva_connected'] = bool(self.request.session.get('canvaToken'))
        return context

class CanvaConnectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        # Construct Canva OAuth URL
        # You'll need to register your app with Canva to get these values
        canva_auth_url = "https://www.canva.com/oauth/authorize"
        params = {
            'client_id': settings.CANVA_CLIENT_ID,
            'redirect_uri': self.request.build_absolute_uri(reverse_lazy('canva_callback')),
            'response_type': 'code',
            'scope': 'user.read designs.read designs.write',  # Adjust scopes as needed
        }
        auth_url = f"{canva_auth_url}?{'&'.join(f'{k}={v}' for k, v in params.items())}"
        return auth_url

class CanvaCallbackView(LoginRequiredMixin, RedirectView):
    url = reverse_lazy('account')

    def get(self, request, *args, **kwargs):
        code = request.GET.get('code')
        if code:
            # Exchange code for access token
            token_url = "https://api.canva.com/oauth/token"
            data = {
                'client_id': settings.CANVA_CLIENT_ID,
                'client_secret': settings.CANVA_CLIENT_SECRET,
                'code': code,
                'grant_type': 'authorization_code',
                'redirect_uri': self.request.build_absolute_uri(reverse_lazy('canva_callback')),
            }
            response = requests.post(token_url, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                # Store the token in session or user profile
                request.session['canva_access_token'] = token_data['access_token']
                # You might want to store refresh_token and expiry in your user model
        
        return super().get(request, *args, **kwargs)

class CanvaDisconnectView(LoginRequiredMixin, RedirectView):
    url = reverse_lazy('account')

    def get(self, request, *args, **kwargs):
        # Remove Canva token from session
        request.session.pop('canva_access_token', None)
        # You might want to remove tokens from your user model as well
        return super().get(request, *args, **kwargs)
