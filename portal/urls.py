from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    CharacterSheetCreateView,
    CharacterSheetDetailView,
    CharacterSheetUpdateView,
    DashboardView,
    EventModerationListView,
    EventReportCreateView,
    EventReportDetailView,
    HomePageView,
    RegisterView,
    change_event_status,
    submit_character,
)

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("characters/create/", CharacterSheetCreateView.as_view(), name="character_create"),
    path("characters/<int:pk>/", CharacterSheetDetailView.as_view(), name="character_detail"),
    path("characters/<int:pk>/edit/", CharacterSheetUpdateView.as_view(), name="character_edit"),
    path("characters/<int:pk>/submit/", submit_character, name="character_submit"),
    path("events/create/", EventReportCreateView.as_view(), name="event_create"),
    path("events/<int:pk>/", EventReportDetailView.as_view(), name="event_detail"),
    path("admin/events/", EventModerationListView.as_view(), name="event_moderation"),
    path("admin/events/<int:pk>/<str:status>/", change_event_status, name="event_change_status"),
]
