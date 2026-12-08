from __future__ import annotations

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


def printBooks(books: list[Book]):
    if not books:
        print("No books found.")
        return
    for index, book in enumerate(books, 1):
        print(f"{index}.\n{book.ShowUserOpinion()}\n")


def hasDuplicate(books: list[Book], title: str, author: str) -> bool:
    return any(
        book.title.casefold() == title.casefold()
        and book.author.casefold() == author.casefold()
        for book in books
    )


def addBook(books: list[Book], book: Book):
    books.append(book)


def removeBook(books: list[Book], book: Book) -> int:
    index = books.index(book)
    books.pop(index)
    return index


def restoreBook(books: list[Book], book: Book, index: int):
    books.insert(index, book)
