from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Project
from .forms import ProjectForm


def projects(request):
    projects = Project.objects.all()
    context = {'projects':projects}
    return render(request, 'projects/projects.html', context)


def project(request, pk):
    projectObj = Project.objects.get(id=pk)
    # tags = projectObj.tags.all()
    return render(request, 'projects/single-project.html',{'project':projectObj})


def createProject(request):
    form = ProjectForm() # instanciate

    if request.method == 'POST':
        form = ProjectForm(request.POST,request.FILES) #[''] , request.FILES to get the files in the backend afte rsending them
        if form.is_valid():
            form.save()
            return redirect('projects')

    context = {'form':form}
    return render(request,'projects/project_form.html',context)


def updateProject(request,pk):
    project = Project.objects.get(id=pk)  #              ...                1 |
    form = ProjectForm(instance=project)  # project that we want to edit  # 2 |
    #  |1) it's going to take the project model. |2) The model has to match with the model form is for  and it's going to prefill all the form fields with |1) that project's data.

    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project) # instance=project -> leting know what project we updating
               # this data request.POST is going to be sent in to this project  instance=project
        if form.is_valid():
            form.save()
            return redirect('projects')

    context = {'form':form}
    return render(request,'projects/project_form.html',context)


def deleteProject(request,pk):
    project = Project.objects.get(id=pk)

    if request.method == 'POST':
        project.delete()
        return redirect('projects')

    context = {'object':project} # object from the template
    return render(request,'projects/delete_template.html',context)