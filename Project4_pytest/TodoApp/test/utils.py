from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ..database import Base
from ..main import app
from fastapi.testclient import TestClient
import pytest
from ..models import Todos, Users
from ..routers.auth import bcrypt_context

SQLALCHEMY_DATABASE_URL = "sqlite:///./testdb.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass = StaticPool, #usa StaticPool para los test
)

# Sesion para testdb.db
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal() # la Sesion de testdb.db
    try: yield db
    finally:db.close()

# uso un `User hardcoded ADMIN` que puede realizar todas las operaciones de Test
# así evito que tenga que crear un usuario, logearse (autenticarse)
def override_get_current_user():
    return {'username': 'codingwithrobytest', 'id': 1, 'user_role': 'admin'}

client = TestClient(app)
@pytest.fixture
def test_todo(): # el todo harcoded que usaré en los test
    todo = Todos(
        title="Learn to code!",
        description="Need to learn everyday!",
        priority=5,
        complete=False,
        owner_id=1, # he creado es User 1 harcoded para los test y el FK no falla
    )
    db = TestingSessionLocal() # creo una sesión solo para guardar el todo harcoded en la tabla Todo
    db.add(todo) # guardo el todo harcoded
    db.commit()
    yield todo # como un return pero se queda esperando aquí: devuelvo el todo y espero a que termine la petición a testdb.db
    with engine.connect() as connection: # tras ejecutar la petición, borro los registros de todo
        connection.execute(text("DELETE FROM todos;")) # uso de SQL a pelo dentro de Alchemy
        connection.commit()

@pytest.fixture
def test_user():# el user harcoded que usaré en los test
    user = Users(
        username="codingwithrobytest",
        email="codingwithrobytest@email.com",
        first_name="Eric",
        last_name="Roby",
        hashed_password=bcrypt_context.hash("testpassword"), # lo hascodo antes de guardarlo
        role="admin",
        phone_number="(111)-111-1111"
    )
    db = TestingSessionLocal() # creo una sesión solo para guardar el user harcoded en la tabla User
    db.add(user) # guardo el user harcoded
    db.commit()
    yield user # como un return pero se queda esperando aquí: devuelvo el USER y espero a que termine la petición a testdb.db
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()




