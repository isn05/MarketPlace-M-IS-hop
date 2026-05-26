from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from functools import wraps
from .models import Listing, ListingImage, Comment, CATEGORIES
from .forms import ListingForm, SearchForm, CommentForm


# ── Décorateur : vendeurs uniquement ──────────────────────────────────────────
def seller_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_seller():
            messages.error(request,
                "⛔ Seuls les vendeurs peuvent publier des annonces. "
                "Vous êtes inscrit en tant qu'acheteur.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Accueil (Hero + aperçu) ───────────────────────────────────────────────────
def home(request):
    recent   = Listing.objects.filter(is_sold=False).select_related('seller').prefetch_related('images')[:8]
    total    = Listing.objects.filter(is_sold=False).count()
    return render(request, 'listings/home.html', {
        'listings':   recent,
        'categories': CATEGORIES,
        'total_count': total,
    })


# ── Page Annonces (recherche + toutes les annonces) ───────────────────────────
def listings_list(request):
    listings = Listing.objects.filter(is_sold=False).select_related('seller').prefetch_related('images')
    form = SearchForm(request.GET or None)

    if form.is_valid():
        q         = form.cleaned_data.get('q')
        category  = form.cleaned_data.get('category')
        city      = form.cleaned_data.get('city')
        price_min = form.cleaned_data.get('price_min')
        price_max = form.cleaned_data.get('price_max')

        if q:
            listings = listings.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if category:
            listings = listings.filter(category=category)
        if city:
            listings = listings.filter(city__icontains=city)
        if price_min is not None:
            listings = listings.filter(price__gte=price_min)
        if price_max is not None:
            listings = listings.filter(price__lte=price_max)

    return render(request, 'listings/listings.html', {
        'listings':    listings,
        'form':        form,
        'categories':  CATEGORIES,
        'total_count': listings.count(),
        'has_filter':  bool(request.GET),
    })


# ── Détail ────────────────────────────────────────────────────────────────────
def listing_detail(request, pk):
    listing  = get_object_or_404(Listing, pk=pk)
    related  = Listing.objects.filter(
        category=listing.category, is_sold=False
    ).exclude(pk=pk).select_related('seller')[:4]

    comments = listing.comments.select_related('author').all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Vous devez être connecté pour laisser un commentaire.')
            return redirect('login')
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.listing = listing
            c.author  = request.user
            c.save()
            messages.success(request, '✅ Commentaire publié !')
            return redirect('listing_detail', pk=listing.pk)
    else:
        comment_form = CommentForm()

    return render(request, 'listings/detail.html', {
        'listing':      listing,
        'related':      related,
        'comments':     comments,
        'comment_form': comment_form,
    })


# ── Supprimer un commentaire ──────────────────────────────────────────────────
@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    listing_pk = comment.listing.pk
    # Seul l'auteur ou un admin peut supprimer
    if request.user == comment.author or request.user.is_staff:
        comment.delete()
        messages.success(request, '🗑️ Commentaire supprimé.')
    else:
        messages.error(request, '⛔ Action non autorisée.')
    return redirect('listing_detail', pk=listing_pk)


# ── Créer ─────────────────────────────────────────────────────────────────────
@seller_required
def create_listing(request):
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.save()
            images = form.cleaned_data.get('images') or []
            for i, img in enumerate(images):
                ListingImage.objects.create(listing=listing, image=img, order=i)
            messages.success(request, '✅ Annonce publiée avec succès !')
            return redirect('listing_detail', pk=listing.pk)
        else:
            messages.error(request, '❌ Veuillez corriger les erreurs ci-dessous.')
    else:
        form = ListingForm()
    return render(request, 'listings/form.html', {'form': form, 'action': 'Publier'})


# ── Modifier ──────────────────────────────────────────────────────────────────
@login_required
def edit_listing(request, pk):
    # L'admin (is_staff/is_superuser) peut modifier toutes les annonces
    if request.user.is_staff or request.user.is_superuser:
        listing = get_object_or_404(Listing, pk=pk)
    else:
        listing = get_object_or_404(Listing, pk=pk, seller=request.user)

    # Retour vers le dashboard si l'admin vient de là
    back_url = request.GET.get('next') or request.POST.get('next', '')

    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            new_images = form.cleaned_data.get('images') or []
            for i, img in enumerate(new_images):
                ListingImage.objects.create(listing=listing, image=img,
                                            order=listing.images.count() + i)
            messages.success(request, '✅ Annonce mise à jour.')
            if back_url:
                return redirect(back_url)
            return redirect('listing_detail', pk=listing.pk)
        else:
            messages.error(request, '❌ Veuillez corriger les erreurs.')
    else:
        form = ListingForm(instance=listing)

    return render(request, 'listings/form.html', {
        'form': form, 'listing': listing, 'action': 'Modifier',
        'back_url': back_url,
        'is_admin_edit': request.user.is_staff or request.user.is_superuser,
    })


# ── Supprimer ─────────────────────────────────────────────────────────────────
@login_required
def delete_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    if request.method == 'POST':
        listing.delete()
        messages.success(request, '🗑️ Annonce supprimée.')
        return redirect('home')
    return render(request, 'listings/confirm_delete.html', {'listing': listing})


# ── Marquer vendu ─────────────────────────────────────────────────────────────
@login_required
def mark_sold(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    listing.is_sold = True
    listing.save()
    messages.success(request, f'🎉 "{listing.title}" marquée comme vendue !')
    return redirect('listing_detail', pk=listing.pk)


# ── Basculer vendu ↔ actif ────────────────────────────────────────────────────
@login_required
def toggle_sold(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    if request.method == 'POST':
        listing.is_sold = not listing.is_sold
        listing.save()
        if listing.is_sold:
            messages.success(request, f'✅ "{listing.title}" marquée comme vendue.')
        else:
            messages.success(request, f'🔄 "{listing.title}" remise en vente !')
    return redirect('my_listings')


# ── Par catégorie ─────────────────────────────────────────────────────────────
def category_listings(request, category):
    listings = Listing.objects.filter(category=category, is_sold=False).select_related('seller')
    return render(request, 'listings/category.html', {
        'listings':      listings,
        'category_name': dict(CATEGORIES).get(category, category),
        'category':      category,
    })


# ── Mes annonces ──────────────────────────────────────────────────────────────
@login_required
def my_listings(request):
    listings = Listing.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'listings/my_listings.html', {'listings': listings})
