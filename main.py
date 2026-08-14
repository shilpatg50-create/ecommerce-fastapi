from fastapi import FastAPI, HTTPException, Depends

from database import get_db
from tables import Customer, Product, Order, Payment
from schema import *

app = FastAPI()


@app.post("/Addcustomer")
def add_customer(data: Register, db=Depends(get_db)):
    rec = db.query(Customer).filter(Customer.name == data.name).first()

    if rec:
        raise HTTPException(status_code=400, detail="Customer already exists")

    new_customer = Customer(name=data.name)

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


@app.post("/Addproduct")
def add_product(data: ProductRegister, db=Depends(get_db)):

    rec = db.query(Product).filter(Product.pname == data.pname).first()

    if rec:
        raise HTTPException(status_code=400, detail="Product already exists")

    new_product = Product(
        pname=data.pname,
        price=data.price
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


@app.post("/buy")
def buy_product(
        custid: int,
        prodid: int,
        quantity: int,
        db=Depends(get_db)
):

    customer = db.query(Customer).filter(Customer.id == custid).first()

    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    product = db.query(Product).filter(Product.id == prodid).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    order = Order(
        customer_id=custid,
        product_id=prodid,
        quantity=quantity
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return {"message": "Order placed successfully"}


@app.get("/display")
def display(custid: int, db=Depends(get_db)):

    rec = db.query(Customer).filter(Customer.id == custid).first()

    if rec is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    products = []

    grand_total = 0

    for i in rec.orders:

        subtotal = i.product.price * i.quantity

        grand_total += subtotal

        products.append({

            "Product": i.product.pname,

            "Price": i.product.price,

            "Quantity": i.quantity,

            "Subtotal": subtotal

        })

    return {

        "Customer": rec.name,

        "Products": products,

        "Grand Total": grand_total

    }

@app.get("/search")
def search(name: str, db=Depends(get_db)):

    rec = db.query(Product).filter(Product.pname.contains(name)).all()

    if len(rec) == 0:
        raise HTTPException(status_code=404, detail="Product not found")

    return rec

@app.put("/updateproduct/{prodid}")
def update_product(prodid: int, data: ProductUpdate, db=Depends(get_db)):

    rec = db.query(Product).filter(Product.id == prodid).first()

    if rec is None:
        raise HTTPException(status_code=404, detail="Product not found")

    rec.pname = data.pname
    rec.price = data.price

    db.commit()
    db.refresh(rec)

    return rec

@app.put("/updatecustomer/{custid}")
def update_customer(custid: int, data: Register, db=Depends(get_db)):

    rec = db.query(Customer).filter(Customer.id == custid).first()

    if rec is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    rec.name = data.name

    db.commit()
    db.refresh(rec)

    return rec

@app.delete("/deleteproduct/{prodid}")
def delete_product(prodid: int, db=Depends(get_db)):

    rec = db.query(Product).filter(Product.id == prodid).first()

    if rec is None:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(rec)
    db.commit()

    return {"message": "Product deleted successfully"}

@app.delete("/deletecustomer/{custid}")
def delete_customer(custid: int, db=Depends(get_db)):

    rec = db.query(Customer).filter(Customer.id == custid).first()

    if rec is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    db.delete(rec)
    db.commit()

    return {"message": "Customer deleted successfully"}

@app.post("/payment")
def make_payment(data: PaymentSchema, db=Depends(get_db)):

    order = db.query(Order).filter(Order.id == data.order_id).first()

    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    existing = db.query(Payment).filter(
        Payment.order_id == data.order_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Payment already completed")

    amount = order.product.price * order.quantity

    payment = Payment(
        order_id=order.id,
        amount=amount,
        payment_method=data.payment_method,
        status="SUCCESS"
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment

@app.get("/payment/{order_id}")
def get_payment(order_id: int, db=Depends(get_db)):

    payment = db.query(Payment).filter(
        Payment.order_id == order_id
    ).first()

    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment