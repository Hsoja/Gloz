"""Sample listings and the search filter.

The listings are demo content: fictional homes illustrated with free stock photos.
They live in code (not the database) because nobody can edit them yet.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

CITIES = ("Waterloo", "Kitchener", "Guelph", "Toronto")
KINDS = ("House", "Condo", "Townhouse", "Loft", "Studio")
DEALS = ("sale", "rent")
SORTS = {
    "featured": "Featured",
    "price_asc": "Price: low to high",
    "price_desc": "Price: high to low",
    "size_desc": "Largest first",
}
MAX_QUERY = 60
MAX_PRICE = 20_000_000
SLUG_RE = re.compile(r"^[a-z0-9-]{1,40}$")


@dataclass(frozen=True)
class Listing:
    id: str
    title: str
    kind: str
    deal: str
    price: int
    city: str
    area: str
    beds: int
    baths: float
    sqft: int
    image: str
    alt: str
    summary: str
    features: tuple[str, ...] = field(default_factory=tuple)
    featured: bool = False

    @property
    def price_label(self) -> str:
        amount = f"${self.price:,}"
        return f"{amount}/mo" if self.deal == "rent" else amount

    @property
    def baths_label(self) -> str:
        return f"{self.baths:g}"


LISTINGS: tuple[Listing, ...] = (
    Listing(
        id="pavilion-house",
        title="The Pavilion House",
        kind="House",
        deal="sale",
        price=1_849_000,
        city="Waterloo",
        area="Lakeshore North",
        beds=4,
        baths=3.5,
        sqft=3200,
        image="pavilion-house",
        alt="White two-storey house with glass walls and a pool terrace under a blue sky",
        summary="A glass-walled family home with a pool terrace and an open main floor that steps straight outside.",
        features=("Heated pool", "Double garage", "Home office", "Heat pump"),
        featured=True,
    ),
    Listing(
        id="valley-view-suite",
        title="Valley View Suite",
        kind="Condo",
        deal="sale",
        price=729_000,
        city="Guelph",
        area="River Run",
        beds=2,
        baths=2,
        sqft=1150,
        image="valley-view-suite",
        alt="Living room with green sofas opening onto a terrace with views over the valley",
        summary="Top-floor corner suite with a sunny living room that opens onto a private terrace overlooking the valley.",
        features=("Private terrace", "Underground parking", "Gym", "Storage locker"),
        featured=True,
    ),
    Listing(
        id="cedar-townhouse",
        title="Cedar Row Townhouse",
        kind="Townhouse",
        deal="rent",
        price=3_150,
        city="Kitchener",
        area="Midtown",
        beds=3,
        baths=2.5,
        sqft=1680,
        image="cedar-townhouse",
        alt="Wood-panelled bedroom with two white beds and a blue rug",
        summary="End-unit townhouse with wood-panelled bedrooms, a private patio and a short walk to the LRT.",
        features=("End unit", "Private patio", "In-suite laundry", "Pets considered"),
        featured=True,
    ),
    Listing(
        id="heritage-manor",
        title="Ashgrove Heritage Manor",
        kind="House",
        deal="sale",
        price=2_390_000,
        city="Guelph",
        area="Old Mill",
        beds=5,
        baths=4,
        sqft=4800,
        image="heritage-manor",
        alt="Stone heritage residence with gabled roof, tall windows and a fountain on the front lawn",
        summary="A restored 1890s stone residence with a gabled roof, tall windows, a front lawn and a garden fountain.",
        features=("Designated heritage", "Library", "Wine cellar", "Half-acre lot"),
    ),
    Listing(
        id="coral-terrace",
        title="Coral Terrace Residences",
        kind="Condo",
        deal="rent",
        price=2_480,
        city="Toronto",
        area="Harbourfront",
        beds=1,
        baths=1,
        sqft=640,
        image="coral-terrace",
        alt="Living room with a blue sofa and a plant-filled balcony facing city towers",
        summary="One-bedroom suite with a plant-friendly glass balcony and city views, steps from the waterfront trail and streetcar.",
        features=("Balcony", "Concierge", "Rooftop terrace", "Bike storage"),
    ),
    Listing(
        id="gallery-loft",
        title="The Gallery Loft",
        kind="Loft",
        deal="sale",
        price=1_095_000,
        city="Toronto",
        area="King West",
        beds=2,
        baths=2,
        sqft=1420,
        image="gallery-loft",
        alt="Loft living room with tall steel-framed windows, wood floors and a leather sofa",
        summary="A loft inside a converted industrial building: tall steel-framed windows, wood floors and ceilings over four metres high.",
        features=("Tall windows", "Hardwood floors", "Concierge", "Parking"),
    ),
    Listing(
        id="garden-studio",
        title="Fernhill Garden Studio",
        kind="Studio",
        deal="rent",
        price=1_690,
        city="Waterloo",
        area="Uptown",
        beds=0,
        baths=1,
        sqft=480,
        image="garden-studio",
        alt="Bright studio with a bed nook, wall bookshelves, a guitar and a dining table",
        summary="Furnished studio with a reading nook and a shared garden, close to the universities and Uptown cafés.",
        features=("Furnished", "Utilities included", "Shared garden", "Bike storage"),
    ),
    Listing(
        id="skyline-tower",
        title="Skyline Tower, Suite 2104",
        kind="Condo",
        deal="sale",
        price=865_000,
        city="Toronto",
        area="Financial District",
        beds=2,
        baths=2,
        sqft=980,
        image="skyline-tower",
        alt="Open living room with a purple sectional beside floor-to-ceiling windows",
        summary="Twenty-first floor suite with floor-to-ceiling windows, an open living area and direct access to the underground PATH.",
        features=("21st floor", "Residents' lounge", "Pool", "24-hour security"),
    ),
    Listing(
        id="courtyard-flat",
        title="Courtyard Flat",
        kind="Condo",
        deal="rent",
        price=2_150,
        city="Kitchener",
        area="Warehouse District",
        beds=1,
        baths=1,
        sqft=720,
        image="courtyard-flat",
        alt="Old stone building around a cobbled inner courtyard with tables",
        summary="Quiet flat facing an inner courtyard in a converted stone warehouse, near the tech hub and the market.",
        features=("Courtyard view", "High ceilings", "In-suite laundry", "Locker"),
    ),
)

_BY_ID = {listing.id: listing for listing in LISTINGS}


def get_listing(listing_id: str) -> Listing | None:
    if not SLUG_RE.fullmatch(listing_id or ""):
        return None
    return _BY_ID.get(listing_id)


MAX_COMPARE = 3


def pick(ids: list[str]) -> list[Listing]:
    """Known listings for the comparison page: no duplicates, at most MAX_COMPARE."""
    chosen: dict[str, Listing] = {}
    for listing_id in ids:
        listing = get_listing(listing_id)
        if listing is not None:
            chosen[listing.id] = listing
        if len(chosen) == MAX_COMPARE:
            break
    return list(chosen.values())


def featured() -> list[Listing]:
    return [listing for listing in LISTINGS if listing.featured]


def _as_int(value: str | None, low: int, high: int) -> int | None:
    if value is None or not value.isdigit() or len(value) > 9:
        return None
    number = int(value)
    return number if low <= number <= high else None


def parse_filters(args) -> dict:
    """Turn query-string values into safe filters. Anything unexpected is ignored."""
    query = (args.get("q") or "").strip()[:MAX_QUERY]
    deal = args.get("deal") if args.get("deal") in DEALS else ""
    city = args.get("city") if args.get("city") in CITIES else ""
    kind = args.get("kind") if args.get("kind") in KINDS else ""
    sort = args.get("sort") if args.get("sort") in SORTS else "featured"
    beds = _as_int(args.get("beds"), 0, 5) or 0
    max_price = _as_int(args.get("max_price"), 1, MAX_PRICE)
    return {
        "q": query,
        "deal": deal,
        "city": city,
        "kind": kind,
        "beds": beds,
        "max_price": max_price,
        "sort": sort,
    }


def search(filters: dict) -> list[Listing]:
    needle = filters["q"].casefold()
    results = [
        listing
        for listing in LISTINGS
        if (not needle or needle in f"{listing.title} {listing.area} {listing.city}".casefold())
        and (not filters["deal"] or listing.deal == filters["deal"])
        and (not filters["city"] or listing.city == filters["city"])
        and (not filters["kind"] or listing.kind == filters["kind"])
        and listing.beds >= filters["beds"]
        and (filters["max_price"] is None or listing.price <= filters["max_price"])
    ]
    sort = filters["sort"]
    if sort == "price_asc":
        results.sort(key=lambda listing: listing.price)
    elif sort == "price_desc":
        results.sort(key=lambda listing: listing.price, reverse=True)
    elif sort == "size_desc":
        results.sort(key=lambda listing: listing.sqft, reverse=True)
    else:
        results.sort(key=lambda listing: not listing.featured)
    return results
