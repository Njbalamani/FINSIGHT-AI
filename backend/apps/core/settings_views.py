from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from apps.core.permissions import role_permission

@api_view(['GET'])
@permission_classes([IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER')])
def system_settings(request):
    return Response({
        'debug': settings.DEBUG,
        'db_engine': settings.DB_ENGINE if hasattr(settings, 'DB_ENGINE') else ('postgres' if 'postgresql' in settings.DATABASES['default']['ENGINE'] else 'sqlite'),
        'allowed_evidence_extensions': settings.FINSIGHT['ALLOWED_EVIDENCE_EXTENSIONS'],
        'evidence_max_bytes': settings.FINSIGHT['EVIDENCE_MAX_BYTES'],
        'synthetic_data_label': settings.FINSIGHT['SYNTHETIC_DATA_LABEL'],
        'cors_allowed_origins': settings.CORS_ALLOWED_ORIGINS,
        'throttle_rates': settings.REST_FRAMEWORK.get('DEFAULT_THROTTLE_RATES', {}),
        'jwt_access_minutes': int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds() // 60),
    })
