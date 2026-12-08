"""Liczenie punktów - czysta funkcja, bez print i input, więc łatwo ją testować.

Sprawdzanie jednej odpowiedzi to teraz metoda Pytanie.czy_poprawna. Liczenie punktów
zostało funkcją: nie ma własnych danych do pamiętania, więc klasa nic by tu nie dała.
"""


def policz_punkty(pytania, wybory):
    """Zwraca liczbę poprawnych odpowiedzi.

    `pytania` to lista obiektów Pytanie, a `wybory` - lista odpowiedzi gracza (numery od 0)
    w tej samej kolejności. Gdy listy mają różną długość, zgłasza ValueError.
    """
    if len(pytania) != len(wybory):
        raise ValueError(f"pytań jest {len(pytania)}, a odpowiedzi {len(wybory)}")
    punkty = 0
    for pytanie, wybor in zip(pytania, wybory):
        if pytanie.czy_poprawna(wybor):
            punkty += 1
    return punkty
