from django.shortcuts import render

def index(request):
    return render(request, 'index.html')

def words_list(request):
    return render(request, 'words_list.html')

def add_word(request):
    return render(request, 'add_word.html')

def quiz(request):
    return render(request, 'quiz.html')

def stats(request):
    return render(request, 'stats.html')