from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth import AuthJWT

from database import session, engine
from models import User, Product
from schemas import ProductModel

product_router = APIRouter(
    prefix="/product",
)

session = session(bind=engine)


@product_router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        new_product = Product(
            name=product.name,
            price=product.price
        )
        session.add(new_product)
        session.commit()

        response = {
            "success": True,
            "code": status.HTTP_201_CREATED,
            "message": "Product is created successfully",
            "data": {
                "id": new_product.id,
                "name": new_product.name,
                "price": new_product.price,
            }
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to created products"
        )


@product_router.get("/list")
async def get_products_list(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        products = session.query(Product).all()
        products_list = [{
            "id": product.id,
            "name": product.name,
            "price": product.price
        }
            for product in products
        ]

        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Product list",
            "products_data": products_list
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized"
        )


@product_router.get("/{id}", status_code=status.HTTP_200_OK)
async def get_product_by_id(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        product = session.query(Product).filter(Product.id == id).first()

        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Product is found successfully",
            "data": {
                "id": product.id,
                "name": product.name,
                "price": product.price,
            }
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized!")


@product_router.delete("/delete/{id}", status_code=status.HTTP_200_OK)
async def delete_product_by_id(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:

        product = session.query(Product).filter(Product.id == id).first()

        if product:
            session.delete(product)
            session.commit()
            response = {
                "success": True,
                "code": status.HTTP_200_OK,
                "message": "Product is deleted successfully",
            }
            return jsonable_encoder(response)
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found!")
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized!")


@product_router.put("/update/{id}", status_code=status.HTTP_200_OK)
async def update_product_by_id(id: int, update_data: ProductModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        product = session.query(Product).filter(Product.id == id).first()
        if product:
            for key, value in update_data.dict(exclude_unset=True).items():
                setattr(product, key, value)

            session.commit()
            response = {
                "success": True,
                "code": status.HTTP_200_OK,
                "message": "Product is updated successfully",
                "data": {
                    "id": product.id,
                    "name": product.name,
                    "price": product.price,
                }
            }
            return jsonable_encoder(response)
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found!")
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized!")
