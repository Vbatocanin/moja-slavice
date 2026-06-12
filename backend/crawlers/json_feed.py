"""Crawler za JSON izvore (API-ji, izvozi iz partnera, lokalne datoteke).

Najlakši način da se baza puni podacima dok se HTML crawleri ne podese:
partneri ili ručno održavani spiskovi mogu da objave JSON niz objekata
sa poljima koja prate :class:`VendorRecord`. Primer datoteke je u
``backend/crawlers/fixtures/primer_ponudjaci.json``.

Upotreba:
    python -m crawlers.run --source json --json-path crawlers/fixtures/primer_ponudjaci.json
    python -m crawlers.run --source json --json-url https://example.rs/ponudjaci.json
"""

import json
from pathlib import Path
from typing import Iterator

from app.models import VendorCategory

from .base import BaseCrawler, VendorRecord


class JsonFeedCrawler(BaseCrawler):
    source_name = "json-feed"

    def __init__(self, json_path: str | None = None, json_url: str | None = None) -> None:
        super().__init__()
        if not json_path and not json_url:
            raise ValueError("Zadajte json_path ili json_url")
        self.json_path = json_path
        self.json_url = json_url

    def crawl(self) -> Iterator[VendorRecord]:
        if self.json_path:
            items = json.loads(Path(self.json_path).read_text(encoding="utf-8"))
        else:
            response = self.client.get(self.json_url)
            response.raise_for_status()
            items = response.json()
        for item in items:
            yield VendorRecord(
                name=item["name"],
                category=VendorCategory(item["category"]),
                city=item["city"],
                address=item.get("address"),
                description=item.get("description"),
                price_min=item.get("price_min"),
                price_max=item.get("price_max"),
                rating=item.get("rating"),
                capacity=item.get("capacity"),
                age_min=item.get("age_min"),
                age_max=item.get("age_max"),
                phone=item.get("phone"),
                email=item.get("email"),
                website=item.get("website"),
                image_url=item.get("image_url"),
                tags=item.get("tags") or [],
                source_url=item.get("source_url"),
            )
