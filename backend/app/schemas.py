from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import PartyStatus, VendorCategory

# ---------- Auth / korisnici ----------


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str
    city: str | None = None


class UserUpdate(BaseModel):
    full_name: str | None = None
    city: str | None = None
    password: str | None = Field(default=None, min_length=6)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    city: str | None
    is_admin: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Ponuđači ----------


class VendorBase(BaseModel):
    name: str
    category: VendorCategory
    city: str
    address: str | None = None
    description: str | None = None
    price_min: int | None = None
    price_max: int | None = None
    rating: float | None = Field(default=None, ge=0, le=5)
    capacity: int | None = None
    age_min: int | None = None
    age_max: int | None = None
    phone: str | None = None
    email: str | None = None
    website: str | None = None
    image_url: str | None = None
    tags: list[str] | None = None


class VendorCreate(VendorBase):
    pass


class VendorUpdate(BaseModel):
    name: str | None = None
    city: str | None = None
    address: str | None = None
    description: str | None = None
    price_min: int | None = None
    price_max: int | None = None
    rating: float | None = Field(default=None, ge=0, le=5)
    capacity: int | None = None
    age_min: int | None = None
    age_max: int | None = None
    phone: str | None = None
    email: str | None = None
    website: str | None = None
    image_url: str | None = None
    tags: list[str] | None = None
    is_active: bool | None = None


class VendorOut(VendorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_url: str | None
    is_active: bool
    last_seen_at: datetime


# ---------- Slavlja ----------


class PartyBase(BaseModel):
    child_name: str
    child_age: int = Field(ge=1, le=18)
    party_date: date | None = None
    guest_count: int = Field(default=10, ge=1)
    budget_rsd: int | None = Field(default=None, ge=0)
    theme: str | None = None
    city: str = "Beograd"
    notes: str | None = None
    venue_id: int | None = None
    entertainer_id: int | None = None
    caterer_id: int | None = None
    cake_shop_id: int | None = None
    photographer_id: int | None = None


class PartyCreate(PartyBase):
    pass


class PartyUpdate(BaseModel):
    child_name: str | None = None
    child_age: int | None = Field(default=None, ge=1, le=18)
    party_date: date | None = None
    guest_count: int | None = Field(default=None, ge=1)
    budget_rsd: int | None = Field(default=None, ge=0)
    theme: str | None = None
    city: str | None = None
    notes: str | None = None
    status: PartyStatus | None = None
    venue_id: int | None = None
    entertainer_id: int | None = None
    caterer_id: int | None = None
    cake_shop_id: int | None = None
    photographer_id: int | None = None


class PartyOut(PartyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: PartyStatus
    created_at: datetime
    updated_at: datetime
    venue: VendorOut | None = None
    entertainer: VendorOut | None = None
    caterer: VendorOut | None = None
    cake_shop: VendorOut | None = None
    photographer: VendorOut | None = None
    estimated_cost_rsd: int | None = None


# ---------- Preporuke ----------


class RecommendedVendor(BaseModel):
    vendor: VendorOut
    score: float
    reasons: list[str]


class RecommendationsOut(BaseModel):
    category: VendorCategory
    results: list[RecommendedVendor]
