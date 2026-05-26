from django.db.models import Q
from .models import Message, Conversation


def unread_messages(request):
    """Injecte le nombre de messages non lus dans tous les templates."""
    if not request.user.is_authenticated:
        return {'unread_messages_count': 0}

    count = Message.objects.filter(
        conversation__in=Conversation.objects.filter(
            Q(buyer=request.user) | Q(seller=request.user)
        ),
        is_read=False,
    ).exclude(sender=request.user).count()

    return {'unread_messages_count': count}
