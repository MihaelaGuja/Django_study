from django.contrib import admin
from django.urls import path,include

from django.conf import settings # gisving acess to setting.py file
from django.conf.urls.static import static # helps us create a url for our static files


urlpatterns = [
    path('admin/', admin.site.urls),
    path('projects/',include('projects.urls')),
    path('',include('users.urls'))
]
# create route
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# We used a static method, we went into settings, grabbed the URL and connected it to media root. And that's just appended to these patterns here.

# So we're going to set the URL here which we're getting from settings here. We're just taking that and at this point it's just the root domain. And then we're going to point this to document underscore root, and this is going into settings again so that settings.py file and we are going to connect this to media underscore root. So media root is where we send user uploaded content and we just created a file path.
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) # we just set a URL path from static URL into static route, just like we did media URL to media route.
# https://whitenoise.readthedocs.io/en/stable/
# python -m pip install whitenoise
# + in setting.py "whitenoise.middleware.WhiteNoiseMiddleware" 