from django.urls import path

from .views import (
    DocumentListCreateView,
    DocumentDetailView,
    ProcessDocumentView,
    SuperAdminLoginView,
    SuperAdminMeView,
    SuperAdminLogoutView,
    OCRView,
)


urlpatterns = [

    # =====================================================
    # AUTH ENDPOINTS
    # =====================================================

    path(
        'auth/login/',
        SuperAdminLoginView.as_view(),
        name='auth-login'
    ),

    path(
        'auth/me/',
        SuperAdminMeView.as_view(),
        name='auth-me'
    ),

    path(
        'auth/logout/',
        SuperAdminLogoutView.as_view(),
        name='auth-logout'
    ),


    # =====================================================
    # DOCUMENT ENDPOINTS
    # =====================================================

    path(
        'documents/',
        DocumentListCreateView.as_view(),
        name='document-list-create'
    ),

    path(
        'documents/<int:pk>/',
        DocumentDetailView.as_view(),
        name='document-detail'
    ),

    path(
        'documents/<int:pk>/process/',
        ProcessDocumentView.as_view(),
        name='document-process'
    ),


    # =====================================================
    # OCR + MRZ ENDPOINT
    # =====================================================

    path(
        'ocr/',
        OCRView.as_view(),
        name='ocr'
    ),
]