from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('words-list', views.words_list, name='words_list'),
    path('add-word', views.add_word, name='add_word'),
    path('send-word', views.send_word, name='send_word'),
    path('stats', views.stats, name='stats'),
    path('quiz', views.quiz, name='quiz'),
    path('edit/<str:word>', views.edit_word, name='edit_word'),
]