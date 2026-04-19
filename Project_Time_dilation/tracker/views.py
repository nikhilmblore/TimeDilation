from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from .forms import SignUpForm, TimeEntryForm, TaskCategoryForm, ProjectForm, TaskForm
from .models import TaskCategory, Project, Task

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password1"],
            )
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
    else:
        form = AuthenticationForm()
    
    return render(request, "registration/login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("login")

def home_view(request):
    if request.user.is_authenticated:
        form = TimeEntryForm(user=request.user)
    else:
        form = None
    return render(request, "home.html", {"form": form})


# API Endpoints for AJAX requests
@require_http_methods(["POST"])
def api_create_category(request):
    """Create a new category via AJAX"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        
        if not name:
            return JsonResponse({'error': 'Category name is required'}, status=400)
        
        category = TaskCategory.objects.create(
            name=name,
            owner=request.user,
            created_by=request.user
        )
        
        return JsonResponse({
            'success': True,
            'id': category.id,
            'name': category.name
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["POST"])
def api_create_project(request):
    """Create a new project via AJAX"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        
        if not name:
            return JsonResponse({'error': 'Project name is required'}, status=400)
        
        project = Project.objects.create(
            name=name,
            owner=request.user,
            created_by=request.user
        )
        
        return JsonResponse({
            'success': True,
            'id': project.id,
            'name': project.name
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["POST"])
def api_create_task(request):
    """Create a new task via AJAX"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        category_id = data.get('category_id')
        
        if not name:
            return JsonResponse({'error': 'Task name is required'}, status=400)
        
        if not category_id:
            return JsonResponse({'error': 'Category is required'}, status=400)
        
        try:
            category = TaskCategory.objects.get(id=category_id, owner=request.user)
        except TaskCategory.DoesNotExist:
            return JsonResponse({'error': 'Category not found'}, status=404)
        
        task = Task.objects.create(
            name=name,
            category=category,
            owner=request.user,
            created_by=request.user
        )
        
        return JsonResponse({
            'success': True,
            'id': task.id,
            'name': task.name
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def api_get_categories(request):
    """Get all categories for the current user"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    categories = TaskCategory.objects.filter(owner=request.user).values('id', 'name')
    return JsonResponse(list(categories), safe=False)


@require_http_methods(["GET"])
def api_get_projects(request):
    """Get all projects for the current user"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    projects = Project.objects.filter(owner=request.user).values('id', 'name')
    return JsonResponse(list(projects), safe=False)


@require_http_methods(["GET"])
def api_get_tasks(request):
    """Get all tasks for the current user"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    tasks = Task.objects.filter(owner=request.user).values('id', 'name')
    return JsonResponse(list(tasks), safe=False)
