from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Profile, Message
from .forms import CustomUserCreationForm,ProfileForm , SkillForm, MessageForm
from .utils import searchProfiles, paginateProfiles


def loginUser(request):
    page = 'login'
     # redirect user to profiles page if he is authentificated and types login in the url:
    if request.user.is_authenticated:
        return redirect('profiles')

    if request.method == 'POST':
        username = request.POST['username'].lower() # extracting by form fileds (name="username")
        password = request.POST['password']

        try:
            user = User.objects.get(username=username) # cheking is user exists
        except:
            messages.error(request, 'Username does not exist')

        user = authenticate(request, username=username, password=password)  # 'authenticate' will take in the username and password and it will make sure that the password matches the username and it will return back either the user instance or it's going to return none. So in this case, we're going to set request first.
            # goes in the database and if it findes a user that matches the username and password then its going to return back that user

        if user is not None:
            login(request, user) # loging the user in , creating session for this user in the database. So in that sessions table, then it's also going to get that session and it's going to add that into our browser's cookies.
            return redirect(request.GET['next'] if 'next' in request.GET else 'account') #3. if they came from the rewiew log in needed send them back to the next confinguration , otherwise redirect them to their account

        else:
            messages.error(request, 'Username OR password is incorrect')

    return render(request, 'users/login_register.html')


def logoutUser(request):
    logout(request)
    messages.info(request,'user loged out')
    return redirect('login')


def registerUser(request):
    page = 'register'
    form = CustomUserCreationForm()
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)# give a instance of the user before creating the user
            # So this right here is going to go ahead and actually create a user object for us and we can actually hold the user before we're really processing it. So why we want to do this is if we want to modify something.
            user.username = user.username.lower()
            user.save() # :culd do form.save() and do the rest in the frontend
            
            messages.success(request,'User created')

            login(request,user) # logs the user in 
            return redirect('edit-account')
        else:
            messages.error(request,'error has occurred during registartion')
        
    context = {'page':page,'form':form}
    return render(request,'users/login_register.html',context)



# Create your views here.
def profiles(request):
    profiles, search_query = searchProfiles(request)

    custom_range, profiles = paginateProfiles(request,profiles,6)

    #profiles = Profile.objects.all()
    context = {'profiles':profiles,'search_query':search_query,'custom_range':custom_range}
    return render(request,'users/profiles.html',context)


def userProfile(request,pk):
    profile = Profile.objects.get(id=pk)
    topSkills = profile.skill_set.exclude(description__exact="") # child object, exclude every skill that has a empty description
    otherSkills =  profile.skill_set.filter(description="") # give all the skills that have a empty description

    context = {'profile':profile,'topSkills': topSkills,'otherSkills':otherSkills}
    return render(request,'users/user-profile.html', context)


@login_required(login_url='login')
def userAccount(request):
    profile = request.user.profile # getting the user profile ,request the one to one relationship

    skills = profile.skill_set.all()
    projects = profile.project_set.all()

    context = {'profile':profile,'skills': skills,'projects': projects}
    return render(request,'users/account.html',context)


@login_required(login_url='login')
def editAccount(request):
    profile = request.user.profile
    form = ProfileForm(instance=profile) # instance prefills with profile information

    if request.method == 'POST':
        form =  ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()

            return redirect('account')

    context = {'form':form}
    return render(request,'users/profile_form.html',context)



@login_required(login_url='login')
def createSkill(request):
    profile = request.user.profile
    form = SkillForm()

    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.owner = profile
            skill.save()
            messages.success(request, 'Skill was added successfully!')
            return redirect('account')

    context = {'form': form}
    return render(request, 'users/skill_form.html', context)


@login_required(login_url='login')
def updateSkill(request, pk):
    profile = request.user.profile
    skill = profile.skill_set.get(id=pk)
    form = SkillForm(instance=skill) # initializes a SkillForm form instance with the data from an existing skill instance. This is typically used when you want to pre-fill the form with the data of a specific skill instance for editing or viewing purposes.

    if request.method == 'POST':
        form = SkillForm(request.POST, instance=skill) # request.POST is used to populate the form with the data submitted via POST request, and instance=skill is used to specify that the form is being initialized or updated with an existing instance of the Skill model identified by skill
        if form.is_valid():
            form.save()
            messages.success(request, 'Skill was updated successfully!')
            return redirect('account')

    context = {'form': form}
    return render(request, 'users/skill_form.html', context)


@login_required(login_url='login')
def deleteSkill(request, pk):
    profile = request.user.profile
    skill = profile.skill_set.get(id=pk) # getting the skill from the profile andquering it by pk
    if request.method == 'POST':
        skill.delete()
        messages.success(request, 'Skill was deleted successfully!')
        return redirect('account')

    context = {'object': skill}
    return render(request, 'delete_template.html', context)


@login_required(login_url='login')
def inbox(request):
    profile = request.user.profile
    messageRequests = profile.messages.all() # Django, when you define a ForeignKey or a OneToOneField in a model, the related objects are accessed using the lowercase name of the related model. In this case, since the Profile model likely has a ForeignKey or OneToOneField to the Message model, the related objects are accessed using profile.messages.all(). 
    # Changing it to profile.message.all() or profile.Message.all() would not work because Django uses the lowercase name of the related model for these relationships.
    unreadCount = messageRequests.filter(is_read=False).count()

    context = {'messageRequests': messageRequests,'unreadCount':unreadCount}
    return render(request,'users/inbox.html',context)



@login_required(login_url='login')
def viewMessage(request, pk):
    profile = request.user.profile
    message = profile.messages.get(id=pk) # why s? , because .objects not .object?
    if message.is_read == False:
        message.is_read = True
        message.save()

    context = {'message': message}
    return render(request, 'users/message.html', context)


def createMessage(request, pk):
    recipient = Profile.objects.get(id=pk)
    form = MessageForm()

    try:
        sender = request.user.profile
    except:
        sender = None

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = sender # This line assigns the sender (which is typically the profile of the user sending the message) to the sender field of the message object. It associates the sender's profile with the message being created, indicating who sent the message.
            message.recipient = recipient

            if sender: # if sender has something (request.user.profile) the fill
                message.name = sender.name
                message.email = sender.email
            message.save()

            messages.success(request, 'Your message was successfully sent!')
            return redirect('user-profile', pk=recipient.id)

    context = {'recipient': recipient, 'form': form}
    return render(request, 'users/message_form.html', context)