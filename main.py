import os
from uuid import uuid4
from typing import Optional, List
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict
from database import Book, get_db

app = FastAPI(title='Personal Library API', description='API for managing a personal library')

class BookModel(BaseModel):
    title: str
    author: str
    year: int = Field(..., ge=1800, le=2025)

class BookResponse(BookModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cover_url: Optional[str] = None

def find_book(book_id, db):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, 'Book not found')
    return book

@app.post('/books/', response_model=BookResponse)
def create_book(book: BookModel, db: Session = Depends(get_db)):
    item = Book(**book.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get('/books/', response_model=List[BookResponse])
def get_books(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    return db.query(Book).order_by(Book.id).offset(skip).limit(limit).all()

@app.get('/books/author/{author}', response_model=List[BookResponse])
def search_author(author: str, db: Session = Depends(get_db)):
    return db.query(Book).filter(Book.author.ilike(f'%{author}%')).all()

@app.get('/books/year/{start_year}/{end_year}', response_model=List[BookResponse])
def year_range(start_year: int, end_year: int, db: Session = Depends(get_db)):
    if start_year > end_year:
        raise HTTPException(400, 'Start year must not exceed end year')
    return db.query(Book).filter(Book.year.between(start_year, end_year)).all()

@app.get('/books/{book_id}', response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return find_book(book_id, db)

@app.put('/books/{book_id}', response_model=BookResponse)
def update_book(book_id: int, book: BookModel, db: Session = Depends(get_db)):
    item = find_book(book_id, db)
    for key, value in book.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

@app.delete('/books/{book_id}')
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db.delete(find_book(book_id, db))
    db.commit()
    return {'message': 'Book deleted'}

@app.post('/books/{book_id}/cover', response_model=BookResponse)
def upload_cover(book_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    item = find_book(book_id, db)
    extensions = {'image/jpeg': '.jpg', 'image/png': '.png', 'image/webp': '.webp'}
    if file.content_type not in extensions:
        raise HTTPException(400, 'Use a JPEG, PNG or WebP image')
    bucket = os.getenv('LIBRARY_BUCKET')
    if not bucket:
        raise HTTPException(503, 'Set LIBRARY_BUCKET before uploading')
    key = f'covers/{uuid4().hex}{extensions[file.content_type]}'
    try:
        boto3.client('s3').upload_fileobj(file.file, bucket, key, ExtraArgs={'ContentType': file.content_type})
    except (BotoCoreError, ClientError):
        raise HTTPException(502, 'S3 upload failed; check credentials and bucket permissions')
    item.cover_url = f'https://{bucket}.s3.amazonaws.com/{key}'
    db.commit()
    db.refresh(item)
    return item
