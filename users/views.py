from django.shortcuts import render, redirect
from django.http import Http404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User

from .forms import CustomUserCreationForm, EditProfileForm, SkillCreationForm, MessageForm
from .models import Profile, Skill
from .utils import searchProjects, paginationProfiles
# Create your views here.



def profiles(request):
    profiles, search_query = searchProjects(request)
    results = 1
    custom_range, profiles = paginationProfiles(request, profiles, results)
    context = {
        'profiles': profiles,
        'search_query': search_query,
        'custom_range': custom_range
    }
    return render(request, 'users/profiles.html', context)


def userProfile(request, profile_id=None):
    try:
        profile = Profile.objects.get(pk=profile_id)
        topSkills = profile.skills.exclude(description__exact="")
        otherSkills = profile.skills.filter(description="")
        context = {
            'profile': profile,
            'topSkills': topSkills,
            'otherSkills': otherSkills
        }
        return render(request, 'users/user-profile.html', context)
    except Profile.DoesNotExist:
        messages.error(request, "This profile does  not exist !!!")
        return redirect('users:profiles')


def loginUser(request):
    if request.user.is_authenticated:
        return redirect('users:account')
    
    if request.method == 'POST':
        username = request.POST.get('username').lower()
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, "User does not exist !!! Please Sign Up the User.")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "You are Logged In successfully !!!")
            return redirect(request.GET['next'] if 'next' in request.GET else 'users:account')
        else:
            messages.error(request, "Username or Password is mismatched !!!")
            return redirect('users:login')
    else:
        return render(request, 'users/login_page.html')


def logoutUser(request):
    logout(request)
    messages.success(request, "You are logged out successfully !!!")
    return redirect('users:login')


def registerUser(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()
            messages.success(request, "User account was created !!!")
            login(request, user)
            return redirect('users:edit_account')
        else:
            messages.error(request, 'Some Error occured !!!')
            return redirect('users:profiles')
    else:
        form = CustomUserCreationForm()
        context = {
            'form': form
        }
        return render(request, 'users/signUp.html', context)


@login_required(login_url='users:login')
def userAccount(request):
    profile = request.user.profile
    skills = profile.skills.all()
    projects = profile.project_set.all()

    context = {
        'profile': profile,
        'skills': skills,
        'projects': projects
    }
    return render(request, 'users/account.html', context)


@login_required(login_url='users:login')
def editAccount(request):
    try:
        profile = request.user.profile
    except:
        messages.error(request, "This Profile doesn't exist !!!")
        return redirect('users:account')
    
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Updates saved Successfully !!!")
            return redirect('users:account')
        else:
            messages.error(request, "Some Error Occured !!!")
            return redirect('users:paccount')
    else:
        form = EditProfileForm(instance=profile)
        context = {
            'form': form
        }
        return render(request, 'users/profile_form.html', context)

@login_required(login_url='users:login')
def createSkill(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = SkillCreationForm(request.POST)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.owner = profile
            skill.save()
            return redirect('users:account')
        else:
            messages.error(request, "Some Error Occured !!!")
            return redirect('users:account')
    else:
        form = SkillCreationForm()
        context = {
            'form': form
        }
        return render(request, 'users/skill_form.html', context)


@login_required(login_url='users:login')
def updateSkill(request, skill_id=None):
    try:
        profile = request.user.profile
        skill = profile.skills.get(pk=skill_id)
    except:
        messages.error(request, "This Skill doesn't exist !!!")
        return redirect('users:account')
    
    if request.method == 'POST':
        form = SkillCreationForm(request.POST, instance=skill)
        if form.is_valid():
            skill.save()
            messages.success(request, "Skill has been updated successfully !!!")
            return redirect('users:account')
        else:
            messages.error(request, "Some Error Occured !!!")
            return redirect('users:account')
    else:
        form = SkillCreationForm(instance=skill)
        context = {
            'form': form
        }
        return render(request, 'users/skill_form.html', context)


@login_required(login_url='users:login')
def deleteSkill(request, skill_id=None):
    try:
        profile = request.user.profile
        skill = profile.skills.get(pk=skill_id)
        if request.method == 'POST':
            skill.delete()
            messages.success(request, "Skill deleted successfully !!!")
            return redirect('users:account')
        else:
            context = {
                'object' : skill
            }
            return render(request, 'delete_page.html', context)
    except:
        messages.error(request, "This Skill doesn't exist !!!")
        return redirect('users:account')


@login_required(login_url='users:login')
def inbox(request):
    profile = request.user.profile
    messageReq = profile.messages.all()
    unreadCount = messageReq.filter(is_read=False).count()
    context = {
        'unreadCount' : unreadCount,
        'messageReq' : messageReq
    }
    return render(request, 'users/inbox.html', context)


@login_required(login_url='users:login')
def messageView(request, msg_id=None):
    try:
        profile = request.user.profile
        message = profile.messages.get(id=msg_id)

        if message.is_read == False:
            message.is_read = True
            message.save()
        
        context = {
            'message': message
        }
        return render(request, 'users/message.html', context)
    except:
        messages.error(request, "This message does not exist !!!")
        return redirect('users:inbox')


def createMessage(request, profile_id=None):
    try:
        recipient = Profile.objects.get(pk=profile_id)
    except:
        raise Http404("This page does not exist")

    try:
        sender = request.user.profile
    except:
        sender = None
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = sender
            message.recipient = recipient

            if sender is not None:
                message.name = sender.name
                message.email = sender.email
            
            message.save()
            messages.success(request, "Your message is successfully sent !!!")
            return redirect('users:user-profile', profile_id=profile_id)
        else:
            messages.error(request, "Some error occured !!!")
            return redirect('users:create_message', profile_id=profile_id)
    else:
        form = MessageForm()
        context = {
            'profile': recipient,
            'form': form
        }
        return render(request, 'users/message_form.html', context)