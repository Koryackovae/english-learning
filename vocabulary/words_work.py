import csv
import os
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = os.path.join(BASE_DIR, 'data')
WORDS_FILE = os.path.join(DATA_DIR, 'words.csv')

# Убедимся, что папка data существует
os.makedirs(DATA_DIR, exist_ok=True)

# Если файл не существует, создаём с заголовками
if not os.path.exists(WORDS_FILE):
    with open(WORDS_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['word', 'translation', 'definition', 'source'])
        # Добавим несколько примеров
        examples = [
            ('apple', 'яблоко', 'A sweet fruit that grows on trees', 'db'),
            ('car', 'машина', 'A vehicle with four wheels', 'db'),
            ('house', 'дом', 'A building for living', 'db'),
            ('library', 'библиотека', 'A place with many books', 'db'),
            ('journey', 'путешествие', 'A long trip from one place to another', 'db'),
        ]
        for ex in examples:
            writer.writerow(ex)


def get_all_words():
    """Возвращает список всех слов в виде словарей"""
    words = []
    with open(WORDS_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            words.append(row)
    return words


def get_words_for_table():
    """
    Возвращает список для отображения в таблице:
    [['id', 'word', 'translation', 'definition'], ...]
    """
    words = get_all_words()
    table = []
    for idx, w in enumerate(words, start=1):
        table.append([idx, w['word'], w['translation'], w['definition']])
    return table


def write_word(word, translation, definition, source='user'):
    """
    Добавляет новое слово в файл.
    Если слово уже существует, возвращает False.
    """
    # Проверка на пустые поля
    if not word or not translation or not definition:
        return False

    words = get_all_words()
    # Проверка уникальности слова (регистронезависимо)
    existing = any(w['word'].lower() == word.lower() for w in words)
    if existing:
        return False

    # Добавляем новую строку
    with open(WORDS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow([word, translation, definition, source])

    # Пересортировка всего файла по слову (сохраняя заголовок)
    words = get_all_words()
    words.sort(key=lambda x: x['word'].lower())
    with open(WORDS_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['word', 'translation', 'definition', 'source'], delimiter=';')
        writer.writeheader()
        writer.writerows(words)

    return True


def get_words_stats():
    """Возвращает статистику: общее количество, добавленные пользователем, средняя длина определения и т.д."""
    words = get_all_words()
    total = len(words)
    user_added = sum(1 for w in words if w.get('source') == 'user')
    db_added = total - user_added

    # Длина определения в словах (для простоты считаем слова)
    def_len_words = []
    for w in words:
        # Определение может быть на русском или английском, считаем пробелы
        words_count = len(w['definition'].split())
        def_len_words.append(words_count)

    if def_len_words:
        avg_words = sum(def_len_words) / len(def_len_words)
        max_words = max(def_len_words)
        min_words = min(def_len_words)
    else:
        avg_words = max_words = min_words = 0

    return {
        'total': total,
        'db': db_added,
        'user': user_added,
        'avg_definition_length': round(avg_words, 1),
        'max_definition_length': max_words,
        'min_definition_length': min_words,
    }


def get_random_word_with_options():
    """
    Возвращает кортеж (выбранное_слово, список_вариантов_перевода),
    где выбранное_слово — словарь, а варианты — список строк.
    Если слов меньше 4, возвращает (None, None).
    """
    words = get_all_words()
    if len(words) < 4:
        return None, None

    selected = random.choice(words)
    correct_translation = selected['translation']

    # Собираем другие переводы
    other_words = [w for w in words if w['word'] != selected['word']]
    if len(other_words) >= 3:
        other_translations = [w['translation'] for w in random.sample(other_words, 3)]
    else:
        # Если других слов меньше трёх, берём переводы из всех, кроме правильного, с возможными повторами
        other_translations = [w['translation'] for w in words if w['translation'] != correct_translation]
        random.shuffle(other_translations)
        other_translations = other_translations[:3]

    options = other_translations + [correct_translation]
    random.shuffle(options)

    return selected, options