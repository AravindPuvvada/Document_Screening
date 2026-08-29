from rest_framework import serializers
from .models import DocumentRecord


class DocumentRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentRecord
        fields = '__all__'
