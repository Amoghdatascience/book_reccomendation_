"""GraphQL API for the book recommender, served at /graphql next to the REST routes.

Example:

    {
      book(title: "1984") {
        title
        author
        similar(limit: 3) { title author }
      }
    }
"""
from typing import List, Optional

import strawberry
from strawberry.extensions import QueryDepthLimiter

from src.collaborative_recommender import books_df, recommendFor
from src.popularity_recommender import popular_books_top
from src.search import search_book

MAX_LIMIT = 50
# Book.similar returns Books, which have their own `similar`; cap how deep a
# client can nest that, since each level runs a recommendation per book.
MAX_QUERY_DEPTH = 6


def _clamp(limit: int) -> int:
    return max(0, min(limit, MAX_LIMIT))


@strawberry.type(description="A book from the Book-Crossing dataset.")
class Book:
    title: str
    author: str
    thumbnail: str = strawberry.field(description="Cover image URL (medium size).")

    @strawberry.field(
        description="Books liked by the same readers (collaborative filtering). "
        "Empty if this book has too few ratings to be in the model."
    )
    def similar(self, limit: int = 5) -> List["Book"]:
        return [_from_item(item) for item in recommendFor(self.title, _clamp(limit))]


def _from_item(item: dict) -> Book:
    """Build a Book from the dicts that search_book and recommendFor return."""
    return Book(title=item["book_name"], author=item["book_author"], thumbnail=item["thumbnail"])


@strawberry.type
class Query:
    @strawberry.field(description="Most popular books (by number and average of ratings).")
    def popular(self, limit: int = 10) -> List[Book]:
        return [
            Book(title=row["Book-Title"], author=row["Book-Author"], thumbnail=row["Image-URL-M"])
            for row in popular_books_top(_clamp(limit))
        ]

    @strawberry.field(description="Books whose title starts with the query (case-insensitive).")
    def search(self, query: str, limit: int = 10) -> List[Book]:
        return [_from_item(item) for item in search_book(query, _clamp(limit))]

    @strawberry.field(description="Look up a book by its exact title; null if there is none.")
    def book(self, title: str) -> Optional[Book]:
        rows = books_df[books_df["Book-Title"] == title]
        if rows.empty:
            return None
        row = rows.iloc[0]
        return Book(title=row["Book-Title"], author=row["Book-Author"], thumbnail=row["Image-URL-M"])


class _DepthLimit(QueryDepthLimiter):
    # Passed as a class so Strawberry builds a fresh one per request; works on
    # versions that pass execution_context to the constructor and those that don't.
    def __init__(self, **_kwargs):
        super().__init__(max_depth=MAX_QUERY_DEPTH)


schema = strawberry.Schema(query=Query, extensions=[_DepthLimit])
