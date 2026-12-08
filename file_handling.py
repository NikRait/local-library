from __future__ import annotations

from library import Book

FILE_NAME = "list_of_books.txt"


def readFromFile() -> list[Book]:
    books = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for lineNumber, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    books.append(Book.fromString(line))
                except ValueError:
                    print(f"Skipping broken line {lineNumber}.")
    except FileNotFoundError:
        print("Library file not found. A new one will be created.")
    return books


def saveBooks(books: list[Book]) -> bool:
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for book in books:
                file.write(book.AppropriateFormatForWriting() + "\n")
        return True
    except OSError as error:
        print(f"Could not save the library: {error}")
        return False


def finishingApplication(books: list[Book]):
    if saveBooks(books):
        print(f"Library saved to {FILE_NAME}.")
    else:
        print("Your changes could not be saved.")
