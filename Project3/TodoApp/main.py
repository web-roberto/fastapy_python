from fastapi import FastAPI
import models # en models.py -> from database import Base # clase raiz de BDD General
from database import engine# NO importo Base
from routers import auth, todos, admin, users
# los routers que yo he creado


app = FastAPI()

models.Base.metadata.create_all(bind=engine) # une el modelo de BDD (tabla) con el motor de BDD

# importo las rutas API que están separadas
app.include_router(auth.router) # autenticación
app.include_router(todos.router)
app.include_router(admin.router) # sólo administradores autenticados
app.include_router(users.router) # acceso todos los usuarios autenticados

