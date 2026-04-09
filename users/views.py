from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .permissions import IsActiveUser, IsAdmin
from .serializers import RegisterSerializer, UserListSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class UserListView(generics.ListAPIView):
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = UserListSerializer
    permission_classes = [IsActiveUser, IsAdmin]


@api_view(['PATCH'])
@permission_classes([IsActiveUser, IsAdmin])
def soft_delete_user(request, pk):
    if request.user.pk == pk:
        return Response(
            {'detail': 'You cannot deactivate your own account.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = get_object_or_404(User, pk=pk)

    if not user.is_active:
        return Response(
            {'detail': 'User is already inactive.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.soft_delete()
    return Response(
        {
            'detail': 'User deactivated successfully.',
            'user_id': user.id,
            'is_active': user.is_active
        },
        status=status.HTTP_200_OK,
    )