from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GeneratorViewSet

router = DefaultRouter()
router.register(r'generator', GeneratorViewSet, basename='generator')

urlpatterns = [
    path('', include(router.urls)),
]
