from fastapi import Body, FastAPI
app = FastAPI()
BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'science'},
    {'title': 'Title Three', 'author': 'Author Three', 'category': 'history'},
    {'title': 'Title Four', 'author': 'Author Four', 'category': 'math'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'math'},
    {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
]
# todos los libros
@app.get("/books") #/books
async def read_all_books():
    return BOOKS
# un libro por su título
@app.get("/books/{book_title}") #/books/Title%20Five
async def read_book(book_title: str):
    for book in BOOKS:
        if book.get('title').casefold() == book_title.casefold():
            return book
# Todos los libros de esa categoria
@app.get("/books/") #/books/?category=science
async def read_category_by_query(category: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('category').casefold() == category.casefold():
            books_to_return.append(book)
    return books_to_return

# Todos los libros de un autor (author por path or query parameters)
@app.get("/books/author/") #/books/author/Author%20Five o /books/author/?author=Author%20Five
async def read_books_by_author_path(author: str): #author:'Author Five'
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == author.casefold():
            books_to_return.append(book)
    return books_to_return
# parámetro dinámico y Query en la misma linea: se deben cumplir las dos condiciones
@app.get("/books/{book_author}/")#/books/Author%20Five/?category=math (ambas condiciones)
async def read_author_category_by_query(book_author: str, category: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == book_author.casefold() and \
                book.get('category').casefold() == category.casefold():
            books_to_return.append(book)
    return books_to_return

@app.post("/books/create_book") #POST /books/create_book -> datos por el body
async def create_book(new_book=Body()): # lee del body -> new_book=Body()
    BOOKS.append(new_book)

@app.put("/books/update_book") #PUT /books/update_book -> datos por el body
async def update_book(updated_book=Body()):# lee del body -> updated_book=Body()
    for i in range(len(BOOKS)):
        if BOOKS[i].get('title').casefold() == updated_book.get('title').casefold():
            BOOKS[i] = updated_book # el libro debe exitir para actualizarlo

@app.delete("/books/delete_book/{book_title}") # DELETE /books/delete_book/'Author Five'
async def delete_book(book_title: str):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('title').casefold() == book_title.casefold():
            BOOKS.pop(i)
            break
