from typing import Annotated
import logging

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Path
from starlette import status
from models import Todos
from database import SessionLocal
from .auth import get_current_user

router = APIRouter( # trabaja con las rutas /admin
    prefix='/admin',tags=['admin'])

# INICIO: repite en cada fichero de rutas #
def get_db(): # coge la sesión activa, la cierra y crea una nueva en CADA PETICIÓN a la API (cada get, post)
    db = SessionLocal()
    try: yield db# se para aquí tras hacer la petición a la api y al recibir el resultado, hace el db.close() de abajo
    finally:db.close()
# para todas las peticiones (o casi todas)
db_dependency = Annotated[Session, Depends(get_db)]
# FIN: repite en cada fichero de rutas #
# user logueado en todos los endpoints de este fichero: de la ruta /admin
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.get("/todo", status_code=status.HTTP_200_OK) # GET /admin/todo
async def read_all(user: user_dependency, db: db_dependency):
    if user is None or user.get('user_role') != 'admin': #no logueado(atenticado) o no es admin
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # user está autenticado (logueado) y es 'admin'
    return db.query(Todos).all() # no filtra por mi user.id pq soy admin

@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT) # DELETE /admin/todo/3
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None or user.get('user_role') != 'admin':  #no logueado(atenticado) o no es admin
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # user está autenticado (logueado) y es 'admin'
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first() # no filtra por mi user.id pq soy admin
    if todo_model is None: # no está el todo a borrar
        raise HTTPException(status_code=404, detail='Todo not found.')
    # el todo a borrar existe
    db.query(Todos).filter(Todos.id == todo_id).delete() # no filtra por mi user.id pq soy admin
    db.commit()







