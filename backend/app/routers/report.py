import io
import csv
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Vehicle, Driver, DispatchOrder, Expense, MaintenanceRecord
from app.routers.auth import get_current_user
from app.core.security import decode_token

router = APIRouter()


def _build_report(db: Session, start_date: Optional[str], end_date: Optional[str],
                  vehicle_id: Optional[int], driver_id: Optional[int],
                  department: Optional[str]):
    sd = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    ed = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    if ed:
        ed = ed.replace(hour=23, minute=59, second=59)

    dispatch_q = db.query(DispatchOrder).filter(DispatchOrder.status == "completed")
    if sd:
        dispatch_q = dispatch_q.filter(DispatchOrder.actual_end >= sd)
    if ed:
        dispatch_q = dispatch_q.filter(DispatchOrder.actual_end <= ed)
    if vehicle_id:
        dispatch_q = dispatch_q.filter(DispatchOrder.vehicle_id == vehicle_id)
    if driver_id:
        dispatch_q = dispatch_q.filter(DispatchOrder.driver_id == driver_id)
    if department:
        dispatch_q = dispatch_q.filter(DispatchOrder.applicant_dept == department)
    dispatches = dispatch_q.all()

    expense_q = db.query(Expense)
    if sd:
        expense_q = expense_q.filter(Expense.date >= sd)
    if ed:
        expense_q = expense_q.filter(Expense.date <= ed)
    if vehicle_id:
        expense_q = expense_q.filter(Expense.vehicle_id == vehicle_id)
    expenses = expense_q.all()

    maint_q = db.query(MaintenanceRecord)
    if sd:
        maint_q = maint_q.filter(MaintenanceRecord.actual_date >= sd)
    if ed:
        maint_q = maint_q.filter(MaintenanceRecord.actual_date <= ed)
    if vehicle_id:
        maint_q = maint_q.filter(MaintenanceRecord.vehicle_id == vehicle_id)
    maint_q = maint_q.filter(MaintenanceRecord.status == "completed")
    maintenance_records = maint_q.all()

    vehicle_ids_in_scope = set()
    for d in dispatches:
        if d.vehicle_id:
            vehicle_ids_in_scope.add(d.vehicle_id)
    for e in expenses:
        vehicle_ids_in_scope.add(e.vehicle_id)
    for m in maintenance_records:
        vehicle_ids_in_scope.add(m.vehicle_id)

    if vehicle_id:
        vehicle_ids_in_scope = {vehicle_id}

    vehicles_map = {}
    if vehicle_ids_in_scope:
        for v in db.query(Vehicle).filter(Vehicle.id.in_(vehicle_ids_in_scope)).all():
            vehicles_map[v.id] = v

    drivers_map = {}
    all_drivers = db.query(Driver).all()
    for d in all_drivers:
        drivers_map[d.id] = d

    departments = set()
    for d in dispatches:
        if d.applicant_dept:
            departments.add(d.applicant_dept)

    vehicle_stats = {}
    for vid in vehicle_ids_in_scope:
        v = vehicles_map.get(vid)
        if not v:
            continue
        v_dispatches = [d for d in dispatches if d.vehicle_id == vid]
        mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in v_dispatches)
        dispatch_fuel = sum(float(d.fuel_cost or 0) for d in v_dispatches)
        dispatch_toll = sum(float(d.toll_cost or 0) for d in v_dispatches)
        dispatch_parking = sum(float(d.parking_cost or 0) for d in v_dispatches)

        v_expenses = [e for e in expenses if e.vehicle_id == vid]
        fuel_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "fuel")
        repair_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "repair")
        toll_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "toll")
        parking_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "parking")
        insurance_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "insurance")
        other_expense = sum(float(e.amount or 0) for e in v_expenses if e.expense_type == "other")
        total_expense = sum(float(e.amount or 0) for e in v_expenses)

        v_maint = [m for m in maintenance_records if m.vehicle_id == vid]
        maint_cost = sum(float(m.cost or 0) for m in v_maint)
        maint_count = len(v_maint)

        total_fuel = fuel_expense + dispatch_fuel
        total_toll = toll_expense + dispatch_toll
        total_parking = parking_expense + dispatch_parking
        total_cost = total_expense + dispatch_fuel + dispatch_toll + dispatch_parking + maint_cost - fuel_expense - toll_expense - parking_expense

        assigned_drivers = set()
        assigned_depts = set()
        for d in v_dispatches:
            if d.driver_id:
                assigned_drivers.add(d.driver_id)
            if d.applicant_dept:
                assigned_depts.add(d.applicant_dept)

        driver_names = [drivers_map[did].name for did in assigned_drivers if did in drivers_map]
        dept_names = list(assigned_depts)

        vehicle_stats[vid] = {
            "vehicle_id": vid,
            "plate_no": v.plate_no,
            "brand": v.brand,
            "model": v.model,
            "fuel_type": v.fuel_type,
            "current_mileage": v.current_mileage,
            "dispatch_count": len(v_dispatches),
            "total_mileage": mileage,
            "fuel_cost": round(total_fuel, 2),
            "toll_cost": round(total_toll, 2),
            "parking_cost": round(total_parking, 2),
            "repair_expense": round(repair_expense, 2),
            "insurance_expense": round(insurance_expense, 2),
            "other_expense": round(other_expense, 2),
            "maintenance_cost": round(maint_cost, 2),
            "maintenance_count": maint_count,
            "total_cost": round(total_cost, 2),
            "drivers": driver_names,
            "departments": dept_names,
        }

    driver_stats = {}
    driver_ids_in_scope = set()
    for d in dispatches:
        if d.driver_id:
            driver_ids_in_scope.add(d.driver_id)
    if driver_id:
        driver_ids_in_scope = {driver_id}

    for did in driver_ids_in_scope:
        dr = drivers_map.get(did)
        if not dr:
            continue
        d_dispatches = [d for d in dispatches if d.driver_id == did]
        mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in d_dispatches)
        d_fuel = sum(float(d.fuel_cost or 0) for d in d_dispatches)
        d_toll = sum(float(d.toll_cost or 0) for d in d_dispatches)
        d_parking = sum(float(d.parking_cost or 0) for d in d_dispatches)
        driven_vehicles = set()
        for dd in d_dispatches:
            if dd.vehicle_id:
                driven_vehicles.add(dd.vehicle_id)
        vehicle_names = [vehicles_map[vid].plate_no for vid in driven_vehicles if vid in vehicles_map]
        driver_stats[did] = {
            "driver_id": did,
            "name": dr.name,
            "phone": dr.phone,
            "dispatch_count": len(d_dispatches),
            "total_mileage": mileage,
            "fuel_cost": round(d_fuel, 2),
            "toll_cost": round(d_toll, 2),
            "parking_cost": round(d_parking, 2),
            "total_cost": round(d_fuel + d_toll + d_parking, 2),
            "vehicles": vehicle_names,
        }

    dept_stats = {}
    for dept in departments:
        if department and dept != department:
            continue
        dept_dispatches = [d for d in dispatches if d.applicant_dept == dept]
        mileage = sum((d.end_mileage or 0) - (d.start_mileage or 0) for d in dept_dispatches)
        d_fuel = sum(float(d.fuel_cost or 0) for d in dept_dispatches)
        d_toll = sum(float(d.toll_cost or 0) for d in dept_dispatches)
        d_parking = sum(float(d.parking_cost or 0) for d in dept_dispatches)
        dept_stats[dept] = {
            "department": dept,
            "dispatch_count": len(dept_dispatches),
            "total_mileage": mileage,
            "fuel_cost": round(d_fuel, 2),
            "toll_cost": round(d_toll, 2),
            "parking_cost": round(d_parking, 2),
            "total_cost": round(d_fuel + d_toll + d_parking, 2),
        }

    all_vehicles = [{"id": v.id, "plate_no": v.plate_no} for v in db.query(Vehicle).filter(Vehicle.is_active == True).all()]
    all_drivers_list = [{"id": d.id, "name": d.name} for d in db.query(Driver).filter(Driver.is_active == True).all()]
    all_departments = sorted(departments)

    summary = {
        "total_vehicles": len(vehicle_stats),
        "total_dispatches": len(dispatches),
        "total_mileage": sum(v["total_mileage"] for v in vehicle_stats.values()),
        "total_fuel_cost": round(sum(v["fuel_cost"] for v in vehicle_stats.values()), 2),
        "total_maintenance_cost": round(sum(v["maintenance_cost"] for v in vehicle_stats.values()), 2),
        "total_cost": round(sum(v["total_cost"] for v in vehicle_stats.values()), 2),
    }

    return {
        "summary": summary,
        "vehicle_stats": list(vehicle_stats.values()),
        "driver_stats": list(driver_stats.values()),
        "department_stats": list(dept_stats.values()),
        "filters": {
            "vehicles": all_vehicles,
            "drivers": all_drivers_list,
            "departments": all_departments,
        },
    }


