from django.urls import path
from .views import *


urlpatterns = [
    path('', CanvaDesignsView.as_view(), name='designs'),
    path('logout/', CanvaLogoutView.as_view(), name='canva_logout'),
    path('oauth/redirect/', OAuthRedirectView.as_view(), name='oauth_redirect'),
    path('oauth/introspect/', IntrospectTokenView.as_view(), name='introspect_token'),
    path('oauth/refresh/', RefreshTokenView.as_view(), name='refresh_token'),
    path('designs/get/', GetDesignsView.as_view(), name='get_designs'),
    path('designs/brand-templates/', GetBrandTemplatesView.as_view(), name='get_brand_templates'),
    path('designs/create/', CreateDesignView.as_view(), name='create_design'),
    path('designs/export/<str:design_id>/', ExportDesignView.as_view(), name='export_design'),
]