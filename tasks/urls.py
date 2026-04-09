from django.urls import path

from .views import (
    CommentListCreateView,
    TaskDetailView,
    TaskListCreateView,
    update_task_status,
)


urlpatterns = [
    path('tasks/', TaskListCreateView.as_view(), name='task-list-create'),
    path('tasks/<int:pk>/', TaskDetailView.as_view(), name='task-detail'),
    path('tasks/<int:pk>/status/', update_task_status, name='task-status-update'),
    path('tasks/<int:pk>/comments/', CommentListCreateView.as_view(), name='task-comments'),
]
