from django.core import paginator
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

from django.contrib import messages
from .models import Project, Tag
from .forms import ProjectForm
from .utils import searchProjects,paginateProjects

def projects(request):
    projects, search_query = searchProjects(request)

    custom_range, projects = paginateProjects(request,projects,6)

    #projects = Project.objects.all()
    context = {'projects':projects,'search_query':search_query,'custom_range':custom_range}
    return render(request, 'projects/projects.html', context)


def project(request, pk):
    projectObj = Project.objects.get(id=pk)
    # tags = projectObj.tags.all()
    return render(request, 'projects/single-project.html',{'project':projectObj})


@login_required(login_url="login") # if your not loged in and thry to go to this page you will be sent to login page
def createProject(request):
    profile = request.user.profile #getting loged in user
    form = ProjectForm() # instanciate

    if request.method == 'POST':
        form = ProjectForm(request.POST,request.FILES) #[''] , request.FILES to get the files in the backend afte rsending them
        if form.is_valid():
            project = form.save(commit=False) # gives instance of project
            project.owner = profile # setting the curectley logedin user to the project
            project.save()
            return redirect('account')

    context = {'form':form}
    return render(request,'projects/project_form.html',context)


@login_required(login_url="login")
def updateProject(request,pk):
    profile = request.user.profile # geting OneToOneField realtionship

    project = profile.project_set.get(id=pk) # gives us all the projects of the user
    #,  So if a user tries to visit this route and that is not in their list of projects, this is going to hrow back an error that's going to ensure that only the owner can update that

    #project = Project.objects.get(id=pk)  #              ...                1 |
    form = ProjectForm(instance=project)  # project that we want to edit  # 2 |
    #  |1) it's going to take the project model. |2) The model has to match with the model form is for  and it's going to prefill all the form fields with |1) that project's data.

    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project) # instance=project -> leting know what project we updating
               # this data request.POST is going to be sent in to this project  instance=project
        if form.is_valid():
            form.save()
            return redirect('account')

    context = {'form':form}
    return render(request,'projects/project_form.html',context)


@login_required(login_url="login")
def deleteProject(request,pk):
    profile = request.user.profile
    project = profile.project_set.get(id=pk)
    #project = Project.objects.get(id=pk)

    if request.method == 'POST':
        project.delete()
        return redirect('projects')

    context = {'object':project} # object from the template
    return render(request,'delete_template.html',context)





