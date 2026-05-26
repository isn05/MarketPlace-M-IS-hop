from django.urls import path
from . import views

urlpatterns = [
    path('', views.listings_list, name='listings_list'),
    path('<int:pk>/', views.listing_detail, name='listing_detail'),
    path('new/', views.create_listing, name='create_listing'),
    path('<int:pk>/edit/', views.edit_listing, name='edit_listing'),
    path('<int:pk>/delete/', views.delete_listing, name='delete_listing'),
    path('<int:pk>/sold/', views.mark_sold, name='mark_sold'),
    path('category/<str:category>/', views.category_listings, name='category_listings'),
    path('mes-annonces/', views.my_listings, name='my_listings'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),
    path('<int:pk>/toggle-sold/', views.toggle_sold, name='toggle_sold'),
]
