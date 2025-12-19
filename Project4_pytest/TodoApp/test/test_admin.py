from .utils import *
from ..routers.admin import get_db, get_current_user # sobreescribo los que hay en admin.py SEGURO
from fastapi import status
from ..models import Todos

#sobreescribo las get_db de admin.py SEGURO
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_admin_read_all_authenticated(test_todo):
    # sólo existe el text hardcoded
    # si cambio el user harcoded a 'nonadmin' veo que no funciona pq no puede estas rutas solo la ejecuta el admin
    response = client.get("/admin/todo") # get todos los todos no solos los del usuario activo
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{'complete': False, 'title': 'Learn to code!',
                                'description': 'Need to learn everyday!', 'id': 1,
                                'priority': 5, 'owner_id': 1}]

def test_admin_delete_todo(test_todo):
    response = client.delete("/admin/todo/1")
    assert response.status_code == 204 #código del DELETE
    # compruebo que ese registro ya no existe
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None

def test_admin_delete_todo_not_found(): #test adrede para que falle el delete
    response = client.delete("/admin/todo/9999")
    assert response.status_code == 404
    assert response.json() == {'detail': 'Todo not found.'}










