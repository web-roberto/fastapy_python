from typing import Annotated
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Path
from starlette import status
from models import Users
from database import SessionLocal
from .auth import get_current_user
from passlib.context import CryptContext
import logging


router = APIRouter(  # trabaja con las rutas /user
    prefix='/user',tags=['user'])

# INICIO: repite en cada fichero de rutas #
def get_db(): # coge la sesión activa, la cierra y crea una nueva en CADA PETICIÓN a la API (cada get, post)
    db = SessionLocal()
    try: yield db# se para aquí tras hacer la petición a la api y al recibir el resultado, hace el db.close() de abajo
    finally:db.close()
# para todas las peticiones (o casi todas)
db_dependency = Annotated[Session, Depends(get_db)]
# FIN: repite en cada fichero de rutas #

user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

class UserVerification(BaseModel): # validacion de cambio de password
    password: str
    new_password: str = Field(min_length=6)

@router.get('/', status_code=status.HTTP_200_OK) # GET user/
async def get_user(user: user_dependency, db: db_dependency):
    if user is None: #usuario no logueado(autenticado)
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # devuelve mi usuario completo de la tabla Users
    return db.query(Users).filter(Users.id == user.get('id')).first()

@router.put("/password", status_code=status.HTTP_204_NO_CONTENT) # PUT user/password
async def change_password(user: user_dependency, db: db_dependency,
                          user_verification: UserVerification): # validacion de cambio de password con pydantic
    if user is None: #usuario no logueado(autenticado)
        raise HTTPException(status_code=401, detail='Authentication Failed')
    # user logueado(autenticado)
    # devuelve mi usuario completo de la tabla Users
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    # comprueba mi contraseña actual con la de mi registro de User
    if not bcrypt_context.verify(user_verification.password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail='Error on password change')
    # la contaseña introducido vieja y la guardada en Users coinciden -> guardo la nueva
    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.add(user_model) # UPDATE en User con el campo .hashed_password modificado
    db.commit()







