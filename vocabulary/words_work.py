import os
from django.conf import settings

CSV_PATH = os.path.join(settings.BASE_DIR, 'data', 'words.csv')

def get_all_words():
    """Возвращает список всех слов из CSV в виде списка словарей"""
    words = []
    if not os.path.exists(CSV_PATH):
        return words
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        if not lines:
            return words
        headers = lines[0].strip().split(';')
        for line in lines[1:]:
            if line.strip():
                values = line.strip().split(';')
                if len(values) == len(headers):
                    word_dict = dict(zip(headers, values))
                    words.append(word_dict)
    return words

def add_word(word, translation, definition, added_by='user'):
    """Добавляет новое слово в CSV, сортирует по слову"""
    # Читаем существующие данные
    existing_words = get_all_words()
    # Формируем новую запись
    new_record = {
        'word': word,
        'translation': translation,
        'definition': definition,
        'added_by': added_by
    }
    existing_words.append(new_record)
    # Сортируем по полю 'word'
    existing_words.sort(key=lambda x: x['word'])
    
    # Записываем обратно в CSV
    with open(CSV_PATH, 'w', encoding='utf-8', newline='') as f:
        # Заголовок
        f.write('word;translation;definition;added_by\n')
        for w in existing_words:
            f.write(f"{w['word']};{w['translation']};{w['definition']};{w['added_by']}\n")

def get_stats():
    """Возвращает статистику по словам"""
    words = get_all_words()
    total = len(words)
    db_words = sum(1 for w in words if w['added_by'] == 'db')
    user_words = total - db_words
    # Средняя длина определения (в словах)
    defin_lengths = [len(w['definition'].split()) for w in words] if words else [0]
    avg_len = sum(defin_lengths) / len(defin_lengths) if defin_lengths else 0
    max_len = max(defin_lengths) if defin_lengths else 0
    min_len = min(defin_lengths) if defin_lengths else 0
    
    return {
        'terms_all': total,
        'terms_own': db_words,
        'terms_added': user_words,
        'words_avg': round(avg_len, 1),
        'words_max': max_len,
        'words_min': min_len,
    }