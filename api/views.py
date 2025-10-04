from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from .serializers import ProjectSerializer
from projects.models import Project, Review, Tag


@api_view(['GET'])
def getRoutes(request):
    routes = [
        {'GET': '/api/projects'},
        {'GET': '/api/projects/id'},
        {'POST': '/api/projects/id/vote'},

        {'POST': '/api/users/token'},
        {'POST': '/api/users/token/refresh'},
    ]

    return JsonResponse(routes, safe=False)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getProjects(request):
    projects = Project.objects.all()
    serializers = ProjectSerializer(projects, many=True)

    return Response(serializers.data)


@api_view(['GET'])
def getProjectDetails(request, project_id=None):
    project = Project.objects.get(id=project_id)
    serializer = ProjectSerializer(project, many=False)

    return Response(serializer.data)


@api_view(['POST', 'PUT'])
# @permission_classes(IsAuthenticated)
def updateProjectVote(request, project_id=None):
    profile = request.user.profile
    project = Project.objects.get(id=project_id)

    review, created = Review.objects.get_or_create(
        owner=profile,
        project=project
    )

    review.value = request.data.get('value')
    print(request.data.get('value'))
    review.save()
    project.getVoteCount

    serializer = ProjectSerializer(project, many=False)
    return Response(serializer.data)


@api_view(['DELETE'])
def removeTag(request):
    tagId = request.data.get('tag')
    projectId = request.data.get('project')

    project = Project.objects.get(id=projectId)
    tag = Tag.objects.get(id=tagId)

    project.tags.remove(tag)

    return Response("Tag was removed !!!")