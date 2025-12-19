from typing import Optional
from fastapi import FastAPI, Path, Query, HTTPException, Body
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()

class Book: #Clase normal que es un registro de una tabla con __init__
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int
    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date
# 5 maneras de indicar que UN CAMPO ES OPCIONAL EN PYDANTIC con = None:
""" w1: Optional[str] = None
    w2: Optional[str] = Field(default=None)
    w3: Optional[Annotated[str, Field(description='this works!')]] = None
    w4: Annotated[str, Field(default=None)]
    e1: Optional[Annotated[str, Field(default=None)]]"""

class BookRequest(BaseModel): # Clase de Pydantic
    # id es opcional pq del body lo recibo sin el id que lo asigno yo
    id: Optional[int] = Field(description='ID is not needed on create', default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    rating: int = Field(gt=0, lt=6)
    published_date: int = Field(gt=1999, lt=2031)
    # el Example de abajo aparece en el Swagger en Schemas.BookRequest.Example para que separ rellenar el Body en un POST
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingwithroby",
                "description": "A new description of a book",
                "rating": 5,
                'published_date': 2029
            }
        }
    }
# es una tabla donde cada registro es un objeto de Book creado 'in situ' sin guardar en variables
# GET /BOOKS -> DE DEVUELVE TODO COMO ESTÁ AQUÍ
BOOKS = [
    Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2030),
    Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2030),
    Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2029),
    Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2028),
    Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2027),
    Book(6, 'HP3', 'Author 3', 'Book Description', 1, 2026)
]

@app.get("/books", status_code=status.HTTP_200_OK) # GET /books
async def read_all_books():
    return BOOKS # el correcto devolverlo TODO así en la API

@app.get("/books/{book_id}", status_code=status.HTTP_200_OK) # GET /books/1
status.
async def read_book(book_id: int = Path(gt=0)): #id > 0 Path es el {book_id} de la url
    for book in BOOKS:
        if book.id == book_id:
            return book # devuelve la instancia o registro por la API
    raise HTTPException(status_code=404, detail='Item not found') # envía una excepcion HTTP por la API al cliente

@app.get("/books/", status_code=status.HTTP_200_OK) # GET /books/?book_rating=3
async def read_book_by_rating(book_rating: int = Query(gt=0, lt=6)): # Query coge el ? de la url
    books_to_return = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_to_return.append(book)
    return books_to_return # devuelve una lista de instancias u objetos

@app.get("/books/publish/", status_code=status.HTTP_200_OK) # GET /books/publish/?published_date=2025
async def read_books_by_publish_date(published_date: int = Query(gt=1999, lt=2031)):
    books_to_return = []
    for book in BOOKS:
        if book.published_date == published_date:
            books_to_return.append(book)
    return books_to_return # devuelve una lista de instancias u objetos

@app.post("/create-book", status_code=status.HTTP_201_CREATED) #POST /create-book y dato en Body()
# el Body es el book_request de la clase 'BookRequest' (que es Pydantic) y realiza la validación al recibir los datos dinámicamente
async def create_book(book_request: BookRequest): # al recibir el Body hace Pydanic la validación
    new_book = Book(**book_request.model_dump())
    # creo una instancia de Book desde los datos del Bdoy desempaquetado y convertidos a obj Python con .model_dump()
    BOOKS.append(find_book_id(new_book)) # añado la instancia recien creada a la lista de BOOK
def find_book_id(book: Book): # devuelve la instancia con el id modificado al id +1
    book.id = 1 if len(BOOKS) == 0 else BOOKS[-1].id + 1 #lo añade al final de la lista con el último id +1
    return book

@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)# PUT /books/update_book y dato en Body()
async def update_book(book: BookRequest):  # al recibir el Body hace Pydanic la validación
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] = book
            book_changed = True
    if not book_changed: #si no lo ha encontrado, no lo puede modificar
        raise HTTPException(status_code=404, detail='Item not found') # envía una excepcion HTTP por la API al cliente

@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT) # DELETE /books/3
async def delete_book(book_id: int = Path(gt=0)): # Path es el {book_id}
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            book_changed = True
            break
    if not book_changed:#si no lo ha encontrado, no lo puede borrar
        raise HTTPException(status_code=404, detail='Item not found') # envía una excepcion HTTP por la API al cliente
