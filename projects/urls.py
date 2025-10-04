from django.urls import path

from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.project_list, name='projects'),
    path('project-create/', views.project_create, name='project_create'),
    path('project-view/<uuid:project_id>/', views.project_detail, name='project_view'),
    path('project-update/<uuid:project_id>/', views.project_update, name='project_update'),
    path('project-delete/<uuid:project_id>/', views.project_delete, name='project_delete')
]