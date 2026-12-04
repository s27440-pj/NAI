"""
Autorzy: Krystyna Czarnecka, Jakub Gronostaj

Program zwracający listę 5 polecanych i 5 odradzanych filmów na podstawie ocen innych użytkowników.
Wyszukuje osoby, ktre oceniły z badaną osobą minimum 5 tych samych filmów (tzw. sąsiedzi).
Sprawdza na ile oceny były podobne (na podstawie metryki Pearsona lub MAE) i:
- jeśli jedna osoba jest jako jedyna bardzo blisko gustu badanej osoby (tj. wyliczona odległość między ocenami jest najmniejsza),
to poleca i odradza filmy tylko od tej osoby.
- jeśli zabraknie filmów do polecenia lub odradzenia - szuka wśród kolejnych sąsiadów.
- jeśli okaże się, że 2 osoby mają zbliżony gust do badanego (różnica w odległościach jest niewielka), to poleca / odradza
po 3 filmy od pierwszej osoby i po 2 od drugiej.
- jeli zabraknie filmów do polecenia od pierwszej osoby - uzupełnia brakujące filmy od drugiej osoby. W dalszej kolejności
uzupełnia od kolejnych sąsiadów.

Aby uruchomić program zmień w kodzie na samym dole wybranego użytkownika i metrykę (lub zostaw domyślne) i uruchom:
python main.py
"""

import json
import numpy as np

def distance(dataset, user1, user2, common_movies, metric_name):
    """
    Oblicza:
    1. odległość Pearsona (1 - r) na podstawie wspólnych ocen filmów dwóch użytkowników.
    Zwraca wartość z przedziału [0, 2], gdzie 0 oznacza idealną zgodność gustów.
    ALBO
    2. średni błąd bezwzględny (MAE) pomiędzy ocenami wspólnych filmów dwóch użytkowników.
    Im mniejsza zwrócona wartość, tym bardziej zbliżone liczbowo oceny wystawiają użytkownicy.
    """

    ratings_user1 = []
    ratings_user2 = []

    for movie in common_movies:
        ratings_user1.append(dataset[user1][movie])
        ratings_user2.append(dataset[user2][movie])

    r1 = np.array(ratings_user1, dtype=float)
    r2 = np.array(ratings_user2, dtype=float)

    if metric_name == 'Pearson':
        # np.correcoef tworzy macierz 2x2 gdzie na głównej przekątnej są jedynki, a pozostałę pola to korelacja użytkowników.
        # i to [0,1] to bierze z wiersza 0 kolumny 1
        return float(1.0 - np.corrcoef(r1, r2)[0, 1])
    else:
        return float(np.mean(np.abs(r1 - r2)))


def get_movies_from_queue(dataset, target_user, queue, mode):
    """
    Pobiera z kolejki sąsiadów maksymalnie 5 unikalnych filmów, których badany użytkownik jeszcze nie widział.
    W zależności od trybu ('recommend' lub 'avoid') filtruje i sortuje filmy o ocenach >= 7 lub <= 5.
    """
    target_seen = dataset[target_user].keys()
    selected_movies = []

    for step in queue:
        neighbor = step[0]
        limit = step[1]

        if len(selected_movies) >= 5:
            break

        candidates = []
        for movie, rating in dataset[neighbor].items():
            if movie in target_seen or movie in selected_movies:
                continue

            if mode == 'recommend' and rating >= 7:
                candidates.append([movie, rating])
            elif mode == 'avoid' and rating <= 5:
                candidates.append([movie, rating])

        # Sortujemy po ocenie (indeks 1 na liście [movie, rating], czyli rating)
        if mode == 'recommend':
            # lambda - jednorazowa, funkcja anonimowa. Tu mówi, że sortujemy po ocenach (indeks 1). x to candidates
            candidates.sort(key=lambda x: x[1], reverse=True)
        else:
            candidates.sort(key=lambda x: x[1], reverse=False)

        # taken - ilość filmów już wziętych do selected z candidates (candidates jest tylko od jednego stepu z kolejki)
        taken = 0
        for item in candidates:
            if len(selected_movies) >= 5:
                break
            if limit is not None and taken >= limit:
                break

            selected_movies.append(item[0])  # Zapisujemy sam tytuł filmu
            taken += 1

    return selected_movies


def recommend_movies(dataset, target_user, metric_name):
    """
    Główna funkcja filtrująca użytkowników (min. 5 wspólnych) oraz wyliczająca wybraną metrykę odległości.
    Zwraca dwie listy: 5 filmów polecanych oraz 5 filmów odradzanych dla wskazanego użytkownika.
    """

    if target_user not in dataset:
        print(f"Użytkownik {target_user} nie istnieje w bazie")
        return [], []

    target_movies = set(dataset[target_user].keys())
    neighbors = []

    for other_user in dataset:
        if other_user == target_user:
            continue

        # intersection znajduje część wspólną filmów
        common_movies = list(target_movies.intersection(dataset[other_user].keys()))
        if len(common_movies) < 5:
            continue

        dist = distance(dataset, target_user, other_user, common_movies, metric_name)
        neighbors.append([other_user, dist])

    if not neighbors:
        print("Analiza niemożliwa - brak sąsiadów z minimum 5 wspólnymi filmami.")
        return [], []

    neighbors.sort(key=lambda x: x[1])

    # próg sprawdzający, czy najbliżsi sąsiedzi mają zbliżony gust
    threshold = 0.15 if metric_name == 'Pearson' else 0.50

    # jeżeli jest 2 sąsiadów o podobnym guście - chcemy wziąć do polecenia 3 filmy od pierwszego i 2 od drugiego.
    # jeśli nie starczy do wypisania 5 filmów - bierzemy od kolejnych, bez limitów
    if len(neighbors) >= 2 and abs(neighbors[1][1] - neighbors[0][1]) <= threshold:
        queue = [
            [neighbors[0][0], 3],
            [neighbors[1][0], 2],
            [neighbors[0][0], None],
            [neighbors[1][0], None]
        ]
        for n in neighbors[2:]:
            queue.append([n[0], None])
    else:
        queue = [[n[0], None] for n in neighbors]

    recommended = get_movies_from_queue(dataset, target_user, queue, 'recommend')
    avoided = get_movies_from_queue(dataset, target_user, queue, 'avoid')

    return recommended, avoided


# Znalezienie polecanych i odradzanych filmów dla wybranego użytkownika
with open('oceny.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# podaj nazwę użytkownika z pliku "oceny.json" dla ktrego chcesz znaleźć filmy
user = "Paweł Czapiewski"
# wpisz "Pearson" albo "MAE"
metric = "MAE"

recommend, avoid = recommend_movies(data, user, metric)

print(f"POLECANE FILMY DLA: {user}")
for movie in recommend:
    print(movie)

print(f"\nODRADZANE FILMY DLA: {user}")
for movie in avoid:
    print(movie)