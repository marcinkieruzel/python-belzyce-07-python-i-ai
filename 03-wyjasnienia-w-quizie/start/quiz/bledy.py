"""Wyjątki quizu. Wszystkie dziedziczą po BladQuizu, więc main() łapie je jednym except."""


class BladQuizu(Exception):
    """Błąd, przez który quiz nie może działać, np. brak pliku z pytaniami albo uszkodzony JSON."""


class BladPytania(BladQuizu):
    """Pytanie w pliku ma zły format."""
