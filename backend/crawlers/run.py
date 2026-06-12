"""CLI za pokretanje crawlera.

Primeri (iz direktorijuma backend/):
    python -m crawlers.run --source json --json-path crawlers/fixtures/primer_ponudjaci.json
    python -m crawlers.run --source igraonice
    python -m crawlers.run --source animatori
    python -m crawlers.run --all
"""

import argparse
import logging

from app.database import Base, SessionLocal, engine

from .animatori import AnimatoriCrawler
from .igraonice import IgraoniceCrawler
from .json_feed import JsonFeedCrawler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def build_crawlers(args: argparse.Namespace) -> list:
    if args.all:
        return [IgraoniceCrawler(), AnimatoriCrawler()]
    if args.source == "igraonice":
        return [IgraoniceCrawler()]
    if args.source == "animatori":
        return [AnimatoriCrawler()]
    if args.source == "json":
        return [JsonFeedCrawler(json_path=args.json_path, json_url=args.json_url)]
    raise SystemExit("Zadajte --source {igraonice,animatori,json} ili --all")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pokretanje crawlera za Moju Slavicu")
    parser.add_argument("--source", choices=["igraonice", "animatori", "json"])
    parser.add_argument("--all", action="store_true", help="pokreni sve HTML crawlere")
    parser.add_argument("--json-path", help="putanja do lokalne JSON datoteke (za --source json)")
    parser.add_argument("--json-url", help="URL JSON izvora (za --source json)")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    crawlers = build_crawlers(args)
    with SessionLocal() as db:
        for crawler in crawlers:
            try:
                stats = crawler.run(db)
                print(stats)
            finally:
                crawler.close()


if __name__ == "__main__":
    main()
