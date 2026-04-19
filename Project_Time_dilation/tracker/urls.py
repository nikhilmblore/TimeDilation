# tracker/urls.py
from django.urls import path
from .views import (
    signup_view, home_view, login_view, logout_view,
    api_create_category, api_create_project, api_create_task,
    api_get_categories, api_get_projects, api_get_tasks
)

urlpatterns = [
    path("accounts/login/", login_view, name="login"),
    path("accounts/logout/", logout_view, name="logout"),
    path("accounts/signup/", signup_view, name="signup"),
    path("", home_view, name="home"),
    # API endpoints
    path("api/categories/create/", api_create_category, name="api_create_category"),
    path("api/categories/", api_get_categories, name="api_get_categories"),
    path("api/projects/create/", api_create_project, name="api_create_project"),
    path("api/projects/", api_get_projects, name="api_get_projects"),
    path("api/tasks/create/", api_create_task, name="api_create_task"),
    path("api/tasks/", api_get_tasks, name="api_get_tasks"),
]