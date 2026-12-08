from django.urls import path
from .views import CreateShortURLView

urlpatterns = [
    path('urls/', CreateShortURLView.as_view(), name='create-url'),
]