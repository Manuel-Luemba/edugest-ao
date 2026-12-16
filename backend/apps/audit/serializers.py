from rest_framework import serializers
from .models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    module_display = serializers.CharField(source='get_module_display', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id', 'actor', 'actor_name', 'actor_role', 'action', 'action_display',
            'module', 'module_display', 'description', 'target_entity', 'target_id',
            'ip_address', 'user_agent', 'timestamp'
        ]
        read_only_fields = ['timestamp']
