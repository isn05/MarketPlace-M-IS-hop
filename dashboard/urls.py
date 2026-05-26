from django.urls import path
from . import views

urlpatterns = [
    path('',                            views.dashboard,           name='dashboard'),
    # Utilisateurs
    path('users/',                      views.users_list,          name='dashboard_users'),
    path('users/<int:pk>/toggle/',      views.user_toggle_active,  name='user_toggle_active'),
    path('users/<int:pk>/staff/',       views.user_toggle_staff,   name='user_toggle_staff'),
    path('users/<int:pk>/delete/',      views.user_delete,         name='user_delete'),
    # Annonces
    path('listings/',                          views.listings_list,          name='dashboard_listings'),
    path('listings/<int:pk>/sold/',            views.listing_toggle_sold,    name='listing_toggle_sold'),
    path('listings/<int:pk>/delete/',          views.listing_delete,         name='dash_listing_delete'),
    path('listings/image/<int:pk>/delete/',    views.listing_delete_image,   name='dash_image_delete'),
    # Avis
    path('reviews/',                    views.reviews_list,        name='dashboard_reviews'),
    path('reviews/<int:pk>/delete/',    views.review_delete,       name='dash_review_delete'),
]
