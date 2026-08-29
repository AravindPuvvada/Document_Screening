from django.contrib.auth import authenticate
from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from .models import DocumentRecord
from .serializers import DocumentRecordSerializer


class IsSuperUser(permissions.BasePermission):
    """
    Allows access only to authenticated superusers.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


class SuperAdminLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': 'Both username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)

        if not user:
            return Response(
                {'error': 'Invalid credentials. Please check your username and password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_superuser:
            return Response(
                {'error': 'Access denied. Only Super Administrators are allowed to log in.'},
                status=status.HTTP_403_FORBIDDEN
            )

        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'username': user.username,
            'email': user.email,
            'is_superuser': user.is_superuser,
        }, status=status.HTTP_200_OK)


class SuperAdminMeView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]

    def get(self, request):
        return Response({
            'username': request.user.username,
            'email': request.user.email,
            'is_superuser': request.user.is_superuser,
        }, status=status.HTTP_200_OK)


class SuperAdminLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        return Response({'message': 'Logged out successfully.'}, status=status.HTTP_200_OK)


class DocumentListCreateView(generics.ListCreateAPIView):
    queryset = DocumentRecord.objects.all().order_by('-created_at')
    serializer_class = DocumentRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]


class DocumentDetailView(generics.RetrieveDestroyAPIView):
    queryset = DocumentRecord.objects.all()
    serializer_class = DocumentRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]


class ProcessDocumentView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]

    def post(self, request, pk):
        try:
            document = DocumentRecord.objects.get(pk=pk)
        except DocumentRecord.DoesNotExist:
            return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

        # Mock AI/OCR & Risk Analysis calculation
        document.extracted_text = "Sample Extracted Data: JOHN DOE, DOB: 01/01/1990, ID: A1234567"
        document.risk_score = 12.5
        document.status = 'VERIFIED'
        document.verification_details = {
            'face_match': True,
            'font_consistency': 'PASS',
            'tampering_detected': False,
            'confidence': 0.96
        }
        document.save()

        serializer = DocumentRecordSerializer(document)
        return Response(serializer.data, status=status.HTTP_200_OK)
