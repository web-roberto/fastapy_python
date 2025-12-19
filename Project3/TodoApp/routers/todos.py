from typing import Annotated
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Path
from starlette import status
from models import Todos
from database import SessionLocal
from .auth import get_current_user
import logging


router = APIRouter()  # trabaja con las rutas /

# INICIO: repite en cada fichero de rutas #
def get_db(): # coge la sesión activa, la cierra y crea una nueva en CADA PETICIÓN a la API (cada get, post)
    db = SessionLocal()
    try: yield db# se para aquí tras hacer la petición a la api y al recibir el resultado, hace el db.close() de abajo
    finally:db.close()
# para todas las peticiones (o casi todas)
db_dependency = Annotated[Session, Depends(get_db)]
# FIN: repite en cada fichero de rutas #

# user logueado en todos los endpoints de este fichero: de la ruta /
user_dependency = Annotated[dict, Depends(get_current_user)]

class TodoRequest(BaseModel): # pydantic para validar el Body que me envía (el id no me lo envían)
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool

@router.get("/", status_code=status.HTTP_200_OK) # GET /
async def read_all(user: user_dependency, db: db_dependency): # user logueado
    print('*********** ROBERTO --read_all: ')
    if user is None: # user NO logueado
        raise HTTPException(status_code=401, detail='Authentication Failed')
    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all() # select * form Todos where owner.id=user.id

@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK) # GET /todo/2
async def read_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)): # user logueado
    print('*********** ROBERTO -GET /todo/2 --read_todo: -user',user)

    if user is None: # user NO logueado
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # select * form Todos where owner.id=user.id and id=todo_id y coge sólo el 1º:
    # el and lo hace como .filter().filter()
    # \ continua la instrucción en la linea de abajo

    print('*********** ROBERTO -GET /todo/2 --read_todo: user logeado ')
    todo_model = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    print('*********** ROBERTO -GET /todo/2 --read_todo: todo_modelo ', todo_model)
    if todo_model is not None: # si el select ha tenido éxito
        return todo_model
    raise HTTPException(status_code=404, detail='Todo not found.')

@router.post("/todo", status_code=status.HTTP_201_CREATED) # POST /todo y datos en Body
async def create_todo(user: user_dependency, db: db_dependency,
                      todo_request: TodoRequest): # valida el Body con el Pydantics cuando le llega el POST
    if user is None: # user NO logueado
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # creo instancia(objeto) de Todo con los datos del Body desempaquetados y convetido a obj con .model_dump()
    todo_model = Todos(**todo_request.model_dump(), owner_id=user.get('id')) # añado el id del usuario activo al crear la instanacia
    print('*********** ROBERTO -GET /todo/2 --update_todo: todo_modelo ', todo_model)

    # INSERT into Todos ()... values(..)
    db.add(todo_model) # sqlalquemy: añade registro(instancia) de la tabla(clase) Todos a la BDD
    db.commit() # ejecuta el db.add manualmente

@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)  # PUT /todo/3 y datos en Body
async def update_todo(user: user_dependency, db: db_dependency,
                      todo_request: TodoRequest, # valida el Body con el Pydantics cuando le llega el PUT
                      todo_id: int = Path(gt=0)):
    if user is None: # user NO logueado
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # como en el GET /todo/2:
    todo_model = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    print('*********** ROBERTO -GET /todo/2 --update_todo: todo_modelo ', todo_model)

    if todo_model is None:# si el select NO ha tenido éxito
        raise HTTPException(status_code=404, detail='Todo not found.')
    # si el select SI ha tenido éxito modifico la instancia(registro) con los nuevos datos del Body
    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete
    # UPDATE .. SET...  into Todos WHERE ..
    db.add(todo_model) ## el .add se usan para UPDATE y para INSERT
    db.commit()

@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)  # DELETE /todo/3
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:  # user NO logueado
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # como en el GET /todo/2:
    todo_model = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    print('*********** ROBERTO -GET /todo/2 --delete_todo: todo_modelo ', todo_model)

    if todo_model is None: # si el select NO ha tenido éxito
        raise HTTPException(status_code=404, detail='Todo not found.')
    # si el select SI ha tenido éxito -> .delete() repitiendo el select de arriba
    db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get('id')).delete()
    db.commit()












