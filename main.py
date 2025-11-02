from fastapi import Depends,FastAPI,HTTPException,status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm, HTTPAuthorizationCredentials, HTTPBearer
from database import session,engine
import database_models
from sqlalchemy.orm import Session
from models import Product,UserCreate,TaskCreate, TaskResponse
from auth import hash_password, verify_password, create_access_token
from pydantic import BaseModel
from auth import SECRET_KEY, ALGORITHM
from jose import jwt, JWTError
from fastapi import Security

# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

class LoginRequest(BaseModel):
    username: str
    password: str

app=FastAPI()

database_models.Base.metadata.create_all(bind=engine)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@app.get("/")
def greet():
    return "Welcome to site"

products=[
    Product(id=1,name="mobile",description="budget friendly",price=999,quantity=10),
    Product(id=2,name="laptop",description="budget friendly",price=9999,quantity=5)
]

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

# ---------- USER REGISTRATION ----------
@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(database_models.User).filter(database_models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    new_user = database_models.User(
        username=user.username,
        password=hash_password(user.password),
        role=user.role if user.role else "user"

    )
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}

# ---------- LOGIN ----------
# @app.post("/login")
# def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
#     db_user = db.query(database_models.User).filter(database_models.User.username == form_data.username).first()
#     if not db_user or not verify_password(form_data.password, db_user.password):
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     access_token = create_access_token({"sub": db_user.username})
#     return {"access_token": access_token, "token_type": "bearer"}

@app.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    db_user = db.query(database_models.User).filter(database_models.User.username == data.username).first()
    if not db_user or not verify_password(data.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}


# ---------- PROTECTED ROUTE ----------
@app.get("/secure-products")
def secure_products(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    # If token is invalid, FastAPI will automatically raise 401
    products = db.query(database_models.Product).all()
    return products

def init_db():
    db=session()
    count = db.query(database_models.Product).count
    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()
init_db()

@app.get("/products")
def get_all_products(token: str = Depends(oauth2_scheme),db:Session = Depends(get_db)):
    # db=session()
    # db.query()
    db_products = db.query(database_models.Product).all()
    return db_products

@app.get("/product/{id}")
def get_product_by_id(id:int,db:Session = Depends(get_db)):
    # for product in products:
    db_products = db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_products:
        return db_products
    return "product not found"

# @app.post("/product")
# def add_product(product:Product,db:Session = Depends(get_db)):
#     # products.append(product)
#     db.add(database_models.Product(**product.model_dump()))
#     db.commit()
#     return product

@app.put("/product/{id}")
def update_product(id:int,product:Product,db:Session = Depends(get_db)):
    # for i in range(len(products)):
    #     if products[i].id==id:
    #         products[i]=product
    #         return "product added successfully"
    db_product = db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
    else:
        return "no product found"

@app.delete("/product/{id}")
def delete_product(id:int,db:Session = Depends(get_db)):
    # for i in range(len(products)):
    #     if products[i].id==id:
    #         del products[i]
    #         return "product deleted"
    db_product = db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:
        return "product not found"



