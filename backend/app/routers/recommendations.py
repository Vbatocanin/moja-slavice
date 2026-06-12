from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import schemas
from ..auth import get_current_user
from ..database import get_db
from ..models import Party, User, VendorCategory
from ..recommendations import PartyParams, recommend

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


def _to_schema(category: VendorCategory, scored) -> schemas.RecommendationsOut:
    return schemas.RecommendationsOut(
        category=category,
        results=[
            schemas.RecommendedVendor(
                vendor=schemas.VendorOut.model_validate(s.vendor),
                score=s.score,
                reasons=s.reasons,
            )
            for s in scored
        ],
    )


@router.get("", response_model=schemas.RecommendationsOut)
def recommendations_by_params(
    category: VendorCategory,
    city: str = "Beograd",
    child_age: int = Query(default=7, ge=1, le=18),
    guest_count: int = Query(default=10, ge=1),
    budget_rsd: int | None = Query(default=None, ge=0),
    theme: str | None = None,
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """Preporuke za zadate parametre — koristi se u graditelju slavlja pre čuvanja."""
    params = PartyParams(
        city=city, child_age=child_age, guest_count=guest_count, budget_rsd=budget_rsd, theme=theme
    )
    return _to_schema(category, recommend(db, category, params, limit))


@router.get("/party/{party_id}", response_model=list[schemas.RecommendationsOut])
def recommendations_for_party(
    party_id: int,
    limit: int = Query(default=5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Preporuke za sve kategorije koje na sačuvanom slavlju još nisu popunjene."""
    party = db.get(Party, party_id)
    if not party or party.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Slavlje nije pronađeno")
    params = PartyParams(
        city=party.city,
        child_age=party.child_age,
        guest_count=party.guest_count,
        budget_rsd=party.budget_rsd,
        theme=party.theme,
    )
    out = []
    for category, slot in Party.VENDOR_SLOTS.items():
        if getattr(party, slot) is None:
            out.append(_to_schema(category, recommend(db, category, params, limit)))
    return out
