from django.db import models
from django.conf import settings
from listings.models import Listing


class Review(models.Model):
    RATING_CHOICES = [(i, '★' * i) for i in range(1, 6)]

    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='reviews_given', on_delete=models.CASCADE)
    reviewed = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='reviews_received', on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviews')
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name='Note')
    comment = models.TextField(verbose_name='Commentaire')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['reviewer', 'reviewed', 'listing']
        ordering = ['-created_at']
        verbose_name = 'Avis'
        verbose_name_plural = 'Avis'

    def __str__(self):
        return f'{self.reviewer} → {self.reviewed} ({self.rating}★)'

    def stars_filled(self):
        return range(self.rating)

    def stars_empty(self):
        return range(5 - self.rating)
