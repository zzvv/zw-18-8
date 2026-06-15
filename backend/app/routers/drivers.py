from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Driver
from app.schemas.schemas import DriverOut, DriverCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[DriverOut])
def list_drivers(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(Driver).filter(Driver.is_active == True).all()

@router.post("", response_model=DriverOut)
def create_driver(data: DriverCreate, db: Session = Depends(get_db), _: Driver = require_role("admin", "dispatcher")):
    if data.license_no and db.query(Driver).filter(Driver.license_no == data.license_no).first():
        raise HTTPException(status_code=400, detail="驾驶证号已存在")
    d = Driver(**data.dict()); db.add(d); db.commit(); db.refresh(d); return d

@router.put("/{did}", response_model=DriverOut)
def update_driver(did: int, data: DriverCreate, db: Session = Depends(get_db), _: Driver = require_role("admin", "dispatcher")):
    d = db.query(Driver).filter(Driver.id == did).first()
    if not d: raise HTTPException(status_code=404, detail="司机不存在")
    for k, val in data.dict().items(): setattr(d, k, val)
    db.commit(); db.refresh(d); return d

@router.delete("/{did}")
def delete_driver(did: int, db: Session = Depends(get_db), _: Driver = require_role("admin")):
    d = db.query(Driver).filter(Driver.id == did).first()
    if not d: raise HTTPException(status_code=404, detail="司机不存在")
    d.is_active = False; db.commit()
    return {"message": "司机已禁用"}
