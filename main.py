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
        input("\nPress Enter to continue...")


# ---------- Input helpers ----------

def readText(message: str, allowEmpty: bool = False) -> str:
    """Read stripped text and retry while it is empty (unless allowed)."""
    while True:
        value = input(message).strip()
        if value or allowEmpty:
            return value
        print("This field cannot be empty.")


def readInt(message: str, minValue: int, maxValue: int) -> int:
    """Read an integer within the given range, retrying on invalid input."""
    while True:
        try:
            value = int(input(message))
        except ValueError:
            print(f"Please enter a number from {minValue} to {maxValue}.")
            continue
        if minValue <= value <= maxValue:
            return value
        print(f"Please enter a number from {minValue} to {maxValue}.")


def readRate(message: str) -> float:
    """Read a rating from MIN_RATE to MAX_RATE"""
    while True:
        try:
            value = float(input(message).replace(",", "."))
        except ValueError:
            print(f"Please enter a number from {MIN_RATE:g} to {MAX_RATE:g}.")
            continue
        if MIN_RATE <= value <= MAX_RATE:
            return value
        print(f"Please enter a number from {MIN_RATE:g} to {MAX_RATE:g}.")


def readYesNo(message: str) -> bool:
    """Read a yes/no answer and retry until it is y/yes or n/no."""
    while True:
        value = input(message).strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")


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
    printAppName("Filter by genre")
    if not books:
        print("The library is empty.")
        pause()
        return

    genres = getExistingGenres(books)
    for index, genre in enumerate(genres, 1):
        print(f"{index} - {genre}")
    print("0 - Cancel")

    choice = readInt("Choose genre: ", 0, len(genres))
    if choice == 0:
        return

    chosenGenre = genres[choice - 1]
    showBooks(
        f"Books in genre: {chosenGenre}",
        getBooksByGenre(books, chosenGenre),
    )


def searchByAuthor(books: list[Book]):
    """Ask for an author name or surname and display matching books."""
    clearConsole()
    printAppName("Search by author")
    if not books:
        print("The library is empty.")
        pause()
        return

    author = readText("Enter author's name or surname: ")
    showBooks(
        f"Search results for author: {author}",
        getBooksByAuthor(books, author),
    )


def searchByTitle(books: list[Book]):
    """Ask for part of a title and display matching books."""
    clearConsole()
    printAppName("Search by title")
    if not books:
        print("The library is empty.")
        pause()
        return

    title = readText("Enter part of the title: ")
    showBooks(
        f"Search results for title: {title}",
        getBooksByTitle(books, title),
    )


def chooseBook(books: list[Book]) -> Book | None:
    """Show numbered books and return the selected one"""
    for index, book in enumerate(books, 1):
        print(f"{index} - {book}")
    choice = readInt("Enter the number of the book (0 to cancel): ", 0, len(books))
    return None if choice == 0 else books[choice - 1]


# Add, edit, and delete

def creatingNewBook(books: list[Book]) -> Book | None:
    """Collect input for a new book.

    If a book with the same title and author already exists, the user is asked
    whether to add it anyway.
    """
    title = readText("Enter the title of new book: ")
    author = readText("Enter the author: ")

    if hasDuplicate(books, title, author) and not readYesNo(
        "A book with this title and author already exists. Add it anyway? (y/n): "
    ):
        return None

    genre = readText("Enter genre of this book: ")
    rate = readRate(f"Enter rate ({MIN_RATE:g}-{MAX_RATE:g}): ")
    review = readText("Enter review or leave blank: ", allowEmpty=True)
    return Book(title, author, genre, rate, review)


def addNewBook(books: list[Book]):
    """Create a book, append it to the list, and save immediately."""
    clearConsole()
    printAppName("Add a new book")
    try:
        book = creatingNewBook(books)
    except ValueError as error:
        # Book property validation rejected one of the entered values.
        print(f"Could not create the book: {error}")
        pause()
        return

    if book is None:
        print("Adding cancelled.")
        pause()
        return

    addBook(books, book)
    if saveBooks(books):
        print(f'"{book.title}" was added and saved.')
    else:
        print("The book was added in memory, but saving failed.")
    pause()


def editExistingBook(books: list[Book]):
    """Edit fields of one book in a loop and save after each change."""
    clearConsole()
    printAppName("Edit a book")
    if not books:
        print("The library is empty.")
        pause()
        return

    book = chooseBook(books)
    if book is None:
        return

    # The loop lets the user change several fields without reopening the menu.
    while True:
        clearConsole()
        printAppName("Edit a book")
        print(book.ShowUserOpinion())
        print("1 - Title")
        print("2 - Author")
        print("3 - Genre")
        print("4 - Rate")
        print("5 - Review")
        print("0 - Back")

        choice = readInt("What do you want to change? ", 0, 5)
        if choice == 0:
            return

        try:
            if choice == 1:
                book.title = readText("Enter new title: ")
            elif choice == 2:
                book.author = readText("Enter new author: ")
            elif choice == 3:
                book.genre = readText("Enter new genre: ")
            elif choice == 4:
                book.rate = readRate(f"Enter new rate ({MIN_RATE:g}-{MAX_RATE:g}): ")
            else:
                book.review = readText("Enter new review or leave blank: ", allowEmpty=True)
        except ValueError as error:
            # The property setter rejected the new value; keep the old one.
            print(f"Error: {error}")
            pause()
            continue

        if saveBooks(books):
            print("Book updated and saved.")
        else:
            print("Book updated in memory, but saving failed.")
        pause()


def deleteExistingBook(books: list[Book]):
    """Confirm and delete a book, restoring it if saving fails."""
    clearConsole()
    printAppName("Delete a book")
    if not books:
        print("The library is empty.")
        pause()
        return

    book = chooseBook(books)
    if book is None:
        return

    if not readYesNo(f'Delete "{book.title}" by {book.author}? (y/n): '):
        print("Deleting cancelled.")
        pause()
        return

    index = removeBook(books, book)
    if saveBooks(books):
        print("Book deleted and saved.")
    else:
        # Saving failed, so undo the deletion to keep memory and file in sync.
        restoreBook(books, book, index)
        print("Saving failed, so the book was not deleted.")
    pause()


# Menu and main()

def showMenu() -> int:
    """Print the main menu and return the validated choice."""
    printAppName("Local Library")
    print("1 - Show all books (sorted by title)")
    print("2 - Sort books by author's surname")
    print("3 - Sort books by genre")
    print("4 - Sort books by rating")
    print("5 - Filter by genre")
    print("6 - Search by author")
    print("7 - Search by title")
    print("8 - Add a new book")
    print("9 - Edit a book")
    print("10 - Delete a book")
    print("0 - Save and exit")
    return readInt("Choose an option: ", 0, 10)


def main():
    """Load the library and run the menu loop until the user exits."""
    books = readFromFile()
    try:
        while True:
            clearConsole()
            choice = showMenu()

            if choice == 1:
                showBooks("All books (sorted by title)", sortByTitle(books))
            elif choice == 2:
                showBooks("Books sorted by author's surname", sortByAuthorSurname(books))
            elif choice == 3:
                showBooks("Books sorted by genre", sortByGenre(books))
            elif choice == 4:
                showBooks("Books sorted by rating", sortByRate(books))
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
        print("\nExiting...")
    finishingApplication(books)


if __name__ == "__main__":
    main()
