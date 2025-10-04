from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from . import views

urlpatterns = [
    path('users/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('users/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('', views.getRoutes, name='get_routes'),
    path('projects/', views.getProjects, name='projects'),
    path('projects/<str:project_id>/', views.getProjectDetails, name='project_detail'),
    path('projects/<str:project_id>/vote/', views.updateProjectVote, name='update_project_vote')
]