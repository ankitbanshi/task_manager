from rest_framework.permissions import BasePermission

from users.permissions import IsActiveUser, IsAdmin


class IsTaskAssignee(BasePermission):
    message = "You can only access tasks assigned to you."

    def has_object_permission(self, request, view, obj):
        return (
            obj.assigned_to_id == request.user.id and
            request.user.is_active
        )


class IsAdminOrTaskAssignee(BasePermission):
    message = "You do not have permission to access this task."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_active:
            return False
        if user.role == user.Role.ADMIN:
            return True
        return obj.assigned_to_id == user.id


class IsCommentAuthorOrAdmin(BasePermission):
    message = "You do not have permission to access this comment."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_active:
            return False
        if user.role == user.Role.ADMIN:
            return True
        return obj.author_id == user.id