import re
from collections import defaultdict

# Данные
db = {
    101: "Молоко Домик в деревне 3,2% 1 л",
    102: "Хлеб Бородинский нарезной 400 г",
    103: "Масло сливочное Крестьянское 82,5% 200 г",
    104: "Сахар-песок 1 кг",
    105: "Яйца куриные С0 10 шт",
}

order = [
    "Молоко Домик в деревне 3.2%",
    "Хлеб Бородинский нарезной 400г",
    "Масло сливочное Крестьнское 82%",
]

# Функции 

def normalize(text):
    text = text.lower()
    text = re.sub(r'[^a-zа-я0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def trigrams(text):
    text = '##' + text.replace(' ', '#') + '##'
    return [text[i:i+3] for i in range(len(text) - 2)]

def levenshtein(a, b):
    m, n = len(a), len(b)
    d = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): d[i][0] = i
    for j in range(n+1): d[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            cost = 0 if a[i-1] == b[j-1] else 1
            d[i][j] = min(d[i-1][j]+1, d[i][j-1]+1, d[i-1][j-1]+cost)
    return d[m][n]

# Индекс 

index = defaultdict(list)
names = {}

for id, name in db.items():
    norm = normalize(name)
    names[id] = norm
    for tri in set(trigrams(norm)):
        index[tri].append(id)

# Поиск 

def search(query):
    norm = normalize(query)
    query_trigrams = set(trigrams(norm))
    
    scores = defaultdict(int)
    for tri in query_trigrams:
        for id in index.get(tri, []):
            scores[id] += 1
    
    candidates = sorted(scores.items(), key=lambda x: -x[1])[:20]
    if not candidates:
        return None
    
    best_id = None
    best_score = float('inf')
    for id, _ in candidates:
        dist = levenshtein(norm, names[id])
        max_len = max(len(norm), len(names[id]))
        rel = dist / max_len if max_len > 0 else 0
        if rel < best_score:
            best_score = rel
            best_id = id
    
    return (best_id, db[best_id], best_score)

# --- Запуск ---

for item in order:
    r = search(item)
    if r:
        print(f"'{item}' → [{r[0]}] {r[1]} (отн.расстояние: {r[2]:.3f})")
    else:
        print(f"'{item}' → НЕ НАЙДЕНО")