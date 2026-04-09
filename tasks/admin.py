from django.contrib import admin

from django.contrib import admin

from .models import Comment, Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display  = ('id', 'title', 'status', 'assigned_to', 'created_at', 'updated_at')
    list_filter   = ('status', 'created_at', 'updated_at')
    search_fields = ('title', 'description', 'assigned_to__email')
    ordering      = ('-created_at',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ('id', 'task', 'author', 'created_at')
    list_filter   = ('created_at',)
    search_fields = ('task__title', 'author__email', 'text')
    ordering      = ('-created_at',)