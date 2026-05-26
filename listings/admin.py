from django.contrib import admin
from .models import Listing, ListingImage


class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'seller', 'category', 'price', 'city', 'is_sold', 'created_at']
    list_filter = ['category', 'is_sold', 'city']
    search_fields = ['title', 'description', 'seller__username']
    inlines = [ListingImageInline]
