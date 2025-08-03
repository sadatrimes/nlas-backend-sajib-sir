from django.contrib import admin
from django.urls import path
from django.conf.urls import include
from django.urls import re_path as url
from django.conf.urls.static import static
from django.conf import settings

from django.apps import apps
from rest_framework import routers

# /Volumes/dssDevelopment/djangular/APIs/APIs/views.py
from APIs.views import home,upload,upload_file, get_uploaded_files
import observed.views as observedViews


from APIs import urls

router = routers.DefaultRouter()

urlpatterns = [

    path('admin_tools/',include('admin_tools.urls')),
    path('admin/', admin.site.urls),


    path('observed/',include('observed.urls')),
    path('observedClimatology/',include('observedClimatology.urls')),
    path('forecast/',include('forecast.urls')),

    path('climatology/',include('climatology.urls')),
    path('transport/',include('transport.urls')),

    path('', home, name='home'),
    path('upload/', upload_file, name='upload'),
    path('uploaded_files/', get_uploaded_files, name='get_uploaded_files'),

    path('figureByParameter/<slug:slug>/', observedViews.figureByParameter),

    # path('template/',views.template_view),
    # path('scripts/',views.runScript,name='script')
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
