from .models import Profile, Skill
from django.db.models import Q
from django.core.paginator import Paginator, PageNotAnInteger,EmptyPage


def paginateProfiles(request, profiles, results):
    page = request.GET.get('page')
    #results = 3
    paginator = Paginator(profiles, results)

    try:
        profiles = paginator.page(page)
    except PageNotAnInteger:
        page = 1
        profiles = paginator.page(page)
    except EmptyPage:
        page = paginator.num_pages
        profiles = paginator.page(page)

    leftIndex = (int(page) - 4) # showing only 3 pages

    if leftIndex < 1:
        leftIndex = 1

    rightIndex = (int(page) + 5)

    if rightIndex > paginator.num_pages:
        rightIndex = paginator.num_pages + 1

    custom_range = range(leftIndex, rightIndex)

    return custom_range, profiles


def searchProfiles(request):
    search_query = '' # So this search query will actually be passed into the filter that we add basically on every request. But if we don't have any data from the front end, we want to make sure it's an empty string so it doesn't actually ruin our filter.
    if request.GET.get('search_query'): # if request if method GET we extract search_query value
        search_query = request.GET.get('search_query')
        #: So if we get a query from the front end, let's go ahead and set the variable of search query to what we get from the front end. So the only reason why we're running this check is to see if we have anything and we'll change that from an empty string to what we have in the front end. So that basically means let's apply this filter.

    skills = Skill.objects.filter(name__icontains=search_query)
    profiles = Profile.objects.distinct().filter(Q(name__icontains=search_query) | 
                                      Q(short_intro__icontains=search_query)|
                                      Q(skill__in=skills) #So we want to know, does the profile have a skill that's listed in this query set?
                                      )
    return profiles, search_query