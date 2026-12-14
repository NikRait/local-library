from __future__ import annotations

# Separator between fields and the replacement for newlines in the text file.
PROPERTIES_SPLITTER = "|p/"
NEWLINE_REPLACEMENT = "|n/"

# Allowed rating range.
MIN_RATE = 0.0
MAX_RATE = 100.0


class Book:
    """Represent one book and validate all of its fields.

    Values are stored in private attributes and exposed through properties.
    """

    def __init__(self, title, author, genre, rate, review=""):
        self.title = title
        self.author = author
        self.genre = genre
        self.rate = rate
        self.review = review

    @staticmethod
    def _cleanText(value, fieldName: str, allowEmpty: bool = False) -> str:
        """Strip text and reject empty values or file-format service markers."""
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
        """Return a short one-line description used in selection lists."""
        return f"{self.title} by {self.author} [{self.genre}, {self.rate:g}/{MAX_RATE:g}]"

    def ShowUserOpinion(self) -> str:
        """Return a formatted multi-line description of the book."""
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
        """Convert the book to one line in the format used by the text file.

        Newlines inside the review are replaced with NEWLINE_REPLACEMENT so
        every book stays on a single line.
        """
        review = self.review.replace("\n", NEWLINE_REPLACEMENT)
        return PROPERTIES_SPLITTER.join(
            [self.title, self.author, self.genre, f"{self.rate:g}", review]
        )

    @classmethod
    def fromString(cls, line: str) -> "Book":
        """Build a Book from one line read from the text file"""
        title, author, genre, rate, review = line.rstrip("\n").split(
            PROPERTIES_SPLITTER
        )
        return cls(title, author, genre, rate, review.replace(NEWLINE_REPLACEMENT, "\n"))


def printBooks(books: list[Book]):
    """Print a numbered list of books, or a message when the list is empty."""
    if not books:
        print("No books found.")
        return
    for index, book in enumerate(books, 1):
        print(f"{index}.\n{book.ShowUserOpinion()}\n")


def hasDuplicate(books: list[Book], title: str, author: str) -> bool:
    """Return True if a book with the same title and author already exists"""
    return any(
        book.title.casefold() == title.casefold()
        and book.author.casefold() == author.casefold()
        for book in books
    )


def addBook(books: list[Book], book: Book):
    """Append a book to the in-memory list."""
    books.append(book)


def removeBook(books: list[Book], book: Book) -> int:
    """Remove a book from the list and return its previous index."""
    index = books.index(book)
    books.pop(index)
    return index


def restoreBook(books: list[Book], book: Book, index: int):
    """Put a removed book back at its original position."""
    books.insert(index, book)
