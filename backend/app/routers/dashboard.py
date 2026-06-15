from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import func
from app.core.database import get_db
from app.models.models import Vehicle, Driver, DispatchOrder, Expense, MaintenanceRecord
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_vehicles = db.query(Vehicle).filter(Vehicle.is_active == True).count()
    available = db.query(Vehicle).filter(Vehicle.status == "available", Vehicle.is_active == True).count()
    on_duty = db.query(Vehicle).filter(Vehicle.status == "on_duty", Vehicle.is_active == True).count()
    in_repair = db.query(Vehicle).filter(Vehicle.status == "in_repair", Vehicle.is_active == True).count()
    total_drivers = db.query(Driver).filter(Driver.is_active == True).count()
    pending = db.query(DispatchOrder).filter(DispatchOrder.status == "pending").count()
    today = datetime.now().replace(hour=0, minute=0, second=0)
    completed_today = db.query(DispatchOrder).filter(DispatchOrder.status == "completed", DispatchOrder.actual_end >= today).count()
    month_start = today.replace(day=1)
    expenses_month = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(Expense.date >= month_start).scalar()

    # Mileage trend (last 7 days)
    mileage_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_end = day + timedelta(days=1)
        orders = db.query(DispatchOrder).filter(
            DispatchOrder.status == "completed",
            DispatchOrder.actual_end >= day,
            DispatchOrder.actual_end < day_end
        ).all()
        total = sum((o.end_mileage or 0) - (o.start_mileage or 0) for o in orders)
        mileage_trend.append({"date": day.strftime("%m-%d"), "mileage": total})

    # Expense trend (last 6 months)
    expense_trend = []
    for i in range(5, -1, -1):
        m_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        m_end = m_start + timedelta(days=32)
        amt = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(Expense.date >= m_start, Expense.date < m_end).scalar()
        expense_trend.append({"month": m_start.strftime("%Y-%m"), "amount": float(amt or 0)})

    # Upcoming maintenance (7 days)
    warn_date = today + timedelta(days=7)
    upcoming = db.query(MaintenanceRecord).filter(
        MaintenanceRecord.scheduled_date <= warn_date,
        MaintenanceRecord.scheduled_date >= today,
        MaintenanceRecord.status == "scheduled"
    ).order_by(MaintenanceRecord.scheduled_date.asc()).limit(5).all()

    recent_dispatches = db.query(DispatchOrder).order_by(DispatchOrder.created_at.desc()).limit(5).all()

    return {
        "stats": {
            "total_vehicles": total_vehicles,
            "available_vehicles": available,
            "on_duty_vehicles": on_duty,
            "in_repair_vehicles": in_repair,
            "total_drivers": total_drivers,
            "pending_dispatches": pending,
            "completed_dispatches_today": completed_today,
            "total_expenses_this_month": float(expenses_month or 0),
        },
        "mileage_trend": mileage_trend,
        "expense_trend": expense_trend,
        "upcoming_maintenance": [
            {"vehicle": rec.vehicle, "maintenance_type": rec.maintenance_type, "scheduled_date": rec.scheduled_date, "days_until": max(0, (rec.scheduled_date - datetime.now()).days)}
            for rec in upcoming if rec.scheduled_date
        ],
        "recent_dispatches": recent_dispatches,
    }
