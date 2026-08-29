from django.urls import path
from .views import (
    DocumentListCreateView,
    DocumentDetailView,
    ProcessDocumentView,
    SuperAdminLoginView,
    SuperAdminMeView,
    SuperAdminLogoutView,
)

urlpatterns = [
    # Auth endpoints
    path('auth/login/', SuperAdminLoginView.as_view(), name='auth-login'),
    path('auth/me/', SuperAdminMeView.as_view(), name='auth-me'),
    path('auth/logout/', SuperAdminLogoutView.as_view(), name='auth-logout'),

    # Document endpoints
    path('documents/', DocumentListCreateView.as_view(), name='document-list-create'),
    path('documents/<int:pk>/', DocumentDetailView.as_view(), name='document-detail'),
    path('documents/<int:pk>/process/', ProcessDocumentView.as_view(), name='document-process'),
]
