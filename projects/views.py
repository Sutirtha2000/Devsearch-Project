from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Project, Review, Tag
from .forms import ProjectForm, ReviewForm
from .utils import searchProjects, paginationProjects
# Create your views here.


def project_list(request):
    projects, search_query = searchProjects(request)
    results = 2
    custom_range, projects = paginationProjects(request, projects, results)
    
    context = {
        'projects': projects,
        'search_query': search_query,
        'custom_range': custom_range
    }
    return render(request, 'projects/projects.html', context)


@login_required(login_url='users:login')
def project_detail(request, project_id=None):
    try:
        project = Project.objects.get(id=project_id)
        profile = request.user.profile
    except ObjectDoesNotExist:
        messages.info(request, 'This Project does not exist !!!')
        return redirect('projects:projects')

    # project = Project.objects.get(id=project_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.owner = profile
            review.project = project
            review.save()
            project.getVoteCount
            messages.success(request, "Your review was succefully submitted !!!")
            return redirect('projects:project_view', project_id)
        else:
            messages.error(request, "Some error occured !!!")
            return redirect('projects:project_view', project_id)
    else:
        form = ReviewForm(None)
        context = {
            'project': project,
            'form': form
        }
        return render(request, 'projects/project_detail.html', context)


@login_required(login_url='users:login')
def project_create(request):
    profile = request.user.profile
    if request.method == 'POST':
        newtags = request.POST.get('newtags').replace(',',  " ").split()
        print(newtags)
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = profile
            project.save()
            for tag in newtags:
                tag, created = Tag.objects.get_or_create(name=tag)
                project.tags.add(tag)
            return redirect('users:account')
    else:
        form = ProjectForm()
        context = {
            'form': form
        }
        return render(request, 'projects/project_form.html', context)


@login_required(login_url='users:login')
def project_update(request, project_id=None):
    try:
        # 2. Try to fetch the project
        profile = request.user.profile
        project = profile.project_set.get(id=project_id)
        # 3. Normal update logic
        if request.method == 'POST':
            newtags = request.POST.get('newtags').replace(',', " ").split()
            form = ProjectForm(request.POST, request.FILES, instance=project)
            if form.is_valid():
                form.save()
                for tag in newtags:
                    tag, created = Tag.objects.get_or_create(name=tag)
                    project.tags.add(tag)
                messages.success(request, "Project updated successfully!")
                return redirect('projects:project_view', project_id=project.id)
        else:
            form = ProjectForm(instance=project)

        return render(request, 'projects/project_form.html', {
            'form': form,
            'project': project
        })
    except Project.DoesNotExist:
        messages.error(request, "This project does not exist!")
        return redirect('users:account')


@login_required(login_url='users:login')
def project_delete(request, project_id=None):
    try:
        project = Project.objects.get(id=project_id)
        project.delete()
        messages.success(request, "Project deleted successfully !!!")
    except Project.DoesNotExist:
        messages.error(request, "This Project does not exist !!!")
    return redirect('users:account')