from rest_framework.permissions import BasePermission


class IsActiveUser(BasePermission):
    message = "Your account is inactive."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active)


class IsAdmin(BasePermission):
    message = "Only admins can perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and
            user.is_authenticated and
            user.is_active and
            user.role == user.Role.ADMIN
        )


class IsTaskAssignee(BasePermission):
    message = "You can only access tasks assigned to you."

    def has_object_permission(self, request, view, obj):
        return obj.assigned_to == request.user and request.user.is_active


class IsAdminOrAssignee(BasePermission):
    message = "You don't have permission to access this task."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_active:
            return False
        if user.role == user.Role.ADMIN:
            return True
        return obj.assigned_to == user