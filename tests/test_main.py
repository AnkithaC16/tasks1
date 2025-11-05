import pytest
from fastapi.testclient import TestClient
from main import app,get_db
from database import session
import database_models
from database_models import Product


client=TestClient(app)

#fixture
@pytest.fixture(scope="module")
def db():
    db=session()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(scope="module")
def test_user():
    payload={
        "username":"ankii",
        "password":"ankii123"
    }

    response = client.post("/register",json=payload)
    if response.status_code not in [200,400]:
        raise AssertionError(f"unexcepted status code:{response.status_code}")
    return payload


@pytest.fixture(scope="module")
def token(test_user):
    response=client.post("/login",json={"username":test_user["username"],"password":test_user["password"]})
    assert response.status_code==200
    token=response.json()["access_token"]
    return token

@pytest.fixture(autouse=True)
def clean_db(db):
    db.query(Product).delete()
    db.commit()

def test_register_new_user():
    response=client.post("/register",json={
    "username":"aaa",
    "password":"123aaa"
    })
    assert response.status_code in [200,400]


def test_login_success(test_user):
    response=client.post("/login",json={
        "username":test_user["username"],
        "password":test_user["password"
    ]})
    assert response.status_code==200

def test_login_invalid():
    response=client.post("/login",json={
        "username":"invalid username",
        "password":"wrong password"
    })
    assert response.status_code==401

def test_get_secure_product():
    # headers = {"Authorization":f"bearer {token}"}
    response=client.get("/secure-products",headers={"Authorization":"bearer token"})
    assert response.status_code==200

def test_products():
    response=client.get("/products",headers={"Authorization":"bearer token"})
    assert response.status_code==200


def test_product_id(db):
    # new_product=Product(name="test_item",description="sample",price=10,quantity=1)
    new_product = Product(name="test_item", description="sample", price=10, quantity=1)
    db_product = new_product


    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    result = db.query(Product).filter_by(name="test_item").first()
    assert result is not None
    assert result.name == "test_item"

