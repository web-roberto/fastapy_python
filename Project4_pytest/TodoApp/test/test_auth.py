from .utils import *
# sobreescribo los que hay en auth.py SEGURO
from ..routers.auth import get_db, authenticate_user, create_access_token, SECRET_KEY, ALGORITHM, get_current_user
from jose import jwt
from datetime import timedelta
import pytest
from fastapi import HTTPException

# no sobreescribo un usuario ya conectado pq es lo que estoy testeando aquí.
app.dependency_overrides[get_db] = override_get_db

def test_authenticate_user(test_user): #test_user -> creo usuario de test en la BD
    db = TestingSessionLocal() # en BDD de test
    # A 1)  usuario correcto y password correcto
    authenticated_user = authenticate_user(test_user.username, 'testpassword', db)
    assert authenticated_user is not None
    assert authenticated_user.username == test_user.username # existe este usuario en la BDD test
    # A 2) usuario incorrecto y password correcto
    non_existent_user = authenticate_user('WrongUserName', 'testpassword', db)
    assert non_existent_user is False # un user erróneo
    # A 3)  usuario correcto y password incorrecto
    wrong_password_user = authenticate_user(test_user.username, 'wrongpassword', db)
    assert wrong_password_user is False

def test_create_access_token(): # testeo la creación del token
    username = 'testuser'
    user_id = 1
    role = 'user'
    expires_delta = timedelta(days=1)
    # creo el token, lo decodifico y algnso campos deben coincidir segun unos datos harcoded
    token = create_access_token(username, user_id, role, expires_delta)
    decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM],
                               options={'verify_signature': False}) # pq es FALSE ?
    assert decoded_token['sub'] == username
    assert decoded_token['id'] == user_id
    assert decoded_token['role'] == role

# el decorador es pq pytest no admite async
@pytest.mark.asyncio # habría un test 'skip' (que no ha ejecutado) y no 'pass'
async def test_get_current_user_valid_token(): # es async pq get_current_user es await
    # testeo authenticated_user y create_access_token
    # creo unos datoa harcoded que meto en el token y se lo paso a get_current_user los
    # extrae y deben coincidir
    encode = {'sub': 'testuser', 'id': 1, 'role': 'admin'} # para meter en el token
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    user = await get_current_user(token=token) # extrae datos del token
    # lo datos metidos para crear el token y los extraídos deben coincidir
    assert user == {'username': 'testuser', 'id': 1, 'user_role': 'admin'}

@pytest.mark.asyncio # hay un await dentro del código
async def test_get_current_user_missing_payload(): #simulo un error en el token
    encode = {'role': 'user'} # parte de la información no la meto en el token (como si se perdiera)
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM) # creo un token erróneo

    with pytest.raises(HTTPException) as excinfo: #lanzo una excepción de fastapi
        # lanza una excepción con este token erróneo pq no se puede validar el usuario
        await get_current_user(token=token)
    # si pytest lanza una excepción HTTPExcepción, veo que el erro es 401
    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == 'Could not validate user.'







