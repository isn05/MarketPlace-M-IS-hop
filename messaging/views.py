from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.db.models import Q, Count
from .models import Conversation, Message
from listings.models import Listing


@login_required
def inbox(request):
    """
    Inbox groupée par interlocuteur.
    Si une même personne a plusieurs conversations (annonces différentes),
    elles sont fusionnées en une seule ligne affichant le dernier message.
    """
    conversations = Conversation.objects.filter(
        Q(buyer=request.user) | Q(seller=request.user)
    ).select_related('listing', 'buyer', 'seller').prefetch_related('messages').order_by('-updated_at')

    # Grouper par interlocuteur (clé = pk de l'autre utilisateur)
    grouped = {}
    for conv in conversations:
        other = conv.seller if request.user == conv.buyer else conv.buyer
        unread = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        last   = conv.messages.order_by('-created_at').first()

        if other.pk not in grouped:
            grouped[other.pk] = {
                'other':         other,
                'convs':         [conv],        # toutes les conversations avec cette personne
                'latest_conv':   conv,          # conversation la plus récente
                'last':          last,
                'unread':        unread,
                'listing_count': 1,
            }
        else:
            entry = grouped[other.pk]
            entry['convs'].append(conv)
            entry['unread'] += unread
            entry['listing_count'] += 1
            # Garder le message/conversation le plus récent
            if last and (entry['last'] is None or last.created_at > entry['last'].created_at):
                entry['last']        = last
                entry['latest_conv'] = conv

    # Trier par date du dernier message (le plus récent en premier)
    conv_data = sorted(
        grouped.values(),
        key=lambda x: x['last'].created_at if x['last'] else x['latest_conv'].updated_at,
        reverse=True
    )

    return render(request, 'messaging/inbox.html', {'conv_data': conv_data})


@login_required
def start_conversation(request, listing_pk):
    listing = get_object_or_404(Listing, pk=listing_pk)

    if listing.seller == request.user:
        django_messages.error(request, "Vous ne pouvez pas contacter votre propre annonce.")
        return redirect('listing_detail', pk=listing_pk)
    if listing.is_sold:
        django_messages.error(request, "Cette annonce est déjà vendue.")
        return redirect('listing_detail', pk=listing_pk)

    conversation, created = Conversation.objects.get_or_create(
        listing=listing,
        buyer=request.user,
        defaults={'seller': listing.seller}
    )

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(conversation=conversation, sender=request.user, content=content)
            return redirect('conversation_detail', pk=conversation.pk)

    return render(request, 'messaging/start.html', {
        'listing': listing, 'conversation': conversation, 'created': created,
    })


@login_required
def conversation_detail(request, pk):
    conversation = get_object_or_404(
        Conversation.objects.filter(Q(buyer=request.user) | Q(seller=request.user)),
        pk=pk,
    )
    # Marquer tous les messages reçus comme lus
    conversation.messages.exclude(sender=request.user).update(is_read=True)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(conversation=conversation, sender=request.user, content=content)
        return redirect('conversation_detail', pk=pk)

    msgs  = conversation.messages.select_related('sender').all()
    other = conversation.seller if request.user == conversation.buyer else conversation.buyer
    return render(request, 'messaging/conversation.html', {
        'conversation': conversation,
        'messages':     msgs,
        'other':        other,
    })
