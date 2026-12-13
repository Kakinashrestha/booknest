
"""
URL configuration for booknest_project project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from store import views as store_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication URLs
    path('register/', store_views.register_view, name='register'),
    path('login/', store_views.login_view, name='login'),
    path('logout/', store_views.logout_view, name='logout'),

    # Store application URLs
    path('', include('store.urls')),
]

# Serve uploaded media files during development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
