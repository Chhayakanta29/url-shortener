from django.urls import path
from .views import CreateShortURLView, RegisterView, URLAnalyticsView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('urls/', CreateShortURLView.as_view(), name='create-url'),
    path('auth/register/', RegisterView.as_view(), name = 'register'),
    path('auth/login/',TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/',TokenRefreshView.as_view(), name='token_refresh'),
    path('urls/<int:pk>/', CreateShortURLView.as_view(), name='url-detail'),
    path('urls/<int:pk>/analytics/', URLAnalyticsView.as_view(),name='url-analytics'),

]