# Book Recommendation System with React UI
This is a simple recommendation system project that implements **popularity based** recommendation system and **collborative filtering system** to recommend books.

## Steps to setup the project

### Setting up the backend
1. Create an python environment with python version = 3.11.5, for conda it will be :
    ```
        conda create --name book-recommendation python=3.11.5
    ```

2. Then activate the environment, for conda :
    ```
        conda activate book-recommendation
    ```

3. Install the dependencies using pip 
    ```
        pip install -r requirements.txt
    ```

### Starting Fast API backend
Starting backend for development :
```
    python app.py -e dev 
```
Starting backend for production :
```
    python app.py -w 4
```
** *optional argument : -w/--workers (default 1) (only for production)*

Visit [http://localhost:8000/hello](http://localhost:8000/hello) to check if backend api running properly. You should see this message :
```json
    {
        "message": "Hello from book-recommender-api"
    }
```
API docs will be available at :
- [http://localhost:8000/docs](http://localhost:8000/docs)
- [http://localhost:8000/redoc](http://localhost:8000/redoc)

## GraphQL API
Alongside the REST routes, the backend serves a GraphQL API at [http://localhost:8000/graphql](http://localhost:8000/graphql). Open that URL in a browser for the GraphiQL explorer, which shows the schema and lets you run queries.

| Field | Returns |
|---|---|
| `popular(limit: Int = 10)` | Most popular books |
| `search(query: String!, limit: Int = 10)` | Books whose title starts with `query` |
| `book(title: String!)` | The book with that exact title, or `null` |
| `Book.similar(limit: Int = 5)` | Books liked by the same readers (collaborative filtering) |

Because `similar` is a field on `Book`, one request can fetch a book, its recommendations, and their recommendations:
```graphql
{
  book(title: "1984") {
    author
    similar(limit: 3) {
      title
      author
      similar(limit: 2) { title }
    }
  }
}
```
With curl:
```
curl -s localhost:8000/graphql -H 'content-type: application/json' \
  -d '{"query": "{ popular(limit: 3) { title author } }"}'
```
Limits are capped at 50, and queries nested deeper than 6 levels are rejected, so a single request can't trigger an unbounded number of recommendations. More examples are in [rest/app.rest](rest/app.rest).

## Tests
```
pytest tests
```
Run from the repo root; the tests load the trained models in [/models](models).

## To work on UI (React)
### To start the development server (vite + react + tailwindcss) :
```
    cd ui
```
If you're running it for the first time :
```
    npm i
```
then
```
    npm run dev
```
### Building the ui
```
    npm run build 
```
The output directory will be : [/public](public)

## Other important stuff
- To change backend port in development or production use [/config](config).
- [Dataset](data) taken from [kaggle](https://www.kaggle.com/datasets/arashnic/book-recommendation-dataset).
- Followed tutorial of [CampusX](https://www.youtube.com/watch?v=1YoD0fg3_EM&t=2437s) to create this project's backend.
