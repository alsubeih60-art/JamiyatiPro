from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
import models, schemas
from auth import get_current_user  # للتحقق من JWT

router = APIRouter(
    prefix="/cycles",
    tags=["Cycles"]
)

# ===============================
# 1️⃣ إنشاء جمعية جديدة (Admin فقط)
# ===============================
@router.post("/", response_model=schemas.Cycle)
def create_cycle(
    data: schemas.CycleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    cycle = models.Cycle(
        name=data.name,
        amount=data.amount,
        duration=data.duration
    )
    db.add(cycle)
    db.commit()
    db.refresh(cycle)
    return cycle

# ===============================
# 2️⃣ الانضمام لجمعية موجودة
# ===============================
@router.post("/{cycle_id}/join")
def join_cycle(
    cycle_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cycle = db.query(models.Cycle).filter_by(id=cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found")

    existing = db.query(models.CycleMember).filter_by(user_id=current_user.id, cycle_id=cycle_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already joined")

    count = db.query(models.CycleMember).filter_by(cycle_id=cycle_id).count()
    member = models.CycleMember(
        user_id=current_user.id,
        cycle_id=cycle_id,
        position=count + 1
    )
    db.add(member)
    db.commit()
    return {"msg": f"{current_user.name} joined the cycle"}

# ===============================
# 3️⃣ معرفة من يستلم الآن
# ===============================
@router.get("/{cycle_id}/current_receiver")
def get_receiver(cycle_id: int, db: Session = Depends(get_db)):
    cycle = db.query(models.Cycle).filter_by(id=cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found")

    member = db.query(models.CycleMember).filter_by(
        cycle_id=cycle_id,
        position=cycle.current_month
    ).first()

    return {
        "month": cycle.current_month,
        "receiver_user_id": member.user_id if member else None
    }

# ===============================
# 4️⃣ الدفع
# ===============================
@router.post("/{cycle_id}/pay")
def pay(
    cycle_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cycle = db.query(models.Cycle).filter_by(id=cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found")

    member = db.query(models.CycleMember).filter_by(user_id=current_user.id, cycle_id=cycle_id).first()
    if not member:
        raise HTTPException(status_code=403, detail="You are not a member of this cycle")

    existing_payment = db.query(models.Payment).filter_by(
        user_id=current_user.id,
        cycle_id=cycle_id,
        month=cycle.current_month
    ).first()
    if existing_payment and existing_payment.paid:
        raise HTTPException(status_code=400, detail="Already paid for this month")

    if not existing_payment:
        payment = models.Payment(
            user_id=current_user.id,
            cycle_id=cycle_id,
            month=cycle.current_month,
            paid=True
        )
        db.add(payment)
    else:
        existing_payment.paid = True

    db.commit()
    return {"msg": f"{current_user.name} paid for month {cycle.current_month}"}

# ===============================
# 5️⃣ حالة الدفع لكل الأعضاء
# ===============================
@router.get("/{cycle_id}/payment_status")
def payment_status(cycle_id: int, db: Session = Depends(get_db)):
    members = db.query(models.CycleMember).filter_by(cycle_id=cycle_id).all()
    status_list = []
    for member in members:
        payment = db.query(models.Payment).filter_by(
            user_id=member.user_id,
            cycle_id=cycle_id,
            month=models.Cycle.current_month
        ).first()
        status_list.append({
            "user_id": member.user_id,
            "paid": payment.paid if payment else False
        })
    return status_list

# ===============================
# 6️⃣ التحقق من دفع الجميع
# ===============================
def all_paid(cycle_id: int, db: Session):
    cycle = db.query(models.Cycle).filter_by(id=cycle_id).first()
    if not cycle:
        return False

    members_count = db.query(models.CycleMember).filter_by(cycle_id=cycle_id).count()
    payments_count = db.query(models.Payment).filter_by(
        cycle_id=cycle_id,
        month=cycle.current_month,
        paid=True
    ).count()
    return members_count == payments_count

# ===============================
# 7️⃣ الانتقال للشهر التالي
# ===============================
@router.post("/{cycle_id}/next")
def next_month(
    cycle_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cycle = db.query(models.Cycle).filter_by(id=cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found")

    if not all_paid(cycle_id, db):
        raise HTTPException(status_code=400, detail="Not all members have paid")

    if cycle.current_month >= cycle.duration:
        raise HTTPException(status_code=400, detail="Cycle has ended")

    cycle.current_month += 1
    db.commit()
    return {"msg": f"Moved to month {cycle.current_month}"}

# ===============================
# 8️⃣ جلب كل الجمعيات
# ===============================
@router.get("/", response_model=list[schemas.Cycle])
def get_cycles(db: Session = Depends(get_db)):
    return db.query(models.Cycle).all()

# ===============================
# 9️⃣ جلب أعضاء الجمعية
# ===============================
@router.get("/{cycle_id}/members")
def get_cycle_members(cycle_id: int, db: Session = Depends(get_db)):
    return db.query(models.CycleMember).filter_by(cycle_id=cycle_id).all()