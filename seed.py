"""Populate testdb with practice data for a small group of veterinary clinics.

Deterministic: the RNG is seeded and no wall-clock dates are used, so running
this twice produces byte-identical data. Safe to re-run -- it drops every table
first, so a schema change is picked up.

    python seed.py

The gaps below are deliberate. Questions about anti-joins, NULL handling,
time ranges, overlaps, hierarchies and COUNT need something real to find:

  * owners with no pet on the books, pets that have never been seen, owners
    with no email, owners on no care plan (plan NULL), pets with no insurer
    and pets with no microchip
  * a clinic that closes part-way through the data and one that opens during
    it; vets who leave, vets who join, and one who has not started yet and
    has no appointment at all
  * vets who report to other vets, up to three steps below a partner
  * appointments that were cancelled, some of whose time was then given to
    another animal, so two appointments in one vet's diary can overlap -- and
    a few emergencies squeezed in on top of a live appointment, so two LIVE
    ones sometimes do
  * owners who booked and did not turn up
  * appointments for dates after the data ends, a few of them for pets that
    have since died
  * visits with nothing charged, bills never paid, bills paid in two parts,
    insurers who pay weeks later or have not paid yet, deposits refunded (a
    negative payment) and deposits kept, and part of a bill refunded
  * pets weighed at some visits and not at others
"""

import random
from datetime import date, datetime, timedelta

import db

SEED = 1416

# Appointments are generated across this window and a little beyond it,
# because people book ahead. The data ends at SNAPSHOT: an appointment not
# yet made by then does not exist, one not yet due is still 'booked', and an
# insurer who has not paid by then has not paid.
RANGE_START = date(2025, 1, 1)
RANGE_END = date(2026, 9, 30)
SNAPSHOT = datetime(2026, 9, 30, 23, 59)
HORIZON = RANGE_END + timedelta(days=75)

TABLES = ["clinics", "vets", "owners", "pets", "appointments", "treatments", "payments"]

# name, town, opened_on, closed_on, price factor, open on Saturday mornings,
# share of the owners
CLINICS = [
    ("Riverside Vets",          "Skipton", "2011-03-14", None,         1.15, True,  5),
    ("Market Square Vets",      "Ripon",   "2014-09-01", None,         1.00, False, 4),
    ("Hillcrest Animal Clinic", "Otley",   "2008-05-19", None,         1.05, True,  5),
    ("Mill Lane Vets",          "Ilkley",  "2016-02-08", "2026-04-30", 0.90, False, 3),
    ("Old Forge Vets",          "Thirsk",  "2025-10-01", None,         0.95, False, 3),
    ("Beckside Vets",           "Settle",  "2019-06-03", None,         0.92, False, 3),
]
VILLAGES = ["Gargrave", "Embsay", "Masham", "Boroughbridge", "Pool", "Burley",
            "Addingham", "Topcliffe", "Giggleswick", "Hellifield"]

