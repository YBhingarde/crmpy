from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LogoutView
from django.conf import settings
from django.conf.urls.static import static

from core.views import CustomLoginView, HomeView

urlpatterns = [
    # Root URL var aata Central Hub disel (Fakt logged-in users sathi)
    path('', HomeView.as_view(), name='home'),
    
    # Login Gateway URL
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),

    # Admin Panel
    path('admin/', admin.site.urls),
    
    # App URLs
    path('hr/', include('hr.urls')),           
    path('crewing/', include('crewing.urls')), 
    path('reception/', include('reception.urls')),
    path('bdm/', include('bdm.urls')),
    path('accounts/', include('accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)