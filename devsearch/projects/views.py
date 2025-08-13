from django.core import paginator
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, Tag
from .forms import ProjectForm, ReviewForm
from .utils import searchProjects,paginateProjects

def projects(request):
    projects, search_query = searchProjects(request)

    custom_range, projects = paginateProjects(request,projects,6)

    #projects = Project.objects.all()
    context = {'projects':projects,'search_query':search_query,'custom_range':custom_range}
    return render(request, 'projects/projects.html', context)


def project(request, pk):
    projectObj = Project.objects.get(id=pk)
    form = ReviewForm()

    if request.method == 'POST': # if we post the data
        form = ReviewForm(request.POST) # gives us back the vote and the comment there
        review = form.save(commit=False) # to get the instance of that review. So we actually need to set the user to this review. So that's why we're getting it.
        review.project = projectObj # So we never actually set it from the front end. So we need to set the project and in this case we call the project Project Object.
            # The `.project` in `review.project = projectObj` likely comes from the `Project` model imported at the beginning of the file: `from .models import Project`. This import allows you to reference the `Project` model using `.project` in your code.
        review.owner = request.user.profile # we want to set the user, set the project, set the user so the user
            # The `.owner` attribute in `review.owner = request.user.profile` is a field defined in the `Review` model. It seems to represent the owner or creator of the review. This field is set to the profile of the user who submitted the review in this context.
        #           The `review.` in `review.owner = request.user.profile` and `review.project = projectObj` is used to access attributes of the `review` object. In this context, `review` is an instance of the `ReviewForm` class, and `.owner` and `.project` are attributes of this instance where data is being assigned.
        #           In Python, when you create an instance of a class, such as ReviewForm, you can access and modify attributes of that instance using the . notation. -> So, when you write review.owner = request.user.profile, you are setting the owner attribute of the review instance to the profile attribute of the user object obtained from the request. This allows you to work with the data associated with that specific instance of the ReviewForm class.
        review.save()
        #           : -> It is responsible for processing form data submitted by a user, creating a new review object, associating it with a project, setting the owner of the review, and saving it to the database. 
        projectObj.getVoteCount # updated project vote count

        messages.success(request, 'Your review was successfully submitted!')
        return redirect('project', pk=projectObj.id) # we need to pass a dinamic vlaue so it knows the exact project that we are redirecting to , redirecting to refressh the form
    
    
    # tags = projectObj.tags.all()
    return render(request, 'projects/single-project.html',{'project':projectObj,'form':form})


@login_required(login_url="login") # if your not loged in and thry to go to this page you will be sent to login page
def createProject(request):
    profile = request.user.profile #getting loged in user
    form = ProjectForm() # instanciate

    if request.method == 'POST':
        form = ProjectForm(request.POST,request.FILES) #[''] , request.FILES to get the files in the backend afte rsending them
        if form.is_valid():
            project = form.save(commit=False) # gives instance of project
            project.owner = profile # setting the curectley loged in user to the project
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





