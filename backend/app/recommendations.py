"""Jednostavan sistem preporuka zasnovan na bodovanju.

Za zadate parametre slavlja (grad, budžet, uzrast, broj gostiju, tema)
svaki aktivan ponuđač dobija skor 0–100. Faktori:

- poklapanje grada (najjači signal)
- uklapanje u budžet (deo budžeta namenjen kategoriji)
- ocena ponuđača
- uzrast deteta u odnosu na ciljni uzrast ponuđača
- kapacitet (samo za prostore)
- poklapanje teme sa tagovima
"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Vendor, VendorCategory

# Okvirni deo ukupnog budžeta po kategoriji
BUDGET_SHARE = {
    VendorCategory.venue: 0.35,
    VendorCategory.caterer: 0.25,
    VendorCategory.entertainer: 0.18,
    VendorCategory.cake_shop: 0.12,
    VendorCategory.photographer: 0.10,
}


@dataclass
class PartyParams:
    city: str
    child_age: int
    guest_count: int = 10
    budget_rsd: int | None = None
    theme: str | None = None


@dataclass
class ScoredVendor:
    vendor: Vendor
    score: float
    reasons: list[str] = field(default_factory=list)


def _score_vendor(v: Vendor, p: PartyParams) -> ScoredVendor:
    score = 0.0
    reasons: list[str] = []

    if v.city.strip().lower() == p.city.strip().lower():
        score += 35
        reasons.append(f"Nalazi se u gradu {v.city}")
    else:
        score += 5

    if p.budget_rsd and v.price_min is not None:
        share = BUDGET_SHARE.get(v.category, 0.2)
        category_budget = p.budget_rsd * share
        typical_price = (v.price_min + (v.price_max or v.price_min)) / 2
        if typical_price <= category_budget:
            score += 25
            reasons.append("Uklapa se u budžet")
        elif v.price_min <= category_budget:
            score += 15
            reasons.append("Delimično se uklapa u budžet")
    else:
        score += 10  # bez podataka ne kažnjavamo previše

    if v.rating is not None:
        score += (v.rating / 5) * 20
        if v.rating >= 4.5:
            reasons.append(f"Visoka ocena ({v.rating})")

    age_ok = (v.age_min is None or p.child_age >= v.age_min) and (
        v.age_max is None or p.child_age <= v.age_max
    )
    if age_ok:
        score += 10
        if v.age_min is not None or v.age_max is not None:
            reasons.append("Odgovara uzrastu deteta")

    if v.category == VendorCategory.venue and v.capacity is not None:
        if v.capacity >= p.guest_count:
            score += 5
            reasons.append(f"Prima do {v.capacity} gostiju")
        else:
            score -= 20
            reasons.append("Možda premali kapacitet")

    if p.theme and v.tags:
        theme = p.theme.strip().lower()
        if any(theme in str(tag).lower() or str(tag).lower() in theme for tag in v.tags):
            score += 5
            reasons.append(f"Tema „{p.theme}” se poklapa sa ponudom")

    return ScoredVendor(vendor=v, score=round(max(score, 0.0), 1), reasons=reasons)


def recommend(
    db: Session,
    category: VendorCategory,
    params: PartyParams,
    limit: int = 5,
) -> list[ScoredVendor]:
    vendors = db.scalars(
        select(Vendor).where(Vendor.category == category, Vendor.is_active.is_(True))
    ).all()
    scored = [_score_vendor(v, params) for v in vendors]
    scored.sort(key=lambda s: s.score, reverse=True)
    return scored[:limit]
