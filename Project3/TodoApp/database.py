# SIEMPRE ES LO MISMO: solo cambia la cadena de conexión
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
# cadena a mi bdd local en mi carpea
# SOLO SQLITE -> SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'
SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:postgres@localhost:5000/fastapicurso'

# creo un 'engine' (el el motor de la BDD) que importaré en main
# una sesión de BDD por cada sesión de cliente -> 'check_same_thread': False}
#  SOLO SQLITE ->engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread': False})
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# que el SGBDD no haga cosas automáticamente -> autocommit=False, autoflush=False, bind=engine
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
