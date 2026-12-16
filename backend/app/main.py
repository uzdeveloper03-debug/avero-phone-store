from fastapi import Depends,FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db import Base,engine,get_db
from app import models  # noqa: F401
from app.schemas import ApplicationDecision,CheckoutIn,InstallmentIn,ProductCreate,ProductOut
from app.services import create_application,create_order,create_product,decide_application,list_products
from app.security import require_admin
settings=get_settings();app=FastAPI(title="AVERO Phone Store API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origin_list,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.on_event("startup")
def dev_schema():
 if settings.app_env=="development":Base.metadata.create_all(bind=engine)
@app.get("/health")
def health():return {"status":"ok","service":"avero-api"}
@app.get("/api/products",response_model=list[ProductOut])
def products(db:Session=Depends(get_db)):return list_products(db)
@app.post("/api/admin/products",response_model=ProductOut,status_code=201)
def admin_product(payload:ProductCreate,db:Session=Depends(get_db),admin:dict=Depends(require_admin)):
 return create_product(db,payload)
@app.post("/api/orders",status_code=201)
def order(payload:CheckoutIn,db:Session=Depends(get_db)):
 o=create_order(db,**payload.model_dump())
 if o is None:raise HTTPException(404,"Variant not found")
 return {"id":o.id,"status":o.status,"payment_status":o.payment_status,"amount_uzs":str(o.amount_uzs)}
@app.post("/api/installment-applications",status_code=201)
def installment(payload:InstallmentIn,db:Session=Depends(get_db)):
 a=create_application(db,**payload.model_dump(exclude={"term_months"}))
 if a is None:raise HTTPException(404,"Variant not found")
 return {"id":a.id,"status":a.status,"term_months":12}
@app.post("/api/admin/installment-applications/{application_id}/decision")
def decision(application_id:int,payload:ApplicationDecision,db:Session=Depends(get_db),admin:dict=Depends(require_admin)):
 if settings.app_env=="production":raise HTTPException(501,"Admin authentication not implemented")
 try:a=decide_application(db,application_id,payload.status,payload.down_payment_uzs,payload.admin_note)
 except ValueError as e:raise HTTPException(422,str(e)) from e
 if a is None:raise HTTPException(404,"Application not found")
 return {"id":a.id,"status":a.status,"down_payment_uzs":str(a.down_payment_uzs) if a.down_payment_uzs else None}
