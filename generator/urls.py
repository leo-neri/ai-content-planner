from django.urls import path

from services.views import ContentCalendarView, PostCreationView
from users.views import AccountView
from .views import GeneratorView



urlpatterns = [
    path('', ContentCalendarView.as_view(), name='calendar'),
    path('post/<int:post_idea_id>/', PostCreationView.as_view(), name='create_post'),
    path('account/', AccountView.as_view(), name='account'),
    path('generator/', GeneratorView.as_view(), name='generator'),
]
