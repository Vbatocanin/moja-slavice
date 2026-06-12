"""Crawler za direktorijume igraonica i prostora za dečije proslave.

Ovo je šablon za skrejpovanje tipičnog kataloškog sajta (lista lokala ->
stranica lokala). CSS selektori u ``SELECTORS`` su namerno izdvojeni na
vrh: pre puštanja na konkretan sajt (npr. lokalni direktorijumi igraonica
po gradovima) otvorite stranicu, proverite robots.txt i prilagodite
selektore stvarnoj HTML strukturi.
"""

import re
from typing import Iterator

from app.models import VendorCategory

from .base import BaseCrawler, VendorRecord

SELECTORS = {
    "listing_item": "div.listing-item",
    "name": "h2.title a",
    "detail_link": "h2.title a",
    "city": "span.city",
    "address": "span.address",
    "description": "div.description",
    "phone": "a.phone",
    "price": "span.price",
    "next_page": "a.next",
}

PRICE_RE = re.compile(r"(\d[\d.]*)\s*(?:-|do)\s*(\d[\d.]*)|(\d[\d.]*)")


def parse_price_rsd(text: str) -> tuple[int | None, int | None]:
    """Izvlači raspon cena iz teksta tipa „15.000 - 30.000 RSD” ili „od 12.000 din”."""
    match = PRICE_RE.search(text.replace("\xa0", " "))
    if not match:
        return None, None
    if match.group(1) and match.group(2):
        return int(match.group(1).replace(".", "")), int(match.group(2).replace(".", ""))
    value = int(match.group(3).replace(".", ""))
    return value, None


class IgraoniceCrawler(BaseCrawler):
    source_name = "igraonice-direktorijum"

    #: Početne stranice po gradu — zamenite stvarnim URL-ovima izvora.
    START_URLS = {
        "Beograd": "https://example.rs/igraonice/beograd",
        "Novi Sad": "https://example.rs/igraonice/novi-sad",
        "Niš": "https://example.rs/igraonice/nis",
    }

    def crawl(self) -> Iterator[VendorRecord]:
        for city, url in self.START_URLS.items():
            page_url: str | None = url
            while page_url:
                soup = self.fetch(page_url)
                for item in soup.select(SELECTORS["listing_item"]):
                    name_el = item.select_one(SELECTORS["name"])
                    if not name_el:
                        continue
                    description_el = item.select_one(SELECTORS["description"])
                    phone_el = item.select_one(SELECTORS["phone"])
                    price_el = item.select_one(SELECTORS["price"])
                    address_el = item.select_one(SELECTORS["address"])
                    price_min, price_max = (
                        parse_price_rsd(price_el.get_text()) if price_el else (None, None)
                    )
                    link_el = item.select_one(SELECTORS["detail_link"])
                    yield VendorRecord(
                        name=name_el.get_text(strip=True),
                        category=VendorCategory.venue,
                        city=city,
                        address=address_el.get_text(strip=True) if address_el else None,
                        description=description_el.get_text(strip=True) if description_el else None,
                        phone=phone_el.get_text(strip=True) if phone_el else None,
                        price_min=price_min,
                        price_max=price_max,
                        source_url=link_el.get("href") if link_el else page_url,
                    )
                next_el = soup.select_one(SELECTORS["next_page"])
                page_url = next_el.get("href") if next_el else None
