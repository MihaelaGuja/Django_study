from django.db.models import Q
from .models import Project, Tag
from django.core.paginator import Paginator, PageNotAnInteger,EmptyPage

def paginateProjects(request,projects,results):
    page = request.GET.get('page')
    #results = 3
    paginator = Paginator(projects,results)

    try:
        projects = paginator.page(page)
    except PageNotAnInteger:
        page = 1
        projects = paginator.page(page)
    except EmptyPage:
        page = paginator.num_pages
        projects = paginator.page(page)

    leftIndex = (int(page) - 4) # showing only 3 pages
    rightIndex = (int(page) + 5)

    if leftIndex < 1:
        leftIndex = 1

    if rightIndex > paginator.num_pages:
        rightIndex = paginator.num_pages+1    

    custom_range = range(leftIndex,rightIndex)

    return custom_range,projects



def searchProjects(request):
    search_query = '' 
    if request.GET.get('search_query'): 
        search_query = request.GET.get('search_query')

    tags = Tag.objects.filter(name__icontains=search_query) 

    projects = Project.objects.distinct().filter(
        Q(title__icontains=search_query) |
        Q(description__icontains=search_query) |
        Q(owner__name__icontains=search_query) | # querrying by parent item
        Q(tags__in=tags) # So the project model has a attribute called tags here. So it's a many to many field. So that's what I meant by it's a little bit different from a skill. So we can just go into tags and then we're saying in. So we want to know that this project, if we look at the tags query set in the project, does it contain a tag that's in this query set? So in this filter?
    )
    return projects, search_query