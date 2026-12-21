from django.urls import path
from .views import ContentCalendarView, PostCreationView, MoreIdeasView

urlpatterns = [
    path('content-calendar/', ContentCalendarView.as_view(), name='content_calendar'),
    path('create-post/<int:post_idea_id>/', PostCreationView.as_view(), name='create_post'),
    path('create-post/<int:post_idea_id>/more-ideas/', MoreIdeasView.as_view(), name='more_ideas'),
]
