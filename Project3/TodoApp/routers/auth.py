from datetime import timedelta, datetime, timezone
from typing import Annotated

import logging
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from database import SessionLocal
from models import Users
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
import json

router = APIRouter( # trabaja con las rutas /auth
    prefix='/auth',tags=['auth'])

SECRET_KEY = '197b2c37c391bed93fe80344197b2c37c391bed93fe80344fe73b806947a65e36206e05a1a23c2fa12702fe3fe73b806947a65e36206e05a1a23c2fa12702fe3'
ALGORITHM = 'HS256'
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token') #url para enviar/recibir el token

class CreateUserRequest(BaseModel): # validación del usuario que se envía en el Body en un POST
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str

class Token(BaseModel):  # validación del token
    access_token: str
    token_type: str

# INICIO: repite en cada fichero de rutas #
def get_db(): # coge la sesión activa, la cierra y crea una nueva en CADA PETICIÓN a la API (cada get, post)
    db = SessionLocal()
    try: yield db# se para aquí tras hacer la petición a la api y al recibir el resultado, hace el db.close() de abajo
    finally:db.close()
# para todas las peticiones (o casi todas)
db_dependency = Annotated[Session, Depends(get_db)]
# FIN: repite en cada fichero de rutas #

def authenticate_user(username: str, password: str, db): # devuelve el usuario si existe y conciden las contraseñas
    print('*********** ROBERTO -authenticate_user-username: ', username)
    print('*********** ROBERTO -authenticate_user-password: ', password)

    user = db.query(Users).filter(Users.username == username).first()

    print('*********** ROBERTO -authenticate_user--TRAS QUERY- user: ', user)
    if not user: return False # usuario no está en la BDD
    # usuario SI está en la BDD y compruebo la contraseña:
    print('*********** ROBERTO -authenticate_user--TRAS QUERY')
    if not bcrypt_context.verify(password, user.hashed_password): return False # contraseña no correcta
    print('*********** ROBERTO -authenticate_user--comprobar passwords y coinciden- user: ',user)
    return user # usuario SI está en la BDD y contraseña correcta -> devuelve el usuario

def create_access_token(username: str, user_id: int, role: str, expires_delta: timedelta):
    print('*********** ROBERTO -create_access_token')

    encode = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta # hora local actual + 20 minutos
    encode.update({'exp': expires}) # machaca el campo 'exp'
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM) #codifica jwt con mi secret(del servidor)

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]): # token es str y se ejecuta
    print('*********** ROBERTO -get_current_user')
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]) # extrae el user del token firmado por mi (server)
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        user_role: str = payload.get('role')
        if username is None or user_id is None: #si no hay username o id tras la extraccción pq no lo he firmado yo....
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='get_current_user-Could not validate user.')
        # si ha funcionado la extracción del user del token, devuelve el id del user,username y rol
        return {'username': username, 'id': user_id, 'user_role': user_role}
    except JWTError: #excepción durante la extración/decodificación del token
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='get_current_user-Could not validate user.')

@router.post("/", status_code=status.HTTP_201_CREATED) # POST auth/ y crea el usuario
async def create_user(db: db_dependency,
                      create_user_request: CreateUserRequest): # valida el usuario con pydantic
    print('*********** ROBERTO -create_user')
    create_user_model = Users( # crea una instancia/objeto(registro) de la clase(tabla) Users
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        is_active=True
    )
    db.add(create_user_model) # INSERT into Users (...) values(..)
    db.commit()

@router.post("/token", response_model=Token) # POST auth/token y valida el token de RESPUESTA con pydantic
# el form_data edel tipo OAuth2PasswordRequestForm
# crea un token con los datos del usuario autentidado dentro del token y valido 20 minutos
# el LOGIN lanza esta función: verifica el usuario y recibe un token con sus datos metidos dentro
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
                                 db: db_dependency):
    print('*********** ROBERTO -login_for_access_token')
    user = authenticate_user(form_data.username, form_data.password, db)
    print('*********** ROBERTO -login_for_access_token-user autenticaado:', user)

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user.')
    # user: usuario exite y la contraseña es valida
    print('*********** ROBERTO -login_for_access_token-antes crear token')
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    print('*********** ROBERTO -login_for_access_token- el token:',token)
    return {'access_token': token, 'token_type': 'bearer'}






