from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, Task

User = get_user_model()


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_inactive = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status',
            'assigned_to', 'assigned_to_inactive',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'assigned_to_inactive']

    def validate(self, data):
        user = data.get('assigned_to')
        if user and not user.is_active:
            raise serializers.ValidationError(
                "Cannot assign a task to an inactive user."
            )
        return data

    def get_assigned_to_inactive(self, obj):
        return not obj.assigned_to.is_active


class TaskStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'status', 'updated_at']
        read_only_fields = ['id', 'updated_at']

    def validate_status(self, value):
        allowed = [choice[0] for choice in Task.Status.choices]
        if value not in allowed:
            raise serializers.ValidationError(
                f"Invalid status. Choose from: {allowed}"
            )

        if not self.instance:
            return value

        transitions = {
            Task.Status.TODO: [Task.Status.TODO, Task.Status.IN_PROGRESS],
            Task.Status.IN_PROGRESS: [Task.Status.IN_PROGRESS, Task.Status.DONE],
            Task.Status.DONE: [Task.Status.DONE],
        }
        current_status = self.instance.status
        allowed_next = transitions.get(current_status, [current_status])
        if value not in allowed_next:
            raise serializers.ValidationError(
                f"Status can only move from {current_status} to {allowed_next}."
            )

        return value


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.EmailField(source='author.email', read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'task', 'author_email', 'text', 'created_at']
        read_only_fields = ['id', 'task', 'author_email', 'created_at']

    def validate_text(self, value):
        if not value.strip():
            raise serializers.ValidationError("Comment cannot be empty.")
        return value

    def create(self, validated_data):
        request = self.context['request']
        task = self.context.get('task')
        if not task:
            raise serializers.ValidationError("Task context is missing.")
        return Comment.objects.create(
            task=task,
            author=request.user,
            **validated_data,
        )