from django.db import models
from django.conf import settings
from django.db.models import Avg

CATEGORIES = [
    ('electronique', 'Électronique'),
    ('vetements', 'Vêtements'),
    ('meubles', 'Meubles'),
    ('vehicules', 'Véhicules'),
    ('livres', 'Livres'),
    ('sport', 'Sports & Loisirs'),
    ('maison', 'Maison & Jardin'),
    ('informatique', 'Informatique'),
    ('autre', 'Autre'),
]


class Listing(models.Model):
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Vendeur')
    title = models.CharField(max_length=200, verbose_name='Titre')
    description = models.TextField(verbose_name='Description')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Prix (DH)')
    category = models.CharField(max_length=50, choices=CATEGORIES, verbose_name='Catégorie')
    city = models.CharField(max_length=100, verbose_name='Ville')
    is_sold = models.BooleanField(default=False, verbose_name='Vendu')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Créé le')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Modifié le')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Annonce'
        verbose_name_plural = 'Annonces'

    def __str__(self):
        return self.title

    def get_main_image(self):
        img = self.images.first()
        return img.image.url if img else None

    def get_category_display_name(self):
        return dict(CATEGORIES).get(self.category, self.category)


class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='listings/')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'Image de {self.listing.title}'


class Comment(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    listing    = models.ForeignKey(Listing, related_name='comments', on_delete=models.CASCADE)
    author     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='listing_comments')
    content    = models.TextField(verbose_name='Commentaire')
    rating     = models.PositiveSmallIntegerField(
                    choices=RATING_CHOICES, default=5,
                    verbose_name='Note')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Commentaire'
        verbose_name_plural = 'Commentaires'

    def __str__(self):
        return f'{self.author.username} ({self.rating}★) → {self.listing.title}'


# ── Helpers rattachés au modèle Listing ──────────────────────────────────────
def _listing_avg_rating(self):
    result = self.comments.aggregate(avg=Avg('rating'))['avg']
    return round(result, 1) if result else None

def _listing_total_comments(self):
    return self.comments.count()

Listing.avg_rating     = property(_listing_avg_rating)
Listing.total_comments = property(_listing_total_comments)
