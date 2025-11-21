from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chatbot_view, name='chatbot'),
    path('send-message/', views.send_message, name='send_message'),
    path('history/', views.chat_history, name='chat_history'),
    path('session/<str:session_id>/', views.chat_detail, name='chat_detail'),
] 