from django.contrib import admin
from .models import DocumentRecord

@admin.register(DocumentRecord)
class DocumentRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'document_name', 'document_type', 'risk_score', 'status', 'created_at')
    list_filter = ('document_type', 'status')
    search_fields = ('document_name', 'extracted_text')
