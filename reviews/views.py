from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Review
from .forms import ReviewForm
from accounts.models import User
from listings.models import Listing


@login_required
def add_review(request, username):
    reviewed_user = get_object_or_404(User, username=username)

    if reviewed_user == request.user:
        messages.error(request, "Vous ne pouvez pas vous noter vous-même.")
        return redirect('profile', username=username)

    listing_pk = request.GET.get('listing')
    listing = None
    if listing_pk:
        listing = get_object_or_404(Listing, pk=listing_pk)

    existing = Review.objects.filter(
        reviewer=request.user,
        reviewed=reviewed_user,
        listing=listing,
    ).first()
    if existing:
        messages.warning(request, "Vous avez déjà laissé un avis pour cet utilisateur.")
        return redirect('profile', username=username)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.reviewed = reviewed_user
            review.listing = listing
            review.save()
            messages.success(request, 'Votre avis a été publié.')
            return redirect('profile', username=username)
    else:
        form = ReviewForm()

    return render(request, 'reviews/add_review.html', {
        'form': form,
        'reviewed_user': reviewed_user,
        'listing': listing,
    })


@login_required
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk, reviewer=request.user)
    username = review.reviewed.username
    review.delete()
    messages.success(request, 'Avis supprimé.')
    return redirect('profile', username=username)
