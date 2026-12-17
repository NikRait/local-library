from __future__ import annotations

from library import Book

FILE_NAME = "list_of_books.txt"


def readFromFile() -> list[Book]:
    """Load all valid books from FILE_NAME.

    Empty lines are ignored. A line that cannot be parsed is skipped with a
    warning so one damaged record does not prevent the rest from loading.
    If the file does not exist, an empty list is returned.
    """
    books = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for lineNumber, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    books.append(Book.fromString(line))
                except ValueError:
                    print(f"Пропущена повреждённая строка {lineNumber}.")
    except FileNotFoundError:
        print("Файл библиотеки не найден. Будет создан новый.")
    return books


def saveBooks(books: list[Book]) -> bool:
    """Write the whole book list to FILE_NAME.

    Returns:
        True if the file was written successfully, False otherwise.
    """
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for book in books:
                file.write(book.AppropriateFormatForWriting() + "\n")
        return True
    except OSError as error:
        print(f"Не удалось сохранить библиотеку: {error}")
        return False


def finishingApplication(books: list[Book]):
    """Save the library when the application exits and report the result."""
    if saveBooks(books):
        print(f"Библиотека сохранена в файл {FILE_NAME}.")
    else:
        print("Не удалось сохранить изменения.")
