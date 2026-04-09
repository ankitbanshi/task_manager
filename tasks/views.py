from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from users.permissions import IsActiveUser

from .models import Comment, Task
from .serializers import CommentSerializer, TaskSerializer, TaskStatusSerializer


class TaskListCreateView(generics.ListCreateAPIView):
    queryset = Task.objects.select_related('assigned_to').all()
    serializer_class = TaskSerializer
    permission_classes = [IsActiveUser]
    filterset_fields = ['status', 'assigned_to']
    search_fields = ['title', 'description']

    def get_queryset(self):
        user = self.request.user
        if user.role == user.Role.ADMIN:
            return self.queryset
        return self.queryset.filter(assigned_to=user)

    def create(self, request, *args, **kwargs):
        if request.user.role != request.user.Role.ADMIN:
            return Response(
                {'detail': 'Only admins can create tasks.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().create(request, *args, **kwargs)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.select_related('assigned_to').all()
    serializer_class = TaskSerializer
    permission_classes = [IsActiveUser]

    def get_object(self):
        task = super().get_object()
        user = self.request.user
        if user.role == user.Role.ADMIN:
            return task
        if task.assigned_to_id == user.id:
            return task
        raise PermissionDenied('You do not have permission to access this task.')

    def update(self, request, *args, **kwargs):
        if request.user.role != request.user.Role.ADMIN:
            return Response(
                {'detail': 'Only admins can update tasks.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if request.user.role != request.user.Role.ADMIN:
            return Response(
                {'detail': 'Only admins can delete tasks.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)


@api_view(['PATCH'])
@permission_classes([IsActiveUser])
def update_task_status(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if task.assigned_to_id != request.user.id:
        return Response(
            {'detail': 'Only the assigned user can update task status.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = TaskStatusSerializer(task, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)


class CommentListCreateView(generics.GenericAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsActiveUser]

    def get_task(self):
        task = get_object_or_404(Task, pk=self.kwargs['pk'])
        user = self.request.user
        if user.role == user.Role.ADMIN:
            return task
        if task.assigned_to_id == user.id:
            return task
        raise PermissionDenied(
            'You do not have permission to access comments for this task.'
        )

    def get(self, request, *args, **kwargs):
        task = self.get_task()
        comments = Comment.objects.filter(task=task).select_related('author')
        serializer = self.get_serializer(comments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        task = self.get_task()

        if request.user.role == request.user.Role.ADMIN:
            return Response(
                {'detail': 'Only assigned users can add comments.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = self.get_serializer(
            data=request.data,
            context={'request': request, 'task': task},
        )
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        return Response(
            self.get_serializer(comment).data,
            status=status.HTTP_201_CREATED,
        )