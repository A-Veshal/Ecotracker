from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_input, name='home'),
    path('result/', views.result, name='result'),
    # path('dashboard/', views.dashboard, name='dashboard'),  # Removed for now
]
