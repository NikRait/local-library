from __future__ import annotations

import os
import sys

from file_handling import finishingApplication, readFromFile, saveBooks
from library import (
    Book,
    MAX_RATE,
    MIN_RATE,
    addBook,
    hasDuplicate,
    printBooks,
    removeBook,
    restoreBook,
)
from sorting import (
    getBooksByAuthor,
    getBooksByGenre,
    getBooksByTitle,
    getExistingGenres,
    sortByAuthorSurname,
    sortByGenre,
    sortByRate,
    sortByTitle,
)


# Console helpers
def clearConsole():
    """Clear the terminal, but only when it is running interactively."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def printAppName(text: str):
    """Print a centered title"""
    print("=" * 60)
    print(text.center(60))
    print("=" * 60)


def pause():
    """Wait for Enter in an interactive terminal"""
    if sys.stdin.isatty():
        input("\nНажмите Enter, чтобы продолжить...")


def readText(message: str, allowEmpty: bool = False) -> str:
    """Read stripped text and retry while it is empty (unless allowed)."""
    while True:
        value = input(message).strip()
        if value or allowEmpty:
            return value
        print("Поле не может быть пустым.")


def readInt(message: str, minValue: int, maxValue: int) -> int:
    """Read an integer within the given range, retrying on invalid input."""
    while True:
        try:
            value = int(input(message))
        except ValueError:
            print(f"Введите число от {minValue} до {maxValue}.")
            continue
        if minValue <= value <= maxValue:
            return value
        print(f"Введите число от {minValue} до {maxValue}.")


def readRate(message: str) -> float:
    """Read a rating from MIN_RATE to MAX_RATE"""
    while True:
        try:
            value = float(input(message).replace(",", "."))
        except ValueError:
            print(f"Введите число от {MIN_RATE:g} до {MAX_RATE:g}.")
            continue
        if MIN_RATE <= value <= MAX_RATE:
            return value
        print(f"Введите число от {MIN_RATE:g} до {MAX_RATE:g}.")


def readYesNo(message: str) -> bool:
    """Read a yes/no answer and retry until it is y/yes or n/no."""
    while True:
        value = input(message).strip().lower()
        if value in ("д", "да", "y", "yes"):
            return True
        if value in ("н", "нет", "n", "no"):
            return False
        print("Ответьте «д» (да) или «н» (нет).")


# Display

def showBooks(title: str, books: list[Book]):
    """Clear the screen, print a titled book list, then pause."""
    clearConsole()
    printAppName(title)
    printBooks(books)
    pause()


def filterByGenre(books: list[Book]):
    """Ask for a genre and display all books that belong to it."""
    clearConsole()
    printAppName("Фильтр по жанру")
    if not books:
        print("Библиотека пуста.")
        pause()
        return

    genres = getExistingGenres(books)
    for index, genre in enumerate(genres, 1):
        print(f"{index} — {genre}")
    print("0 — Отмена")

    choice = readInt("Выберите жанр: ", 0, len(genres))
    if choice == 0:
        return

    chosenGenre = genres[choice - 1]
    showBooks(
        f"Книги в жанре: {chosenGenre}",
        getBooksByGenre(books, chosenGenre),
    )


def searchByAuthor(books: list[Book]):
    """Ask for an author name or surname and display matching books."""
    clearConsole()
    printAppName("Поиск по автору")
    if not books:
        print("Библиотека пуста.")
        pause()
        return

    author = readText("Введите имя или фамилию автора: ")
    showBooks(
        f"Результаты поиска по автору: {author}",
        getBooksByAuthor(books, author),
    )


def searchByTitle(books: list[Book]):
    """Ask for part of a title and display matching books."""
    clearConsole()
    printAppName("Поиск по названию")
    if not books:
        print("Библиотека пуста.")
        pause()
        return

    title = readText("Введите часть названия: ")
    showBooks(
        f"Результаты поиска по названию: {title}",
        getBooksByTitle(books, title),
    )


def chooseBook(books: list[Book]) -> Book | None:
    """Show numbered books and return the selected one"""
    for index, book in enumerate(books, 1):
        print(f"{index} — {book}")
    choice = readInt("Введите номер книги (0 — отмена): ", 0, len(books))
    return None if choice == 0 else books[choice - 1]


# Add, edit, and delete

def creatingNewBook(books: list[Book]) -> Book | None:
    """Collect input for a new book.

    If a book with the same title and author already exists, the user is asked
    whether to add it anyway.

    Returns:
        The new Book, or None if the user cancels adding a duplicate.
    """
    title = readText("Введите название новой книги: ")
    author = readText("Введите автора: ")

    if hasDuplicate(books, title, author) and not readYesNo(
        "Книга с таким названием и автором уже существует. Добавить её? (д/н): "
    ):
        return None

    genre = readText("Введите жанр книги: ")
    rate = readRate(f"Введите рейтинг (от {MIN_RATE:g} до {MAX_RATE:g}): ")
    review = readText("Введите отзыв или оставьте пустым: ", allowEmpty=True)
    return Book(title, author, genre, rate, review)


def addNewBook(books: list[Book]):
    """Create a book, append it to the list, and save immediately."""
    clearConsole()
    printAppName("Добавление книги")
    try:
        book = creatingNewBook(books)
    except ValueError as error:
        # Book property validation rejected one of the entered values.
        print(f"Не удалось создать книгу: {error}")
        pause()
        return

    if book is None:
        print("Добавление отменено.")
        pause()
        return

    addBook(books, book)
    if saveBooks(books):
        print(f'Книга «{book.title}» добавлена и сохранена.')
    else:
        print("Книга добавлена в память, но сохранить файл не удалось.")
    pause()


def editExistingBook(books: list[Book]):
    """Edit fields of one book in a loop and save after each change."""
    clearConsole()
    printAppName("Редактирование книги")
    if not books:
        print("Библиотека пуста.")
        pause()
        return

    book = chooseBook(books)
    if book is None:
        return

    # The loop lets the user change several fields without reopening the menu.
    while True:
        clearConsole()
        printAppName("Редактирование книги")
        print(book.ShowUserOpinion())
        print("1 — Название")
        print("2 — Автор")
        print("3 — Жанр")
        print("4 — Рейтинг")
        print("5 — Отзыв")
        print("0 — Назад")

        choice = readInt("Что изменить? ", 0, 5)
        if choice == 0:
            return

        try:
            if choice == 1:
                book.title = readText("Введите новое название: ")
            elif choice == 2:
                book.author = readText("Введите нового автора: ")
            elif choice == 3:
                book.genre = readText("Введите новый жанр: ")
            elif choice == 4:
                book.rate = readRate(
                    f"Введите новый рейтинг (от {MIN_RATE:g} до {MAX_RATE:g}): "
                )
            else:
                book.review = readText(
                    "Введите новый отзыв или оставьте пустым: ", allowEmpty=True
                )
        except ValueError as error:
            # The property setter rejected the new value; keep the old one.
            print(f"Ошибка: {error}")
            pause()
            continue

        if saveBooks(books):
            print("Книга изменена и сохранена.")
        else:
            print("Книга изменена в памяти, но сохранить файл не удалось.")
        pause()


def deleteExistingBook(books: list[Book]):
    """Confirm and delete a book, restoring it if saving fails."""
    clearConsole()
    printAppName("Удаление книги")
    if not books:
        print("Библиотека пуста.")
        pause()
        return

    book = chooseBook(books)
    if book is None:
        return

    if not readYesNo(f'Удалить книгу «{book.title}» автора {book.author}? (д/н): '):
        print("Удаление отменено.")
        pause()
        return

    index = removeBook(books, book)
    if saveBooks(books):
        print("Книга удалена и сохранена.")
    else:
        # Saving failed, so undo the deletion to keep memory and file in sync.
        restoreBook(books, book, index)
        print("Не удалось сохранить файл, поэтому книга не удалена.")
    pause()


# Menu and main()

def showMenu() -> int:
    """Print the main menu and return the validated choice."""
    printAppName("Личная библиотека")
    print("1 — Показать все книги (по названию)")
    print("2 — Сортировать по фамилии автора")
    print("3 — Сортировать по жанру")
    print("4 — Сортировать по рейтингу")
    print("5 — Фильтровать по жанру")
    print("6 — Найти по автору")
    print("7 — Найти по названию")
    print("8 — Добавить книгу")
    print("9 — Редактировать книгу")
    print("10 — Удалить книгу")
    print("0 — Сохранить и выйти")
    return readInt("Выберите пункт меню: ", 0, 10)


def main():
    """Load the library and run the menu loop until the user exits."""
    books = readFromFile()
    try:
        while True:
            clearConsole()
            choice = showMenu()

            if choice == 1:
                showBooks("Все книги (по названию)", sortByTitle(books))
            elif choice == 2:
                showBooks("Книги по фамилии автора", sortByAuthorSurname(books))
            elif choice == 3:
                showBooks("Книги по жанру", sortByGenre(books))
            elif choice == 4:
                showBooks("Книги по рейтингу", sortByRate(books))
            elif choice == 5:
                filterByGenre(books)
            elif choice == 6:
                searchByAuthor(books)
            elif choice == 7:
                searchByTitle(books)
            elif choice == 8:
                addNewBook(books)
            elif choice == 9:
                editExistingBook(books)
            elif choice == 10:
                deleteExistingBook(books)
            elif choice == 0:
                break
    except (KeyboardInterrupt, EOFError):
        # Save whatever is in memory even if the user interrupts the program.
        print("\nЗавершение работы...")
    finishingApplication(books)


if __name__ == "__main__":
    main()
