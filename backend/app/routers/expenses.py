from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Expense
from app.schemas.schemas import ExpenseOut, ExpenseCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[ExpenseOut])
def list_expenses(vehicle_id: Optional[int] = None, expense_type: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Expense).order_by(Expense.date.desc())
    if vehicle_id: q = q.filter(Expense.vehicle_id == vehicle_id)
    if expense_type: q = q.filter(Expense.expense_type == expense_type)
    return q.all()

@router.post("", response_model=ExpenseOut)
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    e = Expense(**data.dict()); db.add(e); db.commit(); db.refresh(e); return e
