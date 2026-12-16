from rest_framework import serializers
from .models import Client, Domain

class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domain
        fields = ['id', 'domain', 'is_primary']

class ClientSerializer(serializers.ModelSerializer):
    domains = DomainSerializer(many=True, read_only=True)
    domain_name = serializers.CharField(write_only=True, required=False, help_text="Ex: escola1.localhost")

    class Meta:
        model = Client
        fields = [
            'id', 'name', 'schema_name', 'slug', 'email', 'phone',
            'address', 'academic_system', 'currency', 'logo_url',
            'is_active', 'plan', 'enabled_modules', 'created_on', 'domains', 'domain_name'
        ]

    def create(self, validated_data):
        domain_name = validated_data.pop('domain_name', None)
        # Generate schema_name from slug if not provided
        slug = validated_data.get('slug', '').strip().lower().replace('-', '_')
        if not validated_data.get('schema_name'):
            validated_data['schema_name'] = slug

        client = Client.objects.create(**validated_data)

        if not domain_name:
            domain_name = f"{client.slug}.localhost"

        Domain.objects.create(
            domain=domain_name,
            tenant=client,
            is_primary=True
        )
        return client
