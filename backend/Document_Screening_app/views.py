import os
import tempfile

from django.contrib.auth import authenticate

from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.parsers import MultiPartParser, FormParser

from .models import DocumentRecord
from .serializers import DocumentRecordSerializer

from .ocr.extractor import extract_text
from .mrz.parser import parse_mrz_from_ocr


# =========================================================
# SUPER ADMIN PERMISSION
# =========================================================

class IsSuperUser(permissions.BasePermission):
    """
    Allows access only to authenticated superusers.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


# =========================================================
# SUPER ADMIN LOGIN
# =========================================================

class SuperAdminLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {
                    'error': 'Both username and password are required.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(
            username=username,
            password=password
        )

        if not user:
            return Response(
                {
                    'error': (
                        'Invalid credentials. '
                        'Please check your username and password.'
                    )
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_superuser:
            return Response(
                {
                    'error': (
                        'Access denied. '
                        'Only Super Administrators are allowed to log in.'
                    )
                },
                status=status.HTTP_403_FORBIDDEN
            )

        token, _ = Token.objects.get_or_create(
            user=user
        )

        return Response(
            {
                'token': token.key,
                'username': user.username,
                'email': user.email,
                'is_superuser': user.is_superuser,
            },
            status=status.HTTP_200_OK
        )


# =========================================================
# SUPER ADMIN ME
# =========================================================

class SuperAdminMeView(APIView):
    permission_classes = [
        permissions.IsAuthenticated,
        IsSuperUser
    ]

    def get(self, request):
        return Response(
            {
                'username': request.user.username,
                'email': request.user.email,
                'is_superuser': request.user.is_superuser,
            },
            status=status.HTTP_200_OK
        )


# =========================================================
# SUPER ADMIN LOGOUT
# =========================================================

class SuperAdminLogoutView(APIView):
    permission_classes = [
        permissions.IsAuthenticated
    ]

    def post(self, request):
        try:
            request.user.auth_token.delete()
        except Exception:
            pass

        return Response(
            {
                'message': 'Logged out successfully.'
            },
            status=status.HTTP_200_OK
        )


# =========================================================
# DOCUMENT LIST + CREATE
# =========================================================

class DocumentListCreateView(generics.ListCreateAPIView):
    queryset = DocumentRecord.objects.all().order_by('-created_at')
    serializer_class = DocumentRecordSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsSuperUser
    ]


# =========================================================
# DOCUMENT DETAIL
# =========================================================

class DocumentDetailView(generics.RetrieveDestroyAPIView):
    queryset = DocumentRecord.objects.all()
    serializer_class = DocumentRecordSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsSuperUser
    ]


# =========================================================
# OCR + MRZ API
# =========================================================

class OCRView(APIView):
    """
    Upload a document image and run:

        Image
          ↓
        PaddleOCR
          ↓
        Raw OCR text
          ↓
        MRZ detection
          ↓
        MRZ parsing
          ↓
        MRZ check-digit validation
    """

    permission_classes = [
        permissions.IsAuthenticated,
        IsSuperUser
    ]

    parser_classes = [
        MultiPartParser,
        FormParser
    ]

    def post(self, request):

        # -------------------------------------------------
        # Get uploaded document
        # -------------------------------------------------

        uploaded_file = request.FILES.get('document')

        if not uploaded_file:
            return Response(
                {
                    'success': False,
                    'error': (
                        'No document uploaded. '
                        'Use the form-data field "document".'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # -------------------------------------------------
        # Validate file type
        # -------------------------------------------------

        allowed_extensions = [
            '.jpg',
            '.jpeg',
            '.png',
            '.bmp',
            '.webp',
            '.tif',
            '.tiff'
        ]

        extension = os.path.splitext(
            uploaded_file.name
        )[1].lower()

        if extension not in allowed_extensions:
            return Response(
                {
                    'success': False,
                    'error': (
                        'Unsupported image format. '
                        f'Allowed formats: {", ".join(allowed_extensions)}'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # -------------------------------------------------
        # Save file temporarily
        # -------------------------------------------------

        temp_path = None

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=extension
            ) as temp_file:

                for chunk in uploaded_file.chunks():
                    temp_file.write(chunk)

                temp_path = temp_file.name

            # -------------------------------------------------
            # RUN PADDLEOCR
            # -------------------------------------------------

            ocr_result = extract_text(
                temp_path
            )

            ocr_text = ocr_result.get(
                'text',
                []
            )

            ocr_confidence = ocr_result.get(
                'confidence',
                []
            )

            # -------------------------------------------------
            # RUN MRZ PARSER
            # -------------------------------------------------

            mrz_result = parse_mrz_from_ocr(
                ocr_text
            )

            mrz_data = None
            mrz_valid = False

            if mrz_result.get('success'):

                mrz_data = mrz_result.get(
                    'data'
                )

                if mrz_data:

                    mrz_valid = mrz_data.get(
                        'validation',
                        {}
                    ).get(
                        'mrz_valid',
                        False
                    )

            # -------------------------------------------------
            # RETURN RESULT
            # -------------------------------------------------

            return Response(
                {
                    'success': True,

                    'filename': uploaded_file.name,

                    'ocr': {
                        'text': ocr_text,
                        'confidence': ocr_confidence,
                        'text_count': len(ocr_text)
                    },

                    'mrz': {
                        'success': mrz_result.get(
                            'success',
                            False
                        ),
                        'error': mrz_result.get(
                            'error'
                        ),
                        'data': mrz_data,
                        'valid': mrz_valid
                    }
                },
                status=status.HTTP_200_OK
            )

        except Exception as error:

            return Response(
                {
                    'success': False,
                    'error': f'OCR processing failed: {str(error)}'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        finally:

            # -------------------------------------------------
            # Delete temporary file
            # -------------------------------------------------

            if temp_path and os.path.exists(temp_path):

                try:
                    os.remove(temp_path)
                except Exception:
                    pass


# =========================================================
# DOCUMENT PROCESSING
# =========================================================

class ProcessDocumentView(APIView):
    permission_classes = [
        permissions.IsAuthenticated,
        IsSuperUser
    ]

    def post(self, request, pk):

        try:
            document = DocumentRecord.objects.get(
                pk=pk
            )

        except DocumentRecord.DoesNotExist:

            return Response(
                {
                    'error': 'Document not found'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # -------------------------------------------------
        # TEMPORARY MOCK PROCESSING
        # -------------------------------------------------
        # This will later be replaced by:
        #
        # PaddleOCR
        # MRZ parser
        # Document validation
        # Tampering detection
        # Face verification
        # Risk scoring
        # -------------------------------------------------

        document.extracted_text = (
            "Sample Extracted Data: "
            "JOHN DOE, DOB: 01/01/1990, ID: A1234567"
        )

        document.risk_score = 12.5

        document.status = 'VERIFIED'

        document.verification_details = {
            'face_match': True,
            'font_consistency': 'PASS',
            'tampering_detected': False,
            'confidence': 0.96
        }

        document.save()

        serializer = DocumentRecordSerializer(
            document
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )