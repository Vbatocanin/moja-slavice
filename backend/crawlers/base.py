"""Osnovna infrastruktura za crawlere.

Svaki crawler nasleđuje :class:`BaseCrawler` i implementira ``crawl()``
koji vraća (yield-uje) :class:`VendorRecord` zapise. Upis u bazu radi
``run()``: postojeći ponuđači (ime + grad + kategorija) se ažuriraju,
novi se ubacuju, a ponuđači istog izvora koji se više ne pojavljuju
označavaju se kao neaktivni (``is_active=False``) — tako baza uvek
odražava trenutno aktivnu ponudu.

Crawleri su pristojni: poštuju pauzu između zahteva i šalju jasan
User-Agent. Pre puštanja na pravi sajt proverite robots.txt i uslove
korišćenja izvora.
"""

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterator

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Vendor, VendorCategory

logger = logging.getLogger(__name__)

# HTTP zaglavlja moraju biti ASCII — bez naših dijakritika ovde
USER_AGENT = "MojaSlavicaBot/0.1 (+planiranje decijih rodjendana; kontakt: admin@moja-slavica.rs)"


@dataclass
class VendorRecord:
    name: str
    category: VendorCategory
    city: str
    address: str | None = None
    description: str | None = None
    price_min: int | None = None
    price_max: int | None = None
    rating: float | None = None
    capacity: int | None = None
    age_min: int | None = None
    age_max: int | None = None
    phone: str | None = None
    email: str | None = None
    website: str | None = None
    image_url: str | None = None
    tags: list[str] = field(default_factory=list)
    source_url: str | None = None


class BaseCrawler:
    #: jedinstveno ime izvora, upisuje se u Vendor.source
    source_name: str = "base"
    #: pauza između HTTP zahteva, u sekundama
    request_delay: float = 1.5

    def __init__(self) -> None:
        self.client = httpx.Client(
            headers={"User-Agent": USER_AGENT},
            timeout=20,
            follow_redirects=True,
        )
        self._last_request_at = 0.0

    def fetch(self, url: str) -> BeautifulSoup:
        """GET sa pauzom između zahteva; vraća parsiran HTML."""
        wait = self.request_delay - (time.monotonic() - self._last_request_at)
        if wait > 0:
            time.sleep(wait)
        response = self.client.get(url)
        self._last_request_at = time.monotonic()
        response.raise_for_status()
        return BeautifulSoup(response.text, "lxml")

    def crawl(self) -> Iterator[VendorRecord]:
        raise NotImplementedError

    def run(self, db: Session) -> dict:
        """Pokreće crawl i sinhronizuje rezultate sa bazom."""
        inserted = updated = 0
        seen_ids: set[int] = set()
        started_at = datetime.utcnow()

        for record in self.crawl():
            vendor = db.scalar(
                select(Vendor).where(
                    Vendor.name == record.name,
                    Vendor.city == record.city,
                    Vendor.category == record.category,
                )
            )
            if vendor is None:
                vendor = Vendor(name=record.name, city=record.city, category=record.category)
                db.add(vendor)
                inserted += 1
            else:
                updated += 1
            for attr in (
                "address", "description", "price_min", "price_max", "rating", "capacity",
                "age_min", "age_max", "phone", "email", "website", "image_url", "source_url",
            ):
                value = getattr(record, attr)
                if value is not None:
                    setattr(vendor, attr, value)
            if record.tags:
                vendor.tags = record.tags
            vendor.source = self.source_name
            vendor.is_active = True
            vendor.last_seen_at = datetime.utcnow()
            db.flush()
            seen_ids.add(vendor.id)

        # Ponuđači ovog izvora koji se nisu pojavili u ovom prolazu više nisu aktivni
        stale = db.scalars(
            select(Vendor).where(
                Vendor.source == self.source_name,
                Vendor.is_active.is_(True),
                Vendor.last_seen_at < started_at,
            )
        ).all()
        for vendor in stale:
            if vendor.id not in seen_ids:
                vendor.is_active = False

        db.commit()
        stats = {"source": self.source_name, "inserted": inserted, "updated": updated, "deactivated": len(stale)}
        logger.info("Crawl gotov: %s", stats)
        return stats

    def close(self) -> None:
        self.client.close()
