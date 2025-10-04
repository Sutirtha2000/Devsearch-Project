from django.urls import path

from . import views

app_name = 'users'

urlpatterns = [
    path('', views.profiles, name='profiles'),
    path('login/', views.loginUser, name='login'),
    path('logout/', views.logoutUser, name='logout'),
    path('register/', views.registerUser, name='register'),
    path('profile/<uuid:profile_id>/', views.userProfile, name='user-profile'),
    path('account/', views.userAccount, name='account'),
    path('inbox/', views.inbox, name='inbox'),
    path('edit-account/', views.editAccount, name='edit_account'),
    path('create-skill/', views.createSkill, name='create_skill'),
    path('update-skill/<uuid:skill_id>/', views.updateSkill, name='update_skill'),
    path('delete-skill/<uuid:skill_id>/', views.deleteSkill, name='delete_skill'),
    path('message-details/<uuid:msg_id>/', views.messageView, name='message_detail'),
    path('send-message/<uuid:profile_id>/', views.createMessage, name='create_message')
]