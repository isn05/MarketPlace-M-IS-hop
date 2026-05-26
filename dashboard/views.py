from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.urls import reverse as url_reverse
from functools import wraps


# ── Helper : récupère un objet ou redirige avec message d'erreur ─────────────
def get_or_redirect(model, pk, redirect_url, label="L'élément"):
    try:
        return model.objects.get(pk=pk), None
    except model.DoesNotExist:
        return None, redirect(redirect_url)

from accounts.models import User
from listings.models import Listing
from messaging.models import Conversation, Message
from reviews.models import Review


# ── Décorateur admin ──────────────────────────────────────────────────────────
def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff and not request.user.is_superuser:
            messages.error(request, "⛔ Accès réservé aux administrateurs.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Tableau de bord principal ─────────────────────────────────────────────────
@admin_required
def dashboard(request):
    stats = {
        'total_users':    User.objects.count(),
        'total_sellers':  User.objects.filter(role='seller').count(),
        'total_buyers':   User.objects.filter(role='buyer').count(),
        'total_listings': Listing.objects.count(),
        'active_listings':Listing.objects.filter(is_sold=False).count(),
        'sold_listings':  Listing.objects.filter(is_sold=True).count(),
        'total_messages': Message.objects.count(),
        'total_reviews':  Review.objects.count(),
        'new_users_today': User.objects.filter(
            date_joined__date=__import__('datetime').date.today()
        ).count(),
    }
    recent_listings = Listing.objects.select_related('seller').order_by('-created_at')[:8]
    recent_users    = User.objects.order_by('-date_joined')[:8]
    return render(request, 'dashboard/dashboard.html', {
        'stats': stats,
        'recent_listings': recent_listings,
        'recent_users':    recent_users,
    })


# ── Gestion des utilisateurs ──────────────────────────────────────────────────
@admin_required
def users_list(request):
    q    = request.GET.get('q', '')
    role = request.GET.get('role', '')
    users = User.objects.annotate(
        listings_count=Count('listing', distinct=True),
        reviews_count =Count('reviews_received', distinct=True),
    ).order_by('-date_joined')
    if q:
        users = users.filter(
            Q(username__icontains=q) | Q(email__icontains=q) |
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    if role:
        users = users.filter(role=role)
    return render(request, 'dashboard/users.html', {'users': users, 'q': q, 'role': role})


@admin_required
def user_toggle_active(request, pk):
    user, err = get_or_redirect(User, pk, 'dashboard_users')
    if err:
        messages.error(request, "Utilisateur introuvable.")
        return err
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas vous désactiver vous-même.")
        return redirect('dashboard_users')
    user.is_active = not user.is_active
    user.save()
    messages.success(request, f"Utilisateur {user.username} {'activé' if user.is_active else 'désactivé'}.")
    return redirect('dashboard_users')


@admin_required
def user_toggle_staff(request, pk):
    user, err = get_or_redirect(User, pk, 'dashboard_users')
    if err:
        messages.error(request, "Utilisateur introuvable.")
        return err
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas modifier votre propre statut admin.")
        return redirect('dashboard_users')
    user.is_staff = not user.is_staff
    user.save()
    messages.success(request, f"Utilisateur {user.username} {'promu admin' if user.is_staff else 'retiré admin'}.")
    return redirect('dashboard_users')


@admin_required
def user_delete(request, pk):
    user, err = get_or_redirect(User, pk, 'dashboard_users')
    if err:
        messages.error(request, "Utilisateur introuvable.")
        return err
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas vous supprimer vous-même.")
        return redirect('dashboard_users')
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"Utilisateur {username} supprimé.")
        return redirect('dashboard_users')
    return render(request, 'dashboard/confirm_delete.html', {
        'object': user, 'type': 'utilisateur', 'back': 'dashboard_users'
    })


# ── Gestion des annonces ──────────────────────────────────────────────────────
@admin_required
def listings_list(request):
    q        = request.GET.get('q', '')
    category = request.GET.get('category', '')
    status   = request.GET.get('status', '')
    listings = Listing.objects.select_related('seller').prefetch_related('images').order_by('-created_at')
    if q:
        listings = listings.filter(Q(title__icontains=q) | Q(seller__username__icontains=q))
    if category:
        listings = listings.filter(category=category)
    if status == 'active':
        listings = listings.filter(is_sold=False)
    elif status == 'sold':
        listings = listings.filter(is_sold=True)
    from listings.models import CATEGORIES
    return render(request, 'dashboard/listings.html', {
        'listings': listings, 'q': q,
        'category': category, 'status': status,
        'categories': CATEGORIES,
    })


@admin_required
def listing_toggle_sold(request, pk):
    listing, err = get_or_redirect(Listing, pk, 'dashboard_listings')
    if err:
        messages.error(request, "Annonce introuvable.")
        return err
    listing.is_sold = not listing.is_sold
    listing.save()
    messages.success(request, f'Annonce "{listing.title}" {"vendue" if listing.is_sold else "remise en vente"}.')
    return redirect('dashboard_listings')


@admin_required
def listing_delete(request, pk):
    listing, err = get_or_redirect(Listing, pk, 'dashboard_listings')
    if err:
        messages.error(request, "Annonce introuvable ou déjà supprimée.")
        return err
    if request.method == 'POST':
        title = listing.title
        listing.delete()
        messages.success(request, f'Annonce "{title}" supprimée.')
        return redirect('dashboard_listings')
    return render(request, 'dashboard/confirm_delete.html', {
        'object': listing, 'type': 'annonce', 'back': 'dashboard_listings'
    })


@admin_required
def listing_delete_image(request, pk):
    """Supprime une image individuelle d'une annonce (admin uniquement)."""
    from listings.models import ListingImage
    img, err = get_or_redirect(ListingImage, pk, 'dashboard_listings')
    if err:
        messages.error(request, "Image introuvable.")
        return err
    listing_pk = img.listing.pk
    if request.method == 'POST':
        img.image.delete(save=False)
        img.delete()
        messages.success(request, 'Image supprimée.')
    edit_url = url_reverse('edit_listing', args=[listing_pk])
    dash_url = url_reverse('dashboard_listings')
    return redirect(f"{edit_url}?next={dash_url}")


# ── Gestion des avis ──────────────────────────────────────────────────────────
@admin_required
def reviews_list(request):
    reviews = Review.objects.select_related('reviewer', 'reviewed', 'listing').order_by('-created_at')
    return render(request, 'dashboard/reviews.html', {'reviews': reviews})


@admin_required
def review_delete(request, pk):
    review, err = get_or_redirect(Review, pk, 'dashboard_reviews')
    if err:
        messages.error(request, "Avis introuvable.")
        return err
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Avis supprimé.')
        return redirect('dashboard_reviews')
    return render(request, 'dashboard/confirm_delete.html', {
        'object': review, 'type': 'avis', 'back': 'dashboard_reviews'
    })
