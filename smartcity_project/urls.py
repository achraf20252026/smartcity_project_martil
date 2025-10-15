# smartcity_project/urls.py
from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Toutes les URLs commençant par 'irrigation/' seront gérées par notre app
    path('irrigation/', include('irrigation.urls', namespace='irrigation')),
    path('hydroblock/', include('hydroblock.urls', namespace='hydroblock')),
    path('test-500/', views.test_500_error, name='test_500'),
]

handler404 = 'smartcity_project.views.custom_404_view'
handler500 = 'smartcity_project.views.custom_500_view'