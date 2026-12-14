from __future__ import annotations

from library import Book


def authorSurname(author: str) -> str:
    """Return the surname used as the sorting key.

    Supports both "Surname, Name" and "Name Surname" formats.
    """
    if "," in author:
        return author.split(",", 1)[0].strip().casefold()
    parts = author.split()
    return parts[-1].casefold() if parts else ""


def sortByTitle(books: list[Book]) -> list[Book]:
    """Return a new list sorted alphabetically by title."""
    return sorted(books, key=lambda book: book.title.casefold())


def sortByAuthorSurname(books: list[Book]) -> list[Book]:
    """Return a new list sorted by author surname, then by title."""
    return sorted(
        books,
        key=lambda book: (authorSurname(book.author), book.title.casefold()),
    )


def sortByGenre(books: list[Book]) -> list[Book]:
    """Return a new list sorted by genre, then by title."""
    return sorted(
        books,
        key=lambda book: (book.genre.casefold(), book.title.casefold()),
    )


def sortByRate(books: list[Book]) -> list[Book]:
    """Return a new list sorted by rating, highest first."""
    return sorted(books, key=lambda book: (-book.rate, book.title.casefold()))


def getExistingGenres(books: list[Book]) -> list[str]:
    """Return the unique genres in the list, sorted alphabetically."""
    return sorted({book.genre for book in books})


def getBooksByGenre(books: list[Book], genre: str) -> list[Book]:
    """Return all books that belong to the given genre."""
    return [book for book in books if book.genre == genre]


def getBooksByAuthor(books: list[Book], query: str) -> list[Book]:
    """Return books whose author contains the query (case-insensitive)."""
    return [book for book in books if query.casefold() in book.author.casefold()]


def getBooksByTitle(books: list[Book], query: str) -> list[Book]:
    """Return books whose title contains the query (case-insensitive)."""
    return [book for book in books if query.casefold() in book.title.casefold()]