# clinic, name, grade, reports to (vet_id), hired_on, left_on
VETS = [
    (1, "Helen Ashworth",     "partner",  None, "2011-03-14", None),
    (1, "Tomasz Brzezinski",  "senior",   1,    "2013-08-01", None),
    (1, "Priya Chandra",      "vet",      2,    "2019-01-07", None),
    (1, "Owen Driscoll",      "vet",      2,    "2021-06-14", None),
    (1, "Lucy Evans",         "graduate", 3,    "2025-08-04", None),
    (2, "Marcus Fenwick",     "partner",  None, "2014-09-01", None),
    (2, "Aisha Ghani",        "senior",   6,    "2016-03-21", None),
    (2, "Daniel Hartley",     "vet",      7,    "2020-10-05", None),
    (2, "Sofia Ilves",        "graduate", 8,    "2024-09-02", None),
    (3, "Ruth Jessop",        "partner",  None, "2008-05-19", None),
    (3, "Kwame Kuffour",      "senior",   10,   "2012-11-12", None),
    (3, "Elena Lindqvist",    "senior",   10,   "2015-04-27", None),
    (3, "Joe Marsden",        "vet",      11,   "2022-02-14", "2025-11-28"),
    (3, "Nadia Novak",        "vet",      12,   "2023-07-03", None),
    (3, "Ben Oyelaran",       "graduate", 14,   "2025-09-01", None),
    (4, "Grace Pickering",    "partner",  None, "2016-02-08", "2026-04-30"),
    (4, "Imran Qadir",        "vet",      16,   "2018-05-08", "2026-04-30"),
    (4, "Hannah Rowe",        "graduate", 17,   "2024-08-12", "2026-04-30"),
    (5, "Callum Sinclair",    "partner",  None, "2025-10-01", None),
    (5, "Yuki Tanaka",        "vet",      19,   "2025-10-01", None),
    (5, "Megan Underwood",    "graduate", 20,   "2026-02-02", None),
    (6, "Stephen Vance",      "partner",  None, "2019-06-03", None),
    (6, "Laura Whitlock",     "senior",   22,   "2020-01-13", None),
    (6, "Arjun Yadav",        "vet",      23,   "2023-03-06", None),
    (6, "Zoe Abbott",         "graduate", 24,   "2026-10-05", None),   # not started yet
]
WORKLOAD = {"partner": 0.65, "senior": 1.0, "vet": 1.05, "graduate": 0.8}

REASONS = (["checkup"] * 26 + ["vaccination"] * 22 + ["illness"] * 24 + ["injury"] * 9
           + ["dental"] * 6 + ["surgery"] * 8 + ["emergency"] * 5)
MINUTES = {"checkup": [20], "vaccination": [15], "illness": [20, 30, 30], "injury": [30],
           "dental": [45], "surgery": [60, 90, 120], "emergency": [30, 45, 60]}
WEIGHED = {"checkup": 0.90, "vaccination": 0.80, "illness": 0.70, "injury": 0.50,
           "dental": 0.60, "surgery": 0.95, "emergency": 0.40}
FILL = 0.21                        # chance that a free slot in a diary is taken

PRICE = {"consultation": 4800, "vaccine": 3600, "microchip": 2200}
MEDICATION = [900, 1200, 1450, 1800, 2400, 2950, 3600, 4200]
TEST = [5500, 6500, 8500, 11000]
XRAY = [12500, 14500, 18000]
SURGERY = [28000, 36000, 45000, 58000, 72000, 95000, 140000]
DENTAL = [16000, 19500, 24000, 34000]
DEPOSIT = 5000                     # taken when a surgery is booked

SPECIES = ["dog"] * 48 + ["cat"] * 36 + ["rabbit"] * 9 + ["bird"] * 4 + ["reptile"] * 3
CHIPPED = {"dog": 0.92, "cat": 0.70, "rabbit": 0.10, "bird": 0.0, "reptile": 0.0}
INSURED = {"dog": 0.35, "cat": 0.25, "rabbit": 0.08, "bird": 0.0, "reptile": 0.0}
INSURERS = ["Petsure"] * 5 + ["Tailwind"] * 3 + ["Fourpaws"] * 2
GRAMS = {"dog": (4000, 42000), "cat": (3000, 6500), "rabbit": (1200, 3200),
         "bird": (30, 900), "reptile": (80, 4000)}

FIRST = ["Abigail", "Bashir", "Catrin", "Dominic", "Eleri", "Farah", "Gareth",
         "Harriet", "Idris", "Joanna", "Kofi", "Leona", "Matteo", "Nell",
         "Osian", "Parveen", "Quentin", "Rosa", "Sunil", "Tegan", "Umar",
         "Verity", "Wilf", "Xanthe", "Yusuf", "Zara"]
LAST = ["Appleby", "Barraclough", "Chowdhury", "Dunmore", "Eastwood", "Farrow",
        "Greenhalgh", "Holroyd", "Iqbal", "Jowett", "Kershaw", "Lockwood",
        "Metcalfe", "Nowak", "Oldroyd", "Pattinson", "Quigley", "Ramsbottom",
        "Sutcliffe", "Tordoff", "Uttley", "Varley", "Womersley", "Yeadon",
        "Zielinski"]
