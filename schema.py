from pydantic import BaseModel
class Register(BaseModel):
    name: str

class ProductRegister(BaseModel):
    pname: str
    price: int

class ProductUpdate(BaseModel):
    pname: str
    price: int

class OrderProduct(BaseModel):
    customer_id: int
    product_id: int
    quantity: int

class PaymentSchema(BaseModel):
    order_id: int
    payment_method: str