@router.get("/vehicle-operations")
def get_vehicle_operations_report(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    vehicle_id: Optional[int] = Query(None, description="车辆ID"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    department: Optional[str] = Query(None, description="部门"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return _build_report(db, start_date, end_date, vehicle_id, driver_id, department)


@router.get("/vehicle-operations/export")
def export_vehicle_operations_report(
    request: Request,
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    vehicle_id: Optional[int] = Query(None, description="车辆ID"),
    driver_id: Optional[int] = Query(None, description="司机ID"),
    department: Optional[str] = Query(None, description="部门"),
    token: Optional[str] = Query(None, description="认证Token"),
    db: Session = Depends(get_db),
):
    from fastapi import HTTPException
    from app.models.models import User
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        actual_token = auth_header[7:]
    elif token:
        actual_token = token
    else:
        raise HTTPException(status_code=401, detail="未提供认证凭据")
    payload = decode_token(actual_token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭据")
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id), User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在或已被禁用")
    data = _build_report(db, start_date, end_date, vehicle_id, driver_id, department)

    output = io.StringIO()
    writer = csv.writer(output)

    header = [
        "\ufeff车牌号", "品牌", "型号", "燃料类型",
        "调度次数", "总里程(km)", "油费(元)", "过路费(元)", "停车费(元)",
        "维修费(元)", "保险费(元)", "其他费用(元)", "维保费用(元)", "维保次数",
        "总费用(元)", "关联司机", "关联部门",
    ]
    writer.writerow(header)

    for row in data["vehicle_stats"]:
        writer.writerow([
            row["plate_no"],
            row["brand"] or "",
            row["model"] or "",
            row["fuel_type"],
            row["dispatch_count"],
            row["total_mileage"],
            row["fuel_cost"],
            row["toll_cost"],
            row["parking_cost"],
            row["repair_expense"],
            row["insurance_expense"],
            row["other_expense"],
            row["maintenance_cost"],
            row["maintenance_count"],
            row["total_cost"],
            "、".join(row["drivers"]),
            "、".join(row["departments"]),
        ])

    date_range = ""
    if start_date:
        date_range += f"_{start_date}"
    if end_date:
        date_range += f"_至{end_date}"

    filename = f"车辆运营报表{date_range}.csv"
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
