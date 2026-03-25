from django.shortcuts import render, redirect
from django.core.cache import cache
from . import words_work

def index(request):
    return render(request, 'index.html')

def words_list(request):
    words = words_work.get_all_words()
    return render(request, 'words_list.html', {'words': words})

def add_word(request):
    return render(request, 'add_word.html')

def send_word(request):
    if request.method == 'POST':
        cache.clear()
        new_word = request.POST.get('new_word', '').strip()
        translation = request.POST.get('translation', '').strip()
        definition = request.POST.get('definition', '').strip()
        
        context = {}
        # Валидация
        if not new_word:
            context['success'] = False
            context['comment'] = 'Слово не может быть пустым'
        elif not translation:
            context['success'] = False
            context['comment'] = 'Перевод не может быть пустым'
        elif not definition:
            context['success'] = False
            context['comment'] = 'Описание не может быть пустым'
        else:
            # Проверка на уникальность (опционально)
            existing = words_work.get_all_words()
            if any(w['word'].lower() == new_word.lower() for w in existing):
                context['success'] = False
                context['comment'] = 'Такое слово уже существует'
            else:
                words_work.add_word(new_word, translation, definition)
                context['success'] = True
                context['comment'] = 'Слово успешно добавлено'
        
        return render(request, 'word_request.html', context)
    else:
        return redirect('add_word')

def quiz(request):
    if request.method == 'POST':
        # Обработка ответа
        selected_translation = request.POST.get('translation')
        correct_word = request.POST.get('correct_word')
        correct_translation = request.POST.get('correct_translation')
        is_correct = (selected_translation == correct_translation)
        # Сохраняем счёт в сессии
        score = request.session.get('quiz_score', 0)
        if is_correct:
            score += 1
        request.session['quiz_score'] = score
        request.session['total_questions'] = request.session.get('total_questions', 0) + 1
        # Получаем следующий вопрос
        word, options = words_work.get_random_word_with_options()
        if word is None:
            # Недостаточно слов для теста
            return render(request, 'quiz.html', {'error': 'Добавьте больше слов для теста (минимум 4)'})
        context = {
            'word': word,
            'options': options,
            'result': {
                'is_correct': is_correct,
                'correct_translation': correct_translation,
                'score': score,
                'total': request.session['total_questions']
            }
        }
        return render(request, 'quiz.html', context)
    else:
        # GET: начать новый тест
        request.session['quiz_score'] = 0
        request.session['total_questions'] = 0
        word, options = words_work.get_random_word_with_options()
        if word is None:
            return render(request, 'quiz.html', {'error': 'Добавьте больше слов для теста (минимум 4)'})
        context = {
            'word': word,
            'options': options,
            'result': None
        }
        return render(request, 'quiz.html', context)

def stats(request):
    stats_data = words_work.get_words_stats()
    return render(request, 'stats.html', stats_data)