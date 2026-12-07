from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from .models import AuditLog

class AuditLogMiddleware(MiddlewareMixin):
    MUTATING = {'POST','PUT','PATCH','DELETE'}
    def process_response(self, request, response):
        try:
            if request.method in self.MUTATING and request.path.startswith('/api/'):
                user = getattr(request, 'user', None)
                if user is not None and not user.is_authenticated:
                    user = None
                # Avoid logging auth token refresh bodies; keep metadata only
                action = f"HTTP_{request.method}"
                entity = request.path.strip('/').replace('api/','',1)[:100]
                AuditLog.objects.create(
                    actor=user,
                    action=action,
                    entity_type=entity or 'api',
                    entity_id='',
                    description=f"{request.method} {request.path} -> {response.status_code}",
                    before={},
                    after={'status_code': response.status_code},
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT','')[:1000],
                )
        except Exception:
            # never break request flow due to audit logging
            pass
        return response
