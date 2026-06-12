"""Crawler-šablon za sajtove animatorskih agencija i kataloga animatora.

Mnoge agencije drže ponudu na jednoj stranici sa karticama programa,
pa ovaj šablon parsira takvu strukturu. Selektore prilagodite
konkretnom sajtu i proverite robots.txt pre pokretanja.
"""

from typing import Iterator

from app.models import VendorCategory

from .base import BaseCrawler, VendorRecord
from .igraonice import parse_price_rsd

SELECTORS = {
    "card": "div.program-card",
    "name": "h3",
    "description": "p.opis",
    "price": "span.cena",
    "phone": "a[href^='tel:']",
}


class AnimatoriCrawler(BaseCrawler):
    source_name = "animatori-katalog"

    #: (grad, URL stranice sa ponudom) — zamenite stvarnim izvorima.
    START_URLS = [
        ("Beograd", "https://example.rs/animatori-beograd"),
        ("Novi Sad", "https://example.rs/animatori-novi-sad"),
    ]

    def crawl(self) -> Iterator[VendorRecord]:
        for city, url in self.START_URLS:
            soup = self.fetch(url)
            for card in soup.select(SELECTORS["card"]):
                name_el = card.select_one(SELECTORS["name"])
                if not name_el:
                    continue
                description_el = card.select_one(SELECTORS["description"])
                price_el = card.select_one(SELECTORS["price"])
                phone_el = card.select_one(SELECTORS["phone"])
                price_min, price_max = (
                    parse_price_rsd(price_el.get_text()) if price_el else (None, None)
                )
                yield VendorRecord(
                    name=name_el.get_text(strip=True),
                    category=VendorCategory.entertainer,
                    city=city,
                    description=description_el.get_text(strip=True) if description_el else None,
                    phone=phone_el.get_text(strip=True) if phone_el else None,
                    price_min=price_min,
                    price_max=price_max,
                    source_url=url,
                )
