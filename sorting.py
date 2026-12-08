from __future__ import annotations

from library import Book


def authorSurname(author: str) -> str:
    if "," in author:
        return author.split(",", 1)[0].strip().casefold()
    parts = author.split()
    return parts[-1].casefold() if parts else ""


def sortByTitle(books: list[Book]) -> list[Book]:
    return sorted(books, key=lambda book: book.title.casefold())


def sortByAuthorSurname(books: list[Book]) -> list[Book]:
    return sorted(
        books,
        key=lambda book: (authorSurname(book.author), book.title.casefold()),
    )


def sortByGenre(books: list[Book]) -> list[Book]:
    return sorted(
        books,
        key=lambda book: (book.genre.casefold(), book.title.casefold()),
    )


def sortByRate(books: list[Book]) -> list[Book]:
    return sorted(books, key=lambda book: (-book.rate, book.title.casefold()))


def getExistingGenres(books: list[Book]) -> list[str]:
    return sorted({book.genre for book in books})


def getBooksByGenre(books: list[Book], genre: str) -> list[Book]:
    return [book for book in books if book.genre == genre]


def getBooksByAuthor(books: list[Book], query: str) -> list[Book]:
    return [book for book in books if query.casefold() in book.author.casefold()]


def getBooksByTitle(books: list[Book], query: str) -> list[Book]:
    return [book for book in books if query.casefold() in book.title.casefold()]
