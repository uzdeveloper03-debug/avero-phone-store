from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Customer,InstallmentApplication,Order,Product,ProductVariant
def list_products(db:Session): return db.scalars(select(Product).where(Product.is_active.is_(True))).all()
def create_product(db:Session,payload):
 p=Product(brand=payload.brand,model=payload.model,description=payload.description,condition=payload.condition,image_url=payload.image_url);p.variants=[ProductVariant(**v.model_dump()) for v in payload.variants];db.add(p);db.commit();db.refresh(p);return p
def customer_for(db,name,phone,address):
 c=db.scalar(select(Customer).where(Customer.phone==phone))
 if c is None:c=Customer(name=name,phone=phone,address=address);db.add(c);db.flush()
 else:c.name=name;c.address=address
 return c
def create_order(db,variant_id,name,phone,address):
 v=db.get(ProductVariant,variant_id)
 if v is None:return None
 c=customer_for(db,name,phone,address);o=Order(customer_id=c.id,variant_id=v.id,amount_uzs=v.price_uzs);db.add(o);db.commit();db.refresh(o);return o
def create_application(db,variant_id,name,phone,address):
 if db.get(ProductVariant,variant_id) is None:return None
 c=customer_for(db,name,phone,address);a=InstallmentApplication(customer_id=c.id,variant_id=variant_id);db.add(a);db.commit();db.refresh(a);return a
def decide_application(db,application_id,status,down_payment,note):
 a=db.get(InstallmentApplication,application_id)
 if a is None:return None
 if status=="approved" and (down_payment is None or down_payment<=0):raise ValueError("Approval requires positive down payment")
 a.status=status;a.down_payment_uzs=down_payment if status=="approved" else None;a.admin_note=note;db.commit();db.refresh(a);return a
