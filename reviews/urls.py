from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('submit/<slug:product_slug>/', views.submit_review, name='submit_review'),
    path('product/<slug:product_slug>/', views.product_reviews, name='product_reviews'),
    path('my-reviews/', views.my_reviews, name='my_reviews'),
    path('delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('api/stats/<slug:product_slug>/', views.review_stats_api, name='review_stats_api'),
] 