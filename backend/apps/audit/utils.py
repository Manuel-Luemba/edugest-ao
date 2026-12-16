from .models import AuditLog

def log_event(request, action, module, description, target_entity='', target_id=''):
    """
    Regista um evento de auditoria no schema do tenant corrente.
    """
    user = getattr(request, 'user', None)
    actor = user if (user and user.is_authenticated) else None
    actor_name = user.full_name if (user and user.is_authenticated) else 'Sistema / Anónimo'
    actor_role = getattr(user, 'get_role_display', lambda: 'Anónimo')() if (user and user.is_authenticated) else 'Sistema'

    # Get Client IP
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')

    user_agent = request.META.get('HTTP_USER_AGENT', '')[:280]

    return AuditLog.objects.create(
        actor=actor,
        actor_name=actor_name,
        actor_role=actor_role,
        action=action,
        module=module,
        description=description,
        target_entity=target_entity,
        target_id=str(target_id),
        ip_address=ip,
        user_agent=user_agent
    )
