# Personal Library API
A FastAPI and SQLite library with a Typer command-line client.

## Setup (macOS)
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```
Open http://127.0.0.1:8000/docs. Keep the server running. In a second terminal activate the same environment.

## Endpoints
- POST /books/ — create a book with title, author and year.
- GET /books/ — list books; optional skip and limit.
- GET /books/{book_id} — retrieve a book.
- PUT /books/{book_id} — update title, author and year.
- DELETE /books/{book_id} — delete a book.
- GET /books/author/{author} — case-insensitive partial author search.
- GET /books/year/{start_year}/{end_year} — inclusive year filter.
- POST /books/{book_id}/cover — multipart form-data field `file` for image upload to S3.
- Years outside 1800–2025 return HTTP 422.

## Typer commands
```sh
python client.py create-book --title 'The Hobbit' --author 'J.R.R. Tolkien' --year 1937
python client.py get-books
python client.py get-book --book-id 1
python client.py update-book --book-id 1 --title 'The Hobbit' --author 'J.R.R. Tolkien' --year 1938
python client.py delete-book --book-id 1
```
Replace 1 with the actual ID returned by create-book. Additional commands: `search-author --author Orwell`, `year-range --start-year 1900 --end-year 2000`, `get-books --skip 0 --limit 2`.

## AWS S3
Create a private S3 bucket with a globally unique name. Configure AWS credentials using your authorized AWS account (including session token if temporary). Never commit credentials. Set `export LIBRARY_BUCKET=your-bucket-name` in the terminal before starting the API and in the terminal used for backup. Run `python backup_s3.py` after creating books. Verify library.db in S3. Upload a cover through Postman or Swagger UI using field `file`. The saved HTTPS URL identifies the private object; direct anonymous access is not enabled. AWS permissions and charges depend on your account.

## Postman
Import `postman_collection.json`, run requests in order, and capture actual requests and responses. The collection saves the created book ID automatically. Add cloud configuration before testing cover upload.
