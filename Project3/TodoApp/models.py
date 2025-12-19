# defino las tablas en ALQUEMY
from database import Base # clase raiz de BDD General
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey


class Users(Base):
    __tablename__ = 'users' # nombre de la tabla
    # defino las Columas de la tabla:
    id = Column(Integer, primary_key=True, index=True) # index: acceso rápido
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String)


class Todos(Base):
    __tablename__ = 'todos' # nombre de la tabla
    # defino las Columas de la tabla:
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    complete = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id")) # FK -> 1 User: N Todo
