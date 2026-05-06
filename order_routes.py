from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth import AuthJWT

from database import session, engine
from models import User, Order, Product
from schemas import OrderModel, OrderStatusModel

order_router = APIRouter(
    prefix="/order",
)

session = session(bind=engine)


@order_router.get("/")
async def welcome_page(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")
    return {"message": "Bu Order route sahifasi"}


@order_router.post("/make", status_code=status.HTTP_201_CREATED)
async def make_order(order: OrderModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()
    product = session.query(Product).filter(Product.id == order.product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    new_order = Order(
        quantity=order.quantity,
        product_id=order.product_id,
        order_price=order.quantity * product.price
    )

    new_order.user = user
    session.add(new_order)
    session.commit()

    response = {
        "success": True,
        "code": status.HTTP_201_CREATED,
        "message": "Order created successfully",
        "data": {
            "id": new_order.id,
            "quantity": new_order.quantity,
            "order_statuses": new_order.status,
            "total_price": new_order.quantity * new_order.product.price,
        },
        "product": {
            "id": new_order.product.id,
            "name": new_order.product.name,
            "price": new_order.product.price,
        }
    }

    return jsonable_encoder(response)


@order_router.get("/list")
async def list_all_orders(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        orders = session.query(Order).all()

        response = [{
            "id": order.id,
            "user": {
                "id": order.user.id,
                "username": order.user.username,
                "email": order.user.email},
            "product": {
                "id": order.product.id,
                "name": order.product.name,
                "price": order.product.price,
            },
            "quantity": order.quantity,
            "order_statuses": order.status.value,
            "total_price": order.quantity * order.product.price

        } for order in orders]

        return jsonable_encoder(response)
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to make orders")


@order_router.get("/{id}", status_code=status.HTTP_200_OK)
async def get_order_by_id(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    if user.is_staff:
        order = session.query(Order).filter(Order.id == id).first()

        return jsonable_encoder(order)
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to make orders")


@order_router.get("/user/orders", status_code=status.HTTP_200_OK)
async def get_user_orders(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    current_user = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == current_user).first()

    orders = session.query(Order).filter(Order.user_id == user.id).all()

    if orders:

        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Orders are retrieved successfully",
            "user": {
                "username": user.username,
                "email": user.email
            },
            "order_data": [{
                "order_id": order.id,
                "product": {
                    "id": order.product.id,
                    "name": order.product.name,
                    "price": order.product.price,
                },
                "quantity": order.quantity,
                "order_statuses": order.status.value,
                "total_price": order.quantity * order.product.price

            } for order in orders]}

        return jsonable_encoder(response)

    else:
        raise HTTPException(status_code=status.HTTP_200_OK, detail="Sizda faol buyurtmalar mavjud emas!")


@order_router.get("/user/order/{id}", status_code=status.HTTP_200_OK)
async def get_order_by_id(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    username = Authorize.get_jwt_subject()

    current_user = session.query(User).filter(User.username == username).first()

    order = session.query(Order).filter(Order.id == id, Order.user == current_user).first()

    if order:
        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Orders are retrieved successfully",
            "user": {
                "username": current_user.username,
                "email": current_user.email
            },
            "order_data": {
                "order_id": order.id,
                "product": {
                    "id": order.product.id,
                    "name": order.product.name,
                    "price": order.product.price,
                },
                "quantity": order.quantity,
                "order_statuses": order.status.value,
                "total_price": order.quantity * order.product.price

            }}

        return jsonable_encoder(response)

    else:
        raise HTTPException(status_code=status.HTTP_200_OK, detail="Sizda faol buyurtmalar mavjud emas!")


@order_router.put("/{id}/update", status_code=status.HTTP_200_OK)
async def update_order(id: int, update_data: OrderModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    username = Authorize.get_jwt_subject()

    current_user = session.query(User).filter(User.username == username).first()

    order = session.query(Order).filter(Order.id == id, Order.user == current_user).first()
    if order:
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(order, key, value)

        session.commit()
        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Product is updated successfully",
            "data": {
                "id": order.id,
            }
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kechirasiz Siz boshqa foydalanuvchilar "
                                                                          "buyurtmalarini o'zgartira olmaysiz!")


@order_router.patch("/{id}/update-status/", status_code=status.HTTP_200_OK)
async def update_order_status(id: int, update_data: OrderStatusModel, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    username = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == username).first()

    if user.is_staff:
        order_to_update = session.query(Order).filter(Order.id == id, Order.user == user).first()

        order_to_update.status = update_data.order_statuses

        session.commit()
        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Product is updated successfully",
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kechirasiz Siz boshqa foydalanuvchilar "
                                                                          "buyurtmalarini o'zgartira olmaysiz!")


@order_router.delete("/{id}/delete/", status_code=status.HTTP_200_OK)
async def delete_order(id: int, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Enter valid access token")

    username = Authorize.get_jwt_subject()

    user = session.query(User).filter(User.username == username).first()

    if user.is_staff:
        order = session.query(Order).filter(Order.id == id, Order.user == user).first()

        session.delete(order)
        session.commit()
        response = {
            "success": True,
            "code": status.HTTP_200_OK,
            "message": "Product is deleted successfully",
            "data": {
                "order_id": order.id,
            }
        }
        return jsonable_encoder(response)
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kechirasiz Siz boshqa foydalanuvchilar "
                                                                          "buyurtmalarini o'zgartira olmaysiz!")
