import json
import typer
import requests

app = typer.Typer()
API_URL = 'http://127.0.0.1:8000'

def call(method, path, **kwargs):
    try:
        response = requests.request(method, API_URL + path, timeout=30, **kwargs)
        typer.echo(json.dumps(response.json(), indent=2))
        if not response.ok:
            raise typer.Exit(1)
    except requests.RequestException as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(1)

@app.command()
def create_book(title: str = typer.Option(...), author: str = typer.Option(...), year: int = typer.Option(...)):
    call('POST', '/books/', json=dict(title=title, author=author, year=year))

@app.command()
def get_books(skip: int = 0, limit: int = 100):
    call('GET', '/books/', params=dict(skip=skip, limit=limit))

@app.command()
def get_book(book_id: int = typer.Option(...)):
    call('GET', f'/books/{book_id}')

@app.command()
def update_book(book_id: int = typer.Option(...), title: str = typer.Option(...), author: str = typer.Option(...), year: int = typer.Option(...)):
    call('PUT', f'/books/{book_id}', json=dict(title=title, author=author, year=year))

@app.command()
def delete_book(book_id: int = typer.Option(...)):
    call('DELETE', f'/books/{book_id}')

@app.command()
def search_author(author: str = typer.Option(...)):
    call('GET', f'/books/author/{author}')

@app.command()
def year_range(start_year: int = typer.Option(...), end_year: int = typer.Option(...)):
    call('GET', f'/books/year/{start_year}/{end_year}')

if __name__ == '__main__':
    app()
