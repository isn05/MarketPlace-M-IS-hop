from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('buyer',  'Acheteur'),
        ('seller', 'Vendeur'),
    ]

    role           = models.CharField(max_length=10, choices=ROLE_CHOICES, default='buyer', verbose_name='Rôle')
    photo          = models.ImageField(upload_to='profiles/', blank=True, null=True, verbose_name='Photo de profil')
    bio            = models.TextField(blank=True, verbose_name='Biographie')
    city           = models.CharField(max_length=100, blank=True, verbose_name='Ville')
    phone          = models.CharField(max_length=20,  blank=True, verbose_name='Téléphone')
    plain_password = models.CharField(max_length=128, blank=True, verbose_name='Mot de passe (visible)')

    def is_seller(self):
        return self.role == 'seller' or self.is_staff or self.is_superuser

    def is_buyer(self):
        return self.role == 'buyer'

    def average_rating(self):
        reviews = self.reviews_received.all()
        if reviews.exists():
            from django.db.models import Avg
            return round(reviews.aggregate(avg=Avg('rating'))['avg'], 1)
        return None

    def total_reviews(self):
        return self.reviews_received.count()

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
