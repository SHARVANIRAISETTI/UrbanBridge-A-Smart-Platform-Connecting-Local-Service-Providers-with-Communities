from django.urls import path
from . import views

app_name = 'communications'

urlpatterns = [
    path('chat/<int:booking_id>/', views.chat_room, name='chat_room'),
    path('chat/<int:booking_id>/send/', views.send_chat_message, name='send_chat_message'),
]