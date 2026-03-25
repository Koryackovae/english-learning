from django.shortcuts import render
from . import words_work

def index(request):
    return render(request, 'index.html')

def words_list(request):
    words = words_work.get_words_for_table()
    return render(request, 'words_list.html', context={"words": words})

def add_word(request):
    return render(request, 'add_word.html')

def send_word(request):
    if request.method == "POST":
        new_word = request.POST.get("new_word", "").strip()
        translation = request.POST.get("translation", "").strip()
        definition = request.POST.get("definition", "").strip()
        context = {}
        if not new_word:
            context["success"] = False
            context["comment"] = "Слово не может быть пустым"
        elif not translation:
            context["success"] = False
            context["comment"] = "Перевод не может быть пустым"
        elif not definition:
            context["success"] = False
            context["comment"] = "Определение не может быть пустым"
        else:
            success = words_work.write_word(new_word, translation, definition)
            if success:
                context["success"] = True
                context["comment"] = "Слово успешно добавлено"
            else:
                context["success"] = False
                context["comment"] = "Слово с таким названием уже существует"
        return render(request, 'word_request.html', context)
    else:
        return add_word(request)

def stats(request):
    stats_data = words_work.get_words_stats()
    return render(request, 'stats.html', stats_data)

def quiz(request):
    if request.method == 'POST':
        selected_translation = request.POST.get('translation')
        correct_word = request.POST.get('correct_word')
        correct_translation = request.POST.get('correct_translation')
        is_correct = (selected_translation == correct_translation)

        score = request.session.get('quiz_score', 0)
        if is_correct:
            score += 1
        request.session['quiz_score'] = score
        request.session['total_questions'] = request.session.get('total_questions', 0) + 1

        word, options = words_work.get_random_word_with_options()
        if word is None:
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

def edit_word(request, word):
    word_data = words_work.get_word_by_word(word)
    if not word_data:
        return render(request, '404.html', status=404)

    if request.method == 'POST':
        new_word = request.POST.get('new_word', '').strip()
        translation = request.POST.get('translation', '').strip()
        definition = request.POST.get('definition', '').strip()
        context = {
            'word': word_data,
            'errors': []
        }
        if not new_word:
            context['errors'].append('Слово не может быть пустым')
        if not translation:
            context['errors'].append('Перевод не может быть пустым')
        if not definition:
            context['errors'].append('Определение не может быть пустым')
        if not context['errors']:
            success = words_work.update_word(word, new_word, translation, definition, source='user')
            if success:
                context['success'] = True
                context['comment'] = 'Слово успешно обновлено'
                word_data = words_work.get_word_by_word(new_word)
                context['word'] = word_data
            else:
                context['errors'].append('Слово с таким названием уже существует')
        return render(request, 'edit_word.html', context)
    else:
        context = {
            'word': word_data,
            'errors': []
        }
        return render(request, 'edit_word.html', context)