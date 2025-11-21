from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('confirmation/<str:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('tracking/', views.order_tracking, name='order_tracking'),
    path('api/track-order/', views.track_order_api, name='track_order_api'),
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/order/<str:order_id>/', views.user_order_detail, name='user_order_detail'),
] 