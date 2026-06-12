from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import get_current_user
from ..database import get_db
from ..models import User, Vendor, VendorCategory

router = APIRouter(prefix="/api/vendors", tags=["vendors"])


@router.get("", response_model=list[schemas.VendorOut])
def list_vendors(
    category: VendorCategory | None = None,
    city: str | None = None,
    search: str | None = None,
    max_price: int | None = Query(default=None, ge=0),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    include_inactive: bool = False,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(Vendor)
    if not include_inactive:
        stmt = stmt.where(Vendor.is_active.is_(True))
    if category:
        stmt = stmt.where(Vendor.category == category)
    if city:
        stmt = stmt.where(func.lower(Vendor.city) == city.strip().lower())
    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(or_(Vendor.name.ilike(like), Vendor.description.ilike(like)))
    if max_price is not None:
        stmt = stmt.where(or_(Vendor.price_min.is_(None), Vendor.price_min <= max_price))
    if min_rating is not None:
        stmt = stmt.where(Vendor.rating >= min_rating)
    stmt = stmt.order_by(Vendor.rating.desc().nulls_last(), Vendor.name).offset(offset).limit(limit)
    return db.scalars(stmt).all()


@router.get("/cities", response_model=list[str])
def list_cities(db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Vendor.city).where(Vendor.is_active.is_(True)).distinct().order_by(Vendor.city)
    ).all()
    return rows


@router.get("/{vendor_id}", response_model=schemas.VendorOut)
def get_vendor(vendor_id: int, db: Session = Depends(get_db)):
    vendor = db.get(Vendor, vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Ponuđač nije pronađen")
    return vendor


@router.post("", response_model=schemas.VendorOut, status_code=status.HTTP_201_CREATED)
def create_vendor(
    payload: schemas.VendorCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    vendor = Vendor(**payload.model_dump(), source="manual")
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.patch("/{vendor_id}", response_model=schemas.VendorOut)
def update_vendor(
    vendor_id: int,
    payload: schemas.VendorUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    vendor = db.get(Vendor, vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Ponuđač nije pronađen")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(vendor, key, value)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vendor(
    vendor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Samo administrator može da briše ponuđače")
    vendor = db.get(Vendor, vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Ponuđač nije pronađen")
    db.delete(vendor)
    db.commit()