PET_NAMES = ["Alfie", "Bella", "Biscuit", "Bramble", "Charlie", "Clover", "Coco",
             "Daisy", "Dexter", "Ember", "Fern", "Finn", "Ginger", "Hazel",
             "Indie", "Jasper", "Kiwi", "Luna", "Maple", "Milo", "Mango",
             "Nutmeg", "Olive", "Oscar", "Pepper", "Pip", "Poppy", "Rex",
             "Rolo", "Rusty", "Sage", "Shadow", "Smudge", "Teddy", "Tilly",
             "Toffee", "Willow", "Winston", "Ziggy", "Zola"]
MAIL = ["example.com", "example.org", "example.net", "mail.example"]

N_OWNERS = 2400
NO_PETS = 70                       # the last so many owners have no pet on the books
NEVER_SEEN = 130                   # the last so many pets have never had an appointment
PET_COUNT = [1] * 60 + [2] * 27 + [3] * 10 + [4] * 3


def _d(d):
    return d.isoformat()


def _t(t):
    return t.strftime("%Y-%m-%d %H:%M")


def _round(x, to):
    return max(to, int(round(x / to)) * to)


def seed():
    rng = random.Random(SEED)
    conn = db.connect()
    try:
        with conn:
            conn.execute("PRAGMA foreign_keys=OFF")
            for t in [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                    " AND name NOT LIKE 'sqlite_%'")]:
                conn.execute(f'DROP TABLE IF EXISTS "{t}"')
            for v in [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='view'")]:
                conn.execute(f'DROP VIEW IF EXISTS "{v}"')
        conn.executescript(db.SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.execute("PRAGMA foreign_keys=ON")

        # ---- clinics and vets ----------------------------------------------
        with conn:
            conn.executemany(
                "INSERT INTO clinics (clinic_id, name, town, opened_on, closed_on) VALUES (?,?,?,?,?)",
                [(i, n, town, opened, closed)
                 for i, (n, town, opened, closed, _, _, _) in enumerate(CLINICS, 1)])
            conn.executemany(
                "INSERT INTO vets (vet_id, clinic_id, name, grade, reports_to, hired_on, left_on)"
                " VALUES (?,?,?,?,?,?,?)",
                [(i, c, n, g, boss, hired, left)
                 for i, (c, n, g, boss, hired, left) in enumerate(VETS, 1)])

        # ---- owners: registered_on is filled in once appointments are known -
        home_weights = [c[6] for c in CLINICS]
        owners = []                # [name, town, email, plan]
        owner_home = []            # clinic_id each owner lives nearest
        for _ in range(N_OWNERS):
            first, last = rng.choice(FIRST), rng.choice(LAST)
            home = rng.choices(range(1, len(CLINICS) + 1), weights=home_weights)[0]
            town = CLINICS[home - 1][1] if rng.random() < 0.8 else rng.choice(VILLAGES)
            email = None
            if rng.random() > 0.18:
                email = f"{first}.{last}{rng.randint(1, 99)}@{rng.choice(MAIL)}".lower()
            r = rng.random()
            plan = "plus" if r < 0.07 else "basic" if r < 0.22 else None
            owners.append([f"{first} {last}", town, email, plan])
            owner_home.append(home)

        # ---- pets ------------------------------------------------------------
        pets = []                  # dicts; pet_id is position + 1
        chips = set()
        for o in range(1, N_OWNERS - NO_PETS + 1):
            for _ in range(rng.choice(PET_COUNT)):
                species = rng.choice(SPECIES)
                born = date(2026, 6, 1) - timedelta(days=int(rng.triangular(0, 5800, 1500)))
                chip = None
                if rng.random() < CHIPPED[species]:
                    while chip is None or chip in chips:
                        chip = "9820" + "".join(str(rng.randint(0, 9)) for _ in range(11))
                    chips.add(chip)
                insurer = rng.choice(INSURERS) if rng.random() < INSURED[species] else None
                lo, hi = GRAMS[species]
                pets.append(dict(owner=o, name=rng.choice(PET_NAMES), species=species,
                                 sex=rng.choice("FM"), born=born, died=None, chip=chip,
                                 insurer=insurer, grams=rng.uniform(lo, hi), drift=1.0))
        seen_pets = len(pets) - NEVER_SEEN
        by_home = {c: [] for c in range(1, len(CLINICS) + 1)}
        for p in range(1, seen_pets + 1):
            by_home[owner_home[pets[p - 1]["owner"] - 1]].append(p)

        def pick_pet(clinic, day):
            for _ in range(20):
                if rng.random() < 0.85:
                    local = by_home[clinic]
                    # the first fifth of a clinic's animals are its regulars
                    p = rng.choice(local[:len(local) // 5]) if rng.random() < 0.3 else rng.choice(local)
                else:
                    p = rng.randint(1, seen_pets)
                if pets[p - 1]["born"] < day:
                    return p
            return None

        # ---- appointments: each vet's diary, walked through the day ---------
        raw = []                   # dicts, given ids once sorted by booked_at

        def make(vet, clinic, grade, start, minutes, reason, earliest=None):
            """One appointment for the slot, or None if nobody has made it yet."""
            day = start.date()
            pet = pick_pet(clinic, day)
            if pet is None:
                return None
            species = pets[pet - 1]["species"]
            if species in ("bird", "reptile") and reason in ("dental", "vaccination"):
                reason = "checkup"
            if reason == "emergency":
                lead = 0
            elif reason == "checkup":
                lead = int(rng.triangular(0, 45, 10))
            elif reason == "vaccination":
                lead = int(rng.triangular(0, 60, 14))
            elif reason == "illness":
                lead = int(rng.triangular(0, 6, 1))
            elif reason == "injury":
                lead = int(rng.triangular(0, 3, 0))
            elif reason == "dental":
                lead = int(rng.triangular(3, 60, 21))
            else:
                lead = int(rng.triangular(5, 50, 14))
            if lead == 0:
                booked = start - timedelta(minutes=rng.randint(20, 150))
            else:
                booked = datetime.combine(day - timedelta(days=lead), datetime.min.time()) \
                    + timedelta(hours=rng.randint(8, 17), minutes=rng.randint(0, 59))
            if earliest is not None and booked <= earliest:
                booked = earliest + timedelta(minutes=rng.randint(5, 600))
                if booked >= start:
                    return None
            if booked > SNAPSHOT:
                return None
            return dict(pet=pet, vet=vet, clinic=clinic, booked=booked, start=start,
                        end=start + timedelta(minutes=minutes), reason=reason,
                        status=None, cancelled=None, weight=None)

        def settle(a):
            """Give a live appointment its status."""
            if a["start"].date() > RANGE_END:
                a["status"] = "booked"
            elif a["reason"] != "emergency" and rng.random() < 0.04:
                a["status"] = "no_show"
            else:
                a["status"] = "attended"

        for vet, (clinic, _, grade, _, hired, left) in enumerate(VETS, 1):
            _, _, opened, closed, _, saturdays, _ = CLINICS[clinic - 1]
            if date.fromisoformat(hired) > RANGE_END:
                continue               # has not started: no diary yet
            day = max(RANGE_START, date.fromisoformat(hired), date.fromisoformat(opened))
            stop = HORIZON
            if left:
                stop = min(stop, date.fromisoformat(left) + timedelta(days=1))
            while day < stop:
                weekday = day.weekday()
                if weekday == 6 or (weekday == 5 and not saturdays) or rng.random() < 0.07:
                    day += timedelta(days=1)
                    continue
                ahead = (day - RANGE_END).days
                p = FILL * WORKLOAD[grade] * (1.0 if ahead <= 0 else max(0.0, 0.8 - ahead / 60))
                t = datetime.combine(day, datetime.min.time()) + timedelta(hours=9, minutes=rng.choice([0, 0, 10, 20]))
                close = datetime.combine(day, datetime.min.time()) \
                    + (timedelta(hours=12, minutes=30) if weekday == 5 else timedelta(hours=17, minutes=30))
                todays = []
                while True:
                    reason = rng.choice(REASONS)
                    if reason == "surgery" and (grade == "graduate" or weekday == 5):
                        reason = "checkup"
                    if reason == "emergency" and ahead > 0:
                        reason = "illness"
                    minutes = rng.choice(MINUTES[reason])
                    if t + timedelta(minutes=minutes) > close:
                        break
                    if rng.random() > p:
                        t += timedelta(minutes=rng.choice([20, 30, 45, 60]))
                        continue
                    a = make(vet, clinic, grade, t, minutes, reason)
                    t += timedelta(minutes=minutes + rng.choice([0, 0, 0, 5, 10, 10, 20, 30]))
                    if a is None:
                        continue
                    # some are cancelled, and some of that time is given away again
                    if rng.random() < 0.09:
                        latest = min(a["start"] - timedelta(minutes=30), SNAPSHOT)
                        span = int((latest - a["booked"]).total_seconds() // 60)
                        if span > 60:
                            a["status"] = "cancelled"
                            a["cancelled"] = a["booked"] + timedelta(minutes=rng.randint(30, span))
                            raw.append(a)
                            if rng.random() < 0.55:
                                again_reason = rng.choice(["checkup", "illness", "illness", "injury", "vaccination"])
                                again_minutes = min(rng.choice(MINUTES[again_reason]),
                                                    int((a["end"] - a["start"]).total_seconds() // 60))
                                later = a["start"] + timedelta(minutes=rng.choice([0, 0, 0, 5, 10]))
                                if later + timedelta(minutes=again_minutes) > a["end"]:
                                    later = a["start"]
                                again = make(vet, clinic, grade, later, again_minutes, again_reason,
                                             earliest=a["cancelled"])
                                if again is not None:
                                    settle(again)
                                    raw.append(again)
                                    todays.append(again)
                            continue
                    settle(a)
                    raw.append(a)
                    todays.append(a)
                # now and then an emergency is squeezed in on top of a live one
                live = [a for a in todays if a["status"] == "attended"]
                if live and rng.random() < 0.009:
                    under = rng.choice(live)
                    start = under["start"] + timedelta(minutes=rng.choice([5, 10, 15]))
                    extra = make(vet, clinic, grade, start, rng.choice([30, 45]), "emergency")
                    if extra is not None:
                        extra["status"] = "attended"
                        raw.append(extra)
                day += timedelta(days=1)

        raw.sort(key=lambda a: (a["booked"], a["vet"], a["start"]))
        for i, a in enumerate(raw, 1):
            a["id"] = i

        # ---- weights: recorded at some visits, drifting from one to the next
        for a in sorted(raw, key=lambda a: a["start"]):
            if a["status"] != "attended" or rng.random() > WEIGHED[a["reason"]]:
                continue
            pet = pets[a["pet"] - 1]
            pet["drift"] *= rng.uniform(0.97, 1.035)
            age = (a["start"].date() - pet["born"]).days
            growth = 1.0 if age >= 365 else 0.25 + 0.75 * age / 365
            a["weight"] = _round(pet["grams"] * growth * pet["drift"], 1 if pet["species"] == "bird" else 10)

        # ---- some animals die, a few with an appointment still in the diary --
        last_seen = {}
        for a in raw:
            if a["start"] <= SNAPSHOT:
                d = a["start"].date()
                if a["pet"] not in last_seen or d > last_seen[a["pet"]]:
                    last_seen[a["pet"]] = d
        for p, seen in sorted(last_seen.items()):
            pet = pets[p - 1]
            age = (seen - pet["born"]).days
            if rng.random() < (0.11 if age > 3650 else 0.035 if age > 2200 else 0.008):
                died = seen + timedelta(days=rng.randint(0, 20))
                if died <= RANGE_END:
                    pet["died"] = died

        # an owner registers the day they first book, or was known before
        first_seen = {}
        for a in raw:
            first_seen.setdefault(pets[a["pet"] - 1]["owner"], a["booked"].date())
        for o, row in enumerate(owners, 1):
            if o in first_seen:
                registered = first_seen[o]
                if rng.random() < 0.3:
                    registered -= timedelta(days=rng.randint(30, 2500))
            else:
                registered = date(2019, 1, 1) + timedelta(days=rng.randint(0, 2700))
            row.append(_d(registered))
        with conn:
            conn.executemany(
                "INSERT INTO owners (name, town, email, plan, registered_on) VALUES (?,?,?,?,?)",
                owners)
            conn.executemany(
                "INSERT INTO pets (owner_id, name, species, sex, born_on, died_on, microchip, insurer)"
                " VALUES (?,?,?,?,?,?,?,?)",
                [(p["owner"], p["name"], p["species"], p["sex"], _d(p["born"]),
                  _d(p["died"]) if p["died"] else None, p["chip"], p["insurer"]) for p in pets])
            conn.executemany(
                "INSERT INTO appointments (appt_id, pet_id, vet_id, booked_at, starts_at, ends_at,"
                " reason, status, cancelled_at, weight_g) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [(a["id"], a["pet"], a["vet"], _t(a["booked"]), _t(a["start"]), _t(a["end"]),
                  a["reason"], a["status"], _t(a["cancelled"]) if a["cancelled"] else None,
                  a["weight"]) for a in raw])

        # ---- treatments and payments -----------------------------------------
        treatments, payments = [], []
        for a in raw:
            pet = pets[a["pet"] - 1]
            plan = owners[pet["owner"] - 1][3]
            factor = CLINICS[a["clinic"] - 1][4]
            reason = a["reason"]

            # a deposit when a surgery is booked
            deposit = 0
            if reason == "surgery":
                when = a["booked"] + timedelta(minutes=rng.randint(2, 12))
                if when <= SNAPSHOT:
                    deposit = DEPOSIT
                    payments.append((a["id"], when, deposit, "card"))
                    # cancelled two days or more ahead: the deposit goes back
                    if a["status"] == "cancelled" and a["start"] - a["cancelled"] >= timedelta(days=2):
                        back = a["cancelled"] + timedelta(minutes=rng.randint(5, 300))
                        if back <= SNAPSHOT:
                            payments.append((a["id"], back, -deposit, "card"))

            if a["status"] != "attended":
                continue

            def price(kind, base):
                cents = base * factor
                if kind == "consultation" and plan == "basic":
                    cents *= 0.8
                if kind in ("consultation", "vaccine") and plan == "plus":
                    cents *= 0.5
                return _round(cents, 50)

            lines = []             # (kind, qty, unit_cents)

            def add(kind, base, qty=1):
                lines.append((kind, qty, price(kind, base)))

            if reason == "checkup":
                if rng.random() >= 0.06:           # the rest are free re-checks
                    add("consultation", PRICE["consultation"])
                    if rng.random() < 0.25:
                        add("medication", rng.choice(MEDICATION), rng.randint(1, 3))
                    if rng.random() < 0.10:
                        add("test", rng.choice(TEST))
                    if rng.random() < 0.04 and pet["chip"]:
                        add("microchip", PRICE["microchip"])
            elif reason == "vaccination":
                add("vaccine", PRICE["vaccine"], 2 if rng.random() < 0.3 else 1)
                if rng.random() < 0.35:
                    add("consultation", PRICE["consultation"])
            elif reason == "illness":
                add("consultation", PRICE["consultation"])
                if rng.random() < 0.70:
                    add("medication", rng.choice(MEDICATION), rng.randint(1, 4))
                if rng.random() < 0.35:
                    add("test", rng.choice(TEST))
                if rng.random() < 0.10:
                    add("xray", rng.choice(XRAY))
            elif reason == "injury":
                add("consultation", PRICE["consultation"])
                if rng.random() < 0.55:
                    add("xray", rng.choice(XRAY))
                if rng.random() < 0.65:
                    add("medication", rng.choice(MEDICATION), rng.randint(1, 3))
            elif reason == "dental":
                add("dental", rng.choice(DENTAL))
                if rng.random() < 0.45:
                    add("medication", rng.choice(MEDICATION), rng.randint(1, 2))
                if rng.random() < 0.20:
                    add("xray", rng.choice(XRAY))
            elif reason == "surgery":
                add("surgery", rng.choice(SURGERY))
                if rng.random() < 0.80:
                    add("medication", rng.choice(MEDICATION), rng.randint(1, 3))
                if rng.random() < 0.50:
                    add("test", rng.choice(TEST))
            else:                                   # emergency
                add("consultation", PRICE["consultation"] * 1.8)
                if rng.random() < 0.60:
                    add("test", rng.choice(TEST))
                if rng.random() < 0.40:
                    add("xray", rng.choice(XRAY))
                if rng.random() < 0.70:
                    add("medication", rng.choice(MEDICATION), rng.randint(1, 4))
                if rng.random() < 0.15:
                    add("surgery", rng.choice(SURGERY))
            for kind, qty, unit in lines:
                treatments.append((a["id"], kind, qty, unit))
            bill = sum(qty * unit for _, qty, unit in lines)
            if bill == 0:
                continue

            at = a["end"] + timedelta(minutes=rng.randint(2, 15))
            how = rng.choice(["card"] * 15 + ["cash"] * 2 + ["transfer"] * 3)
            claim = pet["insurer"] and bill >= 20000 and reason in (
                "illness", "injury", "dental", "surgery", "emergency")
            paid_by_owner = 0
            if claim:
                # the insurer pays four fifths, weeks later, if it pays at all
                insured = _round(bill * 0.8, 100)
                owner_part = bill - insured - deposit
                if owner_part <= 0:
                    insured, owner_part = bill - deposit, 0
                if owner_part > 0 and rng.random() >= 0.03:
                    payments.append((a["id"], at, owner_part, how))
                    paid_by_owner = owner_part
                settled = datetime.combine(a["end"].date() + timedelta(days=rng.randint(6, 45)),
                                           datetime.min.time()) \
                    + timedelta(hours=rng.randint(10, 15), minutes=rng.randint(0, 59))
                if settled <= SNAPSHOT and rng.random() >= 0.03:
                    payments.append((a["id"], settled, insured, "insurance"))
            else:
                balance = bill - deposit
                if balance > 0 and rng.random() >= 0.045:
                    if rng.random() < 0.05 and balance > 4000:
                        part = _round(balance * rng.uniform(0.2, 0.6), 100)
                        payments.append((a["id"], at, part, "cash"))
                        payments.append((a["id"], at + timedelta(minutes=1), balance - part, "card"))
                        how = "card"
                    else:
                        payments.append((a["id"], at, balance, how))
                    paid_by_owner = balance
            # now and then one line of the bill is given back
            if paid_by_owner and rng.random() < 0.012:
                kind, qty, unit = rng.choice(lines)
                back = at + timedelta(days=rng.randint(2, 20), minutes=rng.randint(0, 400))
                if qty * unit <= paid_by_owner and back <= SNAPSHOT:
                    payments.append((a["id"], back, -qty * unit, how))

        treatments.sort(key=lambda t: t[0])
        payments.sort(key=lambda p: (p[1], p[0]))
        with conn:
            conn.executemany(
                "INSERT INTO treatments (appt_id, kind, qty, unit_cents) VALUES (?,?,?,?)", treatments)
            conn.executemany(
                "INSERT INTO payments (appt_id, paid_at, amount_cents, method) VALUES (?,?,?,?)",
                [(i, _t(at), c, m) for i, at, c, m in payments])
        # the sandbox copies this file into memory for every writable question,
        # so give back the space a re-seed leaves behind
        conn.execute("VACUUM")
    finally:
        conn.close()


def _counts():
    conn = db.connect()
    try:
        return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in TABLES}
    finally:
        conn.close()


if __name__ == "__main__":
    seed()
    for t, n in _counts().items():
        print(f"  {t:>12}: {n:>7}")
    print(f"\nseeded {db.DB_PATH}")
