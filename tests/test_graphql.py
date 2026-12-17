"""GraphQL endpoint tests. They load the real models, so run them from the repo root:

    pytest tests
"""
import pytest
from fastapi.testclient import TestClient

from app import app
from src.collaborative_recommender import recommendFor
from src.popularity_recommender import popular_books_top


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def gql(client, query, **variables):
    response = client.post("/graphql", json={"query": query, "variables": variables})
    assert response.status_code == 200
    return response.json()


def test_popular_matches_rest(client):
    body = gql(client, "{ popular(limit: 3) { title author thumbnail } }")
    rest = popular_books_top(3)
    assert [b["title"] for b in body["data"]["popular"]] == [r["Book-Title"] for r in rest]
    assert body["data"]["popular"][0]["thumbnail"].startswith("http")


def test_search(client):
    body = gql(client, "query($q: String!) { search(query: $q, limit: 2) { title } }", q="harry potter")
    titles = [b["title"] for b in body["data"]["search"]]
    assert len(titles) == 2
    assert all(t.lower().startswith("harry potter") for t in titles)


def test_book_with_similar_matches_rest_recommender(client):
    body = gql(client, '{ book(title: "1984") { title author similar(limit: 3) { title author } } }')
    book = body["data"]["book"]
    assert book["author"] == "George Orwell"
    assert [b["title"] for b in book["similar"]] == [r["book_name"] for r in recommendFor("1984", 3)]


def test_nested_similar(client):
    body = gql(client, '{ book(title: "1984") { similar(limit: 2) { title similar(limit: 2) { title } } } }')
    assert "errors" not in body
    assert all(len(b["similar"]) == 2 for b in body["data"]["book"]["similar"])


def test_unknown_book_is_null(client):
    body = gql(client, '{ book(title: "No Such Book Title 123") { title } }')
    assert body["data"]["book"] is None


def test_limit_is_capped(client):
    body = gql(client, "{ popular(limit: 10000) { title } }")
    assert len(body["data"]["popular"]) == 50


def test_deep_nesting_is_rejected(client):
    nested = "title"
    for _ in range(8):
        nested = f"similar(limit: 1) {{ {nested} }}"
    body = gql(client, f'{{ book(title: "1984") {{ {nested} }} }}')
    assert "errors" in body and "depth" in body["errors"][0]["message"].lower()


def test_rest_routes_still_work(client):
    assert client.get("/hello").json() == {"message": "Hello from book-recommender-api"}
    assert len(client.get("/popular/2").json()) == 2
