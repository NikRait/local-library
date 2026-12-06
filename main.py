from __future__ import annotations

import os
import sys

FILE_NAME = "list_of_books.txt"
PROPERTIES_SPLITTER = "|p/"
NEWLINE_REPLACEMENT = "|n/"
MIN_RATE = 0.0
MAX_RATE = 100.0


class Book:
    def __init__(self, title, author, genre, rate, review=""):
        self.title = title
        self.author = author
        self.genre = genre
        self.rate = rate
        self.review = review

    @staticmethod
    def _cleanText(value, fieldName: str, allowEmpty: bool = False) -> str:
        text = str(value).strip()
        if not allowEmpty and not text:
            raise ValueError(f"{fieldName} cannot be empty.")
        for marker in (PROPERTIES_SPLITTER, NEWLINE_REPLACEMENT):
            if marker in text:
                raise ValueError(f"{fieldName} cannot contain {marker!r}.")
        return text

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value):
        self._title = Book._cleanText(value, "Title")

    @property
    def author(self) -> str:
        return self._author

    @author.setter
    def author(self, value):
        self._author = Book._cleanText(value, "Author")

    @property
    def genre(self) -> str:
        return self._genre

    @genre.setter
    def genre(self, value):
        self._genre = Book._cleanText(value, "Genre")

    @property
    def rate(self) -> float:
        return self._rate

    @rate.setter
    def rate(self, value):
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError("Rate must be a number.") from None
        if not MIN_RATE <= number <= MAX_RATE:
            raise ValueError(f"Rate must be between {MIN_RATE:g} and {MAX_RATE:g}.")
        self._rate = number

    @property
    def review(self) -> str:
        return self._review

    @review.setter
    def review(self, value):
        self._review = Book._cleanText(value, "Review", allowEmpty=True)

    def __str__(self):
        return f"{self.title} by {self.author} [{self.genre}, {self.rate:g}/{MAX_RATE:g}]"

    def ShowUserOpinion(self) -> str:
        lines = [
            "-" * 60,
            f"{self.title} by {self.author}",
            f"Genre: {self.genre}",
            f"Rate: {self.rate:g}/{MAX_RATE:g}",
        ]
        if self.review:
            lines.append(f"Review: {self.review}")
        lines.append("-" * 60)
        return "\n".join(lines)

    def AppropriateFormatForWriting(self) -> str:
        review = self.review.replace("\n", NEWLINE_REPLACEMENT)
        return PROPERTIES_SPLITTER.join(
            [self.title, self.author, self.genre, f"{self.rate:g}", review]
        )

    @classmethod
    def fromString(cls, line: str) -> "Book":
        title, author, genre, rate, review = line.rstrip("\n").split(
            PROPERTIES_SPLITTER
        )
        return cls(title, author, genre, rate, review.replace(NEWLINE_REPLACEMENT, "\n"))


def clearConsole():
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def printAppName(text: str):
    print("=" * 60)
    print(text.center(60))
    print("=" * 60)


def pause():
    if sys.stdin.isatty():
        input("\nPress Enter to continue...")


def readText(message: str, allowEmpty: bool = False) -> str:
    while True:
        value = input(message).strip()
        if value or allowEmpty:
            return value
        print("This field cannot be empty.")


def readInt(message: str, minValue: int, maxValue: int) -> int:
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
    while True:
        value = input(message).strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")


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


def printBooks(books: list[Book]):
    if not books:
        print("No books found.")
        return
    for index, book in enumerate(books, 1):
        print(f"{index}.\n{book.ShowUserOpinion()}\n")


def showBooks(title: str, books: list[Book]):
    clearConsole()
    printAppName(title)
    printBooks(books)
    pause()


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


def filterByGenre(books: list[Book]):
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
        [book for book in books if book.genre == chosenGenre],
    )


def searchByAuthor(books: list[Book]):
    clearConsole()
    printAppName("Search by author")
    if not books:
        print("The library is empty.")
        pause()
        return

    author = readText("Enter author's name or surname: ")
    showBooks(
        f"Search results for author: {author}",
        [book for book in books if author.casefold() in book.author.casefold()],
    )


def searchByTitle(books: list[Book]):
    clearConsole()
    printAppName("Search by title")
    if not books:
        print("The library is empty.")
        pause()
        return

    title = readText("Enter part of the title: ")
    showBooks(
        f"Search results for title: {title}",
        [book for book in books if title.casefold() in book.title.casefold()],
    )


def chooseBook(books: list[Book]) -> Book | None:
    for index, book in enumerate(books, 1):
        print(f"{index} - {book}")
    choice = readInt("Enter the number of the book (0 to cancel): ", 0, len(books))
    return None if choice == 0 else books[choice - 1]


def creatingNewBook(books: list[Book]) -> Book | None:
    title = readText("Enter the title of new book: ")
    author = readText("Enter the author: ")

    duplicate = any(
        book.title.casefold() == title.casefold()
        and book.author.casefold() == author.casefold()
        for book in books
    )
    if duplicate and not readYesNo(
        "A book with this title and author already exists. Add it anyway? (y/n): "
    ):
        return None

    genre = readText("Enter genre of this book: ")
    rate = readRate(f"Enter rate ({MIN_RATE:g}-{MAX_RATE:g}): ")
    review = readText("Enter review or leave blank: ", allowEmpty=True)
    return Book(title, author, genre, rate, review)


def addNewBook(books: list[Book]):
    clearConsole()
    printAppName("Add a new book")
    try:
        book = creatingNewBook(books)
    except ValueError as error:
        print(f"Could not create the book: {error}")
        pause()
        return

    if book is None:
        print("Adding cancelled.")
        pause()
        return

    books.append(book)
    if saveBooks(books):
        print(f'"{book.title}" was added and saved.')
    else:
        print("The book was added in memory, but saving failed.")
    pause()


def editExistingBook(books: list[Book]):
    clearConsole()
    printAppName("Edit a book")
    if not books:
        print("The library is empty.")
        pause()
        return

    book = chooseBook(books)
    if book is None:
        return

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
            print(f"Error: {error}")
            pause()
            continue

        if saveBooks(books):
            print("Book updated and saved.")
        else:
            print("Book updated in memory, but saving failed.")
        pause()


def deleteExistingBook(books: list[Book]):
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

    index = books.index(book)
    books.pop(index)
    if saveBooks(books):
        print("Book deleted and saved.")
    else:
        books.insert(index, book)
        print("Saving failed, so the book was not deleted.")
    pause()


def showMenu() -> int:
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
        print("\nExiting...")
    finishingApplication(books)


if __name__ == "__main__":
    main()
