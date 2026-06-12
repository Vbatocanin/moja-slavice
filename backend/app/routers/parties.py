from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import get_current_user
from ..database import get_db
from ..models import Party, User, Vendor, VendorCategory

router = APIRouter(prefix="/api/parties", tags=["parties"])

_VENDOR_FIELDS = {
    "venue_id": VendorCategory.venue,
    "entertainer_id": VendorCategory.entertainer,
    "caterer_id": VendorCategory.caterer,
    "cake_shop_id": VendorCategory.cake_shop,
    "photographer_id": VendorCategory.photographer,
}


def _validate_vendor_slots(db: Session, data: dict) -> None:
    """Proverava da svaki izabrani ponuđač postoji i da je iz odgovarajuće kategorije."""
    for field, expected_category in _VENDOR_FIELDS.items():
        vendor_id = data.get(field)
        if vendor_id is None:
            continue
        vendor = db.get(Vendor, vendor_id)
        if not vendor:
            raise HTTPException(status_code=422, detail=f"Ponuđač {vendor_id} ne postoji")
        if vendor.category != expected_category:
            raise HTTPException(
                status_code=422,
                detail=f"Ponuđač „{vendor.name}” nije u kategoriji {expected_category.value}",
            )


def _with_estimate(party: Party) -> schemas.PartyOut:
    out = schemas.PartyOut.model_validate(party)
    selected = [party.venue, party.entertainer, party.caterer, party.cake_shop, party.photographer]
    prices = [
        (v.price_min + (v.price_max or v.price_min)) // 2
        for v in selected
        if v is not None and v.price_min is not None
    ]
    out.estimated_cost_rsd = sum(prices) if prices else None
    return out


@router.get("", response_model=list[schemas.PartyOut])
def list_parties(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    parties = db.scalars(
        select(Party).where(Party.user_id == current_user.id).order_by(Party.created_at.desc())
    ).all()
    return [_with_estimate(p) for p in parties]


@router.get("/{party_id}", response_model=schemas.PartyOut)
def get_party(
    party_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    party = db.get(Party, party_id)
    if not party or party.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Slavlje nije pronađeno")
    return _with_estimate(party)


@router.post("", response_model=schemas.PartyOut, status_code=status.HTTP_201_CREATED)
def create_party(
    payload: schemas.PartyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = payload.model_dump()
    _validate_vendor_slots(db, data)
    party = Party(**data, user_id=current_user.id)
    db.add(party)
    db.commit()
    db.refresh(party)
    return _with_estimate(party)


@router.patch("/{party_id}", response_model=schemas.PartyOut)
def update_party(
    party_id: int,
    payload: schemas.PartyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    party = db.get(Party, party_id)
    if not party or party.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Slavlje nije pronađeno")
    data = payload.model_dump(exclude_unset=True)
    _validate_vendor_slots(db, data)
    for key, value in data.items():
        setattr(party, key, value)
    db.commit()
    db.refresh(party)
    return _with_estimate(party)


@router.delete("/{party_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_party(
    party_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    party = db.get(Party, party_id)
    if not party or party.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Slavlje nije pronađeno")
    db.delete(party)
    db.commit()
