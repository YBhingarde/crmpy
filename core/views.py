from django.contrib.auth.views import LoginView
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

class CustomLoginView(LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = False  # Login asel tar loop banu naye mhanun False thevlay

    def get_success_url(self):
        # Login zalyavar user la seedha Central Hub (/) var pathva
        return '/'


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'home.html'
    login_url = '/login/'  # Jar user logged in nasel tar tyala login page var pathvun deil