import enum
from datetime import datetime, date

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class VendorCategory(str, enum.Enum):
    venue = "venue"  # igraonice i prostori za proslave
    entertainer = "entertainer"  # animatori i mađioničari
    caterer = "caterer"  # ketering / hrana
    cake_shop = "cake_shop"  # poslastičarnice / torte
    photographer = "photographer"  # fotografi


class PartyStatus(str, enum.Enum):
    draft = "draft"
    planned = "planned"
    confirmed = "confirmed"
    done = "done"
    cancelled = "cancelled"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    parties: Mapped[list["Party"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Vendor(Base):
    """Jedan model za sve ponuđače: prostore, animatore, ketering, torte i fotografe."""

    __tablename__ = "vendors"
    __table_args__ = (UniqueConstraint("name", "city", "category", name="uq_vendor_name_city_category"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    category: Mapped[VendorCategory] = mapped_column(Enum(VendorCategory), index=True)
    city: Mapped[str] = mapped_column(String(100), index=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Cene u dinarima (RSD)
    price_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    price_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)  # samo za prostore
    age_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    age_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    tags: Mapped[list | None] = mapped_column(JSON, nullable=True)  # npr. ["superheroji", "lego", "na otvorenom"]

    source: Mapped[str] = mapped_column(String(100), default="manual")  # manual | seed | naziv crawlera
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Party(Base):
    __tablename__ = "parties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    child_name: Mapped[str] = mapped_column(String(100))
    child_age: Mapped[int] = mapped_column(Integer)
    party_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    guest_count: Mapped[int] = mapped_column(Integer, default=10)
    budget_rsd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    theme: Mapped[str | None] = mapped_column(String(100), nullable=True)
    city: Mapped[str] = mapped_column(String(100), default="Beograd")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[PartyStatus] = mapped_column(Enum(PartyStatus), default=PartyStatus.draft)

    venue_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), nullable=True)
    entertainer_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), nullable=True)
    caterer_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), nullable=True)
    cake_shop_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), nullable=True)
    photographer_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner: Mapped[User] = relationship(back_populates="parties")
    venue: Mapped[Vendor | None] = relationship(foreign_keys=[venue_id])
    entertainer: Mapped[Vendor | None] = relationship(foreign_keys=[entertainer_id])
    caterer: Mapped[Vendor | None] = relationship(foreign_keys=[caterer_id])
    cake_shop: Mapped[Vendor | None] = relationship(foreign_keys=[cake_shop_id])
    photographer: Mapped[Vendor | None] = relationship(foreign_keys=[photographer_id])

    VENDOR_SLOTS = {
        VendorCategory.venue: "venue_id",
        VendorCategory.entertainer: "entertainer_id",
        VendorCategory.caterer: "caterer_id",
        VendorCategory.cake_shop: "cake_shop_id",
        VendorCategory.photographer: "photographer_id",
    }
