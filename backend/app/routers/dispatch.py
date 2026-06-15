from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import DispatchOrder, Vehicle, Driver
from app.schemas.schemas import DispatchOrderOut, DispatchOrderCreate, DispatchAssign, DispatchStart, DispatchComplete
from app.routers.auth import get_current_user, require_role

router = APIRouter()

def gen_order_no(db: Session) -> str:
    now = datetime.now()
    count = db.query(DispatchOrder).filter(DispatchOrder.created_at >= now.replace(hour=0, minute=0, second=0)).count()
    return f"CC{now.strftime('%Y%m%d')}{str(count + 1).zfill(4)}"

@router.get("", response_model=List[DispatchOrderOut])
def list_dispatch(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(DispatchOrder).order_by(DispatchOrder.created_at.desc())
    if status: q = q.filter(DispatchOrder.status == status)
    return q.all()

@router.post("", response_model=DispatchOrderOut)
def create_dispatch(data: DispatchOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = DispatchOrder(order_no=gen_order_no(db), **data.dict())
    db.add(order); db.commit(); db.refresh(order); return order

@router.post("/{oid}/assign")
def assign_dispatch(oid: int, data: DispatchAssign, db: Session = Depends(get_db), _: DispatchOrder = require_role("admin", "dispatcher")):
    order = db.query(DispatchOrder).filter(DispatchOrder.id == oid).first()
    if not order: raise HTTPException(status_code=404, detail="调度单不存在")
    if order.status != "pending": raise HTTPException(status_code=400, detail="只能对待派车单进行派车")
    vehicle = db.query(Vehicle).filter(Vehicle.id == data.vehicle_id).first()
    if not vehicle or vehicle.status != "available": raise HTTPException(status_code=400, detail="车辆不可用")
    order.vehicle_id = data.vehicle_id
    order.driver_id = data.driver_id
    order.status = "assigned"
    vehicle.status = "on_duty"
    db.commit(); return {"message": "派车成功"}

@router.post("/{oid}/start")
def start_dispatch(oid: int, data: DispatchStart, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(DispatchOrder).filter(DispatchOrder.id == oid).first()
    if not order: raise HTTPException(status_code=404, detail="调度单不存在")
    if order.status != "assigned": raise HTTPException(status_code=400, detail="未派车")
    order.status = "in_progress"
    order.actual_start = datetime.now()
    order.start_mileage = data.start_mileage
    db.commit(); return {"message": "出车成功"}

@router.post("/{oid}/complete")
def complete_dispatch(oid: int, data: DispatchComplete, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(DispatchOrder).filter(DispatchOrder.id == oid).first()
    if not order: raise HTTPException(status_code=404, detail="调度单不存在")
    if order.status != "in_progress": raise HTTPException(status_code=400, detail="未出车")
    order.status = "completed"
    order.actual_end = datetime.now()
    order.end_mileage = data.end_mileage
    order.fuel_cost = data.fuel_cost
    order.toll_cost = data.toll_cost
    order.parking_cost = data.parking_cost
    if order.vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == order.vehicle_id).first()
        if vehicle:
            vehicle.status = "available"
            vehicle.current_mileage = data.end_mileage
    db.commit(); return {"message": "还车成功"}
