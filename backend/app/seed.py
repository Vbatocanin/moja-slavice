"""Početni podaci — ponuđači iz Srbije (cene u RSD).

Podaci su ilustrativni i služe da aplikacija odmah bude upotrebljiva;
crawleri u backend/crawlers/ ih kasnije dopunjuju i osvežavaju.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Vendor, VendorCategory

SEED_VENDORS: list[dict] = [
    # ---------- Prostori / igraonice ----------
    dict(
        name="Igraonica Veseli Pužić", category=VendorCategory.venue, city="Beograd",
        address="Bulevar kralja Aleksandra 120", description="Velika igraonica sa toboganima, lavirintom i posebnom salom za rođendane.",
        price_min=18000, price_max=35000, rating=4.7, capacity=40, age_min=2, age_max=10,
        phone="+381 11 123 4567", tags=["igraonica", "tobogani", "lavirint"],
    ),
    dict(
        name="Dečija kuća Zvezdica", category=VendorCategory.venue, city="Beograd",
        address="Vojvode Stepe 45", description="Tematske rođendaonice: svemir, princeze, superheroji.",
        price_min=22000, price_max=45000, rating=4.5, capacity=30, age_min=3, age_max=12,
        phone="+381 11 765 4321", tags=["svemir", "princeze", "superheroji"],
    ),
    dict(
        name="Igraonica Skočko", category=VendorCategory.venue, city="Novi Sad",
        address="Bulevar oslobođenja 88", description="Trambolina park i igraonica sa organizovanim rođendanima.",
        price_min=15000, price_max=30000, rating=4.6, capacity=35, age_min=3, age_max=14,
        phone="+381 21 555 123", tags=["trambolina", "sport"],
    ),
    dict(
        name="Salaš kod Dede", category=VendorCategory.venue, city="Novi Sad",
        address="Čeneјski put bb", description="Proslave na otvorenom: životinje, jahanje ponija, seoska atmosfera.",
        price_min=25000, price_max=60000, rating=4.8, capacity=60, age_min=2, age_max=18,
        phone="+381 21 444 987", tags=["na otvorenom", "životinje", "poni"],
    ),
    dict(
        name="Igraonica Žu-žu", category=VendorCategory.venue, city="Niš",
        address="Obrenovićeva 25", description="Centralna igraonica u Nišu sa animatorima u ceni paketa.",
        price_min=12000, price_max=25000, rating=4.4, capacity=25, age_min=2, age_max=9,
        phone="+381 18 222 333", tags=["igraonica", "paket sa animatorom"],
    ),
    dict(
        name="Avantura park Kragujevac", category=VendorCategory.venue, city="Kragujevac",
        address="Šumarice bb", description="Avanturistički park: zipline, penjanje, rođendani za starije klince.",
        price_min=20000, price_max=40000, rating=4.6, capacity=30, age_min=7, age_max=18,
        phone="+381 34 111 222, ", tags=["avantura", "na otvorenom", "zipline"],
    ),
    # ---------- Animatori ----------
    dict(
        name="Animatori Čarobni svet", category=VendorCategory.entertainer, city="Beograd",
        description="Kostimirani animatori, mađioničarski šou, modeliranje balona i face painting.",
        price_min=8000, price_max=20000, rating=4.9, age_min=2, age_max=12,
        phone="+381 60 111 2222", tags=["mađioničar", "baloni", "face painting", "superheroji"],
    ),
    dict(
        name="Klovn Bata Đole", category=VendorCategory.entertainer, city="Beograd",
        description="Klasičan klovnovski program sa pantomimom i igrama za najmlađe.",
        price_min=6000, price_max=12000, rating=4.3, age_min=2, age_max=8,
        phone="+381 63 333 4444", tags=["klovn", "pantomima"],
    ),
    dict(
        name="Naučna žurka — Mali Ajnštajni", category=VendorCategory.entertainer, city="Novi Sad",
        description="Naučni eksperimenti kao rođendanski program: suvi led, sluz, vulkani.",
        price_min=10000, price_max=18000, rating=4.8, age_min=6, age_max=14,
        phone="+381 64 555 6666", tags=["nauka", "eksperimenti", "svemir"],
    ),
    dict(
        name="Animacija Niš — Tim Iskra", category=VendorCategory.entertainer, city="Niš",
        description="Dva animatora, muzički program, takmičenja i disko za kraj.",
        price_min=7000, price_max=14000, rating=4.5, age_min=3, age_max=12,
        phone="+381 65 777 8888", tags=["disko", "muzika", "takmičenja"],
    ),
    # ---------- Ketering ----------
    dict(
        name="Ketering Mamina kuhinja", category=VendorCategory.caterer, city="Beograd",
        description="Dečiji meniji: mini pice, pohovana piletina, sendviči i slane korpice.",
        price_min=700, price_max=1500, rating=4.6,
        phone="+381 11 987 6543", tags=["dečiji meni", "pica", "slano"],
        # cena po detetu
    ),
    dict(
        name="Zdravo Zalogajče", category=VendorCategory.caterer, city="Beograd",
        description="Zdrav ketering za decu: integralne pice, voćni ražnjići, smutiji bez šećera.",
        price_min=900, price_max=1800, rating=4.7,
        phone="+381 62 100 2003", tags=["zdravo", "voće", "bez šećera"],
    ),
    dict(
        name="Ketering Vojvodina", category=VendorCategory.caterer, city="Novi Sad",
        description="Porodični ketering sa dečijim i odraslim menijima za proslave.",
        price_min=650, price_max=1400, rating=4.4,
        phone="+381 21 808 909", tags=["dečiji meni", "meni za odrasle"],
    ),
    dict(
        name="Slano & Slatko Niš", category=VendorCategory.caterer, city="Niš",
        description="Slane i slatke table, mini burgeri i palačinka bar.",
        price_min=600, price_max=1200, rating=4.5,
        phone="+381 18 404 505", tags=["palačinke", "burgeri"],
    ),
    # ---------- Torte / poslastičarnice ----------
    dict(
        name="Poslastičarnica Šećerko", category=VendorCategory.cake_shop, city="Beograd",
        description="Tematske rođendanske torte po crtežu: figurice od fondana, 3D torte.",
        price_min=4500, price_max=15000, rating=4.8,
        phone="+381 11 246 8100", tags=["3D torte", "fondan", "po crtežu"],
        # cena po kilogramu
    ),
    dict(
        name="Torte Kod Mire", category=VendorCategory.cake_shop, city="Novi Sad",
        description="Domaće torte: plazma, čokolada, voćne — i bez glutena na upit.",
        price_min=3500, price_max=9000, rating=4.7,
        phone="+381 21 135 7911", tags=["plazma", "bez glutena", "domaće"],
    ),
    dict(
        name="Slatka stanica Niš", category=VendorCategory.cake_shop, city="Niš",
        description="Torte i kolači za dečije rođendane, mafini i kejk-pops paketi.",
        price_min=3000, price_max=8000, rating=4.5,
        phone="+381 18 369 1215", tags=["mafini", "kejk-pops"],
    ),
    dict(
        name="Čokolend Kragujevac", category=VendorCategory.cake_shop, city="Kragujevac",
        description="Čokoladne fontane i tematske torte za proslave.",
        price_min=4000, price_max=10000, rating=4.6,
        phone="+381 34 987 654", tags=["čokoladna fontana", "tematske torte"],
    ),
    # ---------- Fotografi ----------
    dict(
        name="Foto studio Osmeh", category=VendorCategory.photographer, city="Beograd",
        description="Fotografisanje dečijih rođendana, mini foto-kutak sa rekvizitima.",
        price_min=12000, price_max=25000, rating=4.7,
        phone="+381 64 121 3141", tags=["foto-kutak", "rekviziti"],
    ),
    dict(
        name="Mihajlo Foto & Video", category=VendorCategory.photographer, city="Beograd",
        description="Foto i video paket: kratak film sa proslave + 100 obrađenih fotografija.",
        price_min=18000, price_max=35000, rating=4.9,
        phone="+381 63 515 1617", tags=["video", "film sa proslave"],
    ),
    dict(
        name="Studio Trenutak", category=VendorCategory.photographer, city="Novi Sad",
        description="Spontane fotografije dece u igri, isporuka galerije za 48h.",
        price_min=10000, price_max=20000, rating=4.6,
        phone="+381 65 181 9202", tags=["spontano", "brza isporuka"],
    ),
    dict(
        name="Foto Niš Memories", category=VendorCategory.photographer, city="Niš",
        description="Pristupačni rođendanski paketi fotografisanja.",
        price_min=8000, price_max=15000, rating=4.4,
        phone="+381 66 212 2232", tags=["pristupačno"],
    ),
]


def seed_vendors(db: Session) -> int:
    """Ubacuje početne ponuđače ako baza još nema nijednog. Vraća broj ubačenih."""
    if db.scalar(select(Vendor).limit(1)):
        return 0
    for data in SEED_VENDORS:
        db.add(Vendor(**data, source="seed"))
    db.commit()
    return len(SEED_VENDORS)
