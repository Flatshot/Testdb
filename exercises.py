"""Practice exercises: fifteen questions on the veterinary-clinics schema.

The second set on the vet schema (SEED 1416): six clinics, their vets,
the owners and their pets, the appointments in each vet's diary, the
treatments billed at a visit and the payments made against it. Nine
questions read and six change the data, the last three of them
procedures. Ten of the fifteen use a tool these tables have not met;
five bring back what the first set needed hints on -- the order of the
columns in an INSERT ... SELECT, closing both ends of a range of
timestamps, the overlap of two ranges, a total tested in HAVING -- in a
different task. The prompts name the tool but do not write the
statement. Clinics and their vets -- the two busiest vets at each
clinic by RANK over a partition, vets with no visit in a month by an
outer join that finds nothing, the appointments a power cut interrupted
by the overlap test. Owners and pets -- chipped and insured by species
with COUNT(column) and a percentage, an owner's pets on one line by
GROUP_CONCAT, dogs by age band with CASE. Money and time -- one week
day by day with both ends of the range closed, a clinic's billing as it
mounts up by a running total, owners who spent the most by a sum in
HAVING.

Changing rows, three single statements:

  * an UPDATE that swaps two values with CASE
  * an upsert: INSERT ... ON CONFLICT ... DO UPDATE
  * an INSERT ... SELECT of seven columns, with timestamps moved on

Procedures, three scripts of several steps. SQLite has no CREATE
PROCEDURE; what it has is a trigger body, which is stored and runs when
called, a script whose steps depend on each other, and a transaction,
whose steps stand or fall together:

  * an AFTER UPDATE trigger that refunds a cancelled appointment
  * a column added, filled, and kept right by an AFTER INSERT trigger
  * a sick vet's day: appointments moved, then the rest cancelled

Each writable question runs in a private in-memory copy of the database,
so nothing you write can reach the real file. The copy persists across
Runs of one question -- run an UPDATE, then a SELECT to see what it did --
and is discarded by Reset or by moving to another question, so no question
can depend on what another one wrote. Check answer always grades a FRESH
copy. The question's `probe_sql` then reads the result, and that is what
is compared with the reference. A `driver_sql`, where present, is what the
question itself runs AFTER your script.
"""

import sqlite3

_AGE = "(julianday('2026-09-30') - julianday(born_on)) / 365.25"
_BILL = ("FROM treatments t JOIN appointments a ON a.appt_id = t.appt_id"
         " JOIN pets p ON p.pet_id = a.pet_id JOIN owners o ON o.owner_id = p.owner_id"
         " WHERE a.starts_at >= '2026-01-01'")
_APPT = "INSERT INTO appointments (pet_id, vet_id, booked_at, starts_at, ends_at, reason, status) VALUES ("
_CANCEL = "UPDATE appointments SET status = 'cancelled', cancelled_at = "

EXERCISES = [
    # ====================================== 1 Clinics and their vets
    dict(
        id=1, ledger="Q1417", concept="TOPTWO", tier="1 - Clinics and their vets",
        title="The two busiest vets at each clinic",
        prompt=(
            "Count each vet's attended appointments that started in"
            " 2026 (status 'attended', starts_at from 2026-01-01)."
            " Then, clinic by clinic, keep the two vets with the most,"
            " with their place: 1 for the busiest at that clinic, 2"
            " for the next. A ranking window function, laid over the"
            " grouped query, numbers the vets in order of their"
            " counts, and PARTITION BY makes the numbering start"
            " again for each clinic. A window's result cannot be"
            " tested where it is made, so the test on the place goes"
            " in an outer query.\n\n"
            "Return: clinic, vet, visits, place -- two names and two"
            " numbers"
        ),
        solution=("SELECT clinic, vet, visits, place FROM (SELECT c.name AS clinic, v.name AS vet,"
                  " COUNT(*) AS visits, RANK() OVER (PARTITION BY c.clinic_id ORDER BY COUNT(*) DESC) AS place"
                  " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id"
                  " JOIN clinics c ON c.clinic_id = v.clinic_id"
                  " WHERE a.status = 'attended' AND a.starts_at >= '2026-01-01' GROUP BY v.vet_id)"
                  " WHERE place <= 2"),
        trap_sql=("SELECT clinic, vet, visits, place FROM (SELECT c.name AS clinic, v.name AS vet,"
                  " COUNT(*) AS visits, RANK() OVER (ORDER BY COUNT(*) DESC) AS place"
                  " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id"
                  " JOIN clinics c ON c.clinic_id = v.clinic_id"
                  " WHERE a.status = 'attended' AND a.starts_at >= '2026-01-01' GROUP BY v.vet_id)"
                  " WHERE place <= 2"),
        note="GROUP BY runs first and leaves one row per vet with a"
             " count. RANK() OVER (PARTITION BY the clinic ORDER BY"
             " COUNT(*) DESC) then numbers those rows from 1 inside"
             " each clinic, largest count first. The numbering exists"
             " only once the SELECT has run, so the whole thing"
             " becomes a subquery and place <= 2 is tested outside"
             " it. Without the PARTITION BY, the trap, there is one"
             " numbering for all 23 vets and the answer is the two"
             " busiest in the group, both at Riverside. RANK gives"
             " equal counts the same place and then skips;"
             " ROW_NUMBER never ties, and DENSE_RANK ties without"
             " skipping. Here no two of the leaders are level, so"
             " all three agree.",
        claims=[("twelve rows, two for each of the six clinics",
                 lambda rows, c: len(rows) == 12 and len({r[0] for r in rows}) == 6
                 and sorted(r[3] for r in rows) == [1] * 6 + [2] * 6),
                ("Priya Chandra leads Riverside with 508; Imran Qadir led Mill Lane with 228",
                 lambda rows, c: ("Riverside Vets", "Priya Chandra", 508, 1) in rows
                 and ("Mill Lane Vets", "Imran Qadir", 228, 1) in rows)],
    ),
    dict(
        id=2, ledger="Q1418", concept="IDLE", tier="1 - Clinics and their vets",
        title="Vets who saw nobody in September",
        prompt=(
            "Which vets had NO attended appointment that started in"
            " September 2026 -- from 2026-09-01 up to but not"
            " including 2026-10-01? Some have left, and one has not"
            " started. 'No matching row' is found by an outer join"
            " from the vets to the appointments, keeping the vets for"
            " whom the appointment side came back empty. What makes"
            " an appointment count -- its status and its month -- is"
            " part of the matching, so it belongs where the match is"
            " made.\n\n"
            "Return: vet_id, name, left_on"
        ),
        solution=("SELECT v.vet_id, v.name, v.left_on FROM vets v LEFT JOIN appointments a"
                  " ON a.vet_id = v.vet_id AND a.status = 'attended'"
                  " AND a.starts_at >= '2026-09-01' AND a.starts_at < '2026-10-01'"
                  " WHERE a.appt_id IS NULL"),
        trap_sql=("SELECT v.vet_id, v.name, v.left_on FROM vets v LEFT JOIN appointments a"
                  " ON a.vet_id = v.vet_id WHERE a.appt_id IS NULL"),
        note="The LEFT JOIN keeps every vet. A vet with September"
             " visits gets a row for each; a vet with none gets one"
             " row whose appointment columns are all NULL, and WHERE"
             " a.appt_id IS NULL keeps exactly those. The status and"
             " the dates are in the ON because they define what a"
             " match is. Leave them out, the trap, and the question"
             " becomes 'vets with no appointment of any kind, ever':"
             " one row, Zoe Abbott, who has not started. Move them to"
             " the WHERE and it is worse -- a.status = 'attended' and"
             " a.appt_id IS NULL can never both be true, so nothing"
             " comes back at all. NOT EXISTS says the same thing as"
             " this join and is often easier to read.",
        claims=[("five vets",
                 lambda rows, c: len(rows) == 5),
                ("three left when Mill Lane closed on 2026-04-30, one left in 2025, and Zoe Abbott has not left",
                 lambda rows, c: sorted(str(r[2]) for r in rows)
                 == ["2025-11-28", "2026-04-30", "2026-04-30", "2026-04-30", "None"]
                 and (25, "Zoe Abbott", None) in rows)],
    ),
    dict(
        id=3, ledger="Q1419", concept="POWERCUT", tier="1 - Clinics and their vets",
        title="The power cut at Hillcrest",
        prompt=(
            "Hillcrest (clinic 3) lost its power on 2026-03-10 from"
            " 10:15 until 11:30. Which attended appointments at that"
            " clinic were in progress at any moment during the cut?"
            " The cut is a range of time and so is each appointment,"
            " both half-open. An appointment that began before 10:15"
            " and was still going when the lights went out counts,"
            " exactly as one that began during the cut does. The"
            " overlap test again, this time against two fixed"
            " timestamps: each range starts before the other"
            " ends.\n\n"
            "Return: appt_id, vet, starts_at, ends_at -- vet is the"
            " vet's name"
        ),
        solution=("SELECT a.appt_id, v.name, a.starts_at, a.ends_at FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 3 AND a.status = 'attended'"
                  " AND a.starts_at < '2026-03-10 11:30' AND a.ends_at > '2026-03-10 10:15'"),
        trap_sql=("SELECT a.appt_id, v.name, a.starts_at, a.ends_at FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 3 AND a.status = 'attended'"
                  " AND a.starts_at >= '2026-03-10 10:15' AND a.starts_at < '2026-03-10 11:30'"),
        note="An appointment touches the cut when it starts before"
             " the cut ends AND ends after the cut starts: starts_at"
             " < '2026-03-10 11:30' and ends_at > '2026-03-10 10:15'."
             " Each end of the appointment is compared with the"
             " OPPOSITE end of the cut. Four appointments pass. The"
             " trap compares starts_at with both ends, which asks"
             " whether the appointment BEGAN during the cut, and"
             " loses Kwame Kuffour's 10:05, already ten minutes in"
             " when the power went. It is the mistake of cancelling"
             " only the bookings that arrive during a closure, and of"
             " testing only where a new appointment starts. If a"
             " range question uses the same column twice, it is"
             " probably wrong.",
        claims=[("four appointments",
                 lambda rows, c: len(rows) == 4),
                ("one had begun at 10:05, before the cut: appointment 14972, Kwame Kuffour",
                 lambda rows, c: (14972, "Kwame Kuffour", "2026-03-10 10:05", "2026-03-10 10:50") in rows
                 and sum(r[2] < "2026-03-10 10:15" for r in rows) == 1)],
    ),
    # ================================================ 2 Owners and pets
    dict(
        id=4, ledger="Q1420", concept="INSURED", tier="2 - Owners and pets",
        title="Chipped and insured, by species",
        prompt=(
            "For each species: how many pets there are, how many have"
            " a microchip, how many are insured, and the insured as a"
            " percentage of the species, rounded to one decimal"
            " place. microchip and insurer are NULL for a pet that"
            " has none, and COUNT of a column counts only the rows"
            " where it is not NULL, so no WHERE and no CASE is"
            " needed. Dividing one whole number by another throws the"
            " fraction away; make one side a decimal first.\n\n"
            "Return: species, pets, chipped, insured, pct_insured"
        ),
        solution=("SELECT species, COUNT(*), COUNT(microchip), COUNT(insurer),"
                  " ROUND(100.0 * COUNT(insurer) / COUNT(*), 1) FROM pets GROUP BY species"),
        trap_sql=("SELECT species, COUNT(*), COUNT(microchip), COUNT(insurer),"
                  " ROUND(100 * COUNT(insurer) / COUNT(*), 1) FROM pets GROUP BY species"),
        note="COUNT(*) counts rows; COUNT(microchip) counts the rows"
             " where microchip has a value. Three counts side by side"
             " from one pass over the table, each ignoring a"
             " different set of NULLs. The percentage is where it"
             " goes wrong quietly: 100 * 604 / 1766 is all whole"
             " numbers, SQLite divides them as whole numbers and"
             " gets 34, and ROUND(34, 1) is 34.0 -- the rounding"
             " happened in the division, before ROUND saw anything."
             " 100.0 makes the multiplication a decimal and the"
             " division follows: 34.2. The trap is right for birds"
             " and reptiles, at 0.0, and out by up to nearly a whole"
             " point for the rest.",
        claims=[("five species; 1,766 dogs, 1,618 chipped, 604 insured, 34.2 per cent",
                 lambda rows, c: len(rows) == 5 and ("dog", 1766, 1618, 604, 34.2) in rows),
                ("no bird or reptile is chipped or insured; rabbits are 7.6 per cent insured",
                 lambda rows, c: ("bird", 142, 0, 0, 0.0) in rows and ("reptile", 110, 0, 0, 0.0) in rows
                 and ("rabbit", 328, 28, 25, 7.6) in rows)],
    ),
    dict(
        id=5, ledger="Q1421", concept="NAMES", tier="2 - Owners and pets",
        title="Four pets on one line",
        prompt=(
            "For each owner with exactly four LIVING pets (died_on is"
            " NULL), give the owner and the four names as ONE piece"
            " of text: in alphabetical order, separated by a comma"
            " and a space, like 'Finn, Rolo, Shadow, Toffee'."
            " GROUP_CONCAT is an aggregate that glues a group's"
            " values together. It takes the separator as a second"
            " argument, and an ORDER BY written inside its brackets,"
            " after the arguments, decides the order they are glued"
            " in. Two pets of one owner may share a name; both"
            " appear.\n\n"
            "Return: owner_id, name, pet_names -- name is the owner's"
        ),
        solution=("SELECT o.owner_id, o.name, GROUP_CONCAT(p.name, ', ' ORDER BY p.name) FROM owners o"
                  " JOIN pets p ON p.owner_id = o.owner_id WHERE p.died_on IS NULL"
                  " GROUP BY o.owner_id HAVING COUNT(*) = 4"),
        trap_sql=("SELECT o.owner_id, o.name, GROUP_CONCAT(p.name, ', ') FROM owners o"
                  " JOIN pets p ON p.owner_id = o.owner_id WHERE p.died_on IS NULL"
                  " GROUP BY o.owner_id HAVING COUNT(*) = 4"),
        note="SUM and COUNT boil a group down to a number;"
             " GROUP_CONCAT boils it down to a text, here four names"
             " with ', ' between them. Like any aggregate it sits"
             " beside GROUP BY, and HAVING COUNT(*) = 4 picks the"
             " groups. What it does NOT promise is an order: without"
             " the ORDER BY inside the brackets, the trap, the names"
             " come out in whatever order the rows were read, which"
             " for Matteo Iqbal is 'Toffee, Shadow, Rolo, Finn'. The"
             " ORDER BY at the end of a query sorts rows of the"
             " result and cannot reach inside a text that is already"
             " built. The separator is exact too: ',' and ', ' are"
             " different answers.",
        claims=[("69 owners",
                 lambda rows, c: len(rows) == 69),
                ("Matteo Iqbal, owner 71: 'Finn, Rolo, Shadow, Toffee'",
                 lambda rows, c: (71, "Matteo Iqbal", "Finn, Rolo, Shadow, Toffee") in rows),
                ("Umar Metcalfe, owner 118, has two called Coco",
                 lambda rows, c: (118, "Umar Metcalfe", "Coco, Coco, Luna, Rex") in rows)],
    ),
    dict(
        id=6, ledger="Q1422", concept="AGES", tier="2 - Owners and pets",
        title="Puppies, adults and seniors",
        prompt=(
            "Put every LIVING dog into an age band as of 2026-09-30:"
            " 'puppy' if it is under 1 year old, 'adult' from 1 year"
            " to under 8, 'senior' at 8 or more. Age in years is the"
            " number of days from born_on to 2026-09-30, by"
            " julianday, divided by 365.25. For each band give the"
            " number of dogs and how many of them are insured. A CASE"
            " expression makes the band, and it can be grouped by."
            " CASE takes the FIRST branch that is true, so the order"
            " of the branches is part of the answer.\n\n"
            "Return: band, dogs, insured"
        ),
        solution=("SELECT CASE WHEN " + _AGE + " < 1 THEN 'puppy' WHEN " + _AGE + " < 8 THEN 'adult'"
                  " ELSE 'senior' END, COUNT(*), COUNT(insurer) FROM pets"
                  " WHERE species = 'dog' AND died_on IS NULL GROUP BY 1"),
        trap_sql=("SELECT CASE WHEN " + _AGE + " >= 1 THEN 'adult' WHEN " + _AGE + " >= 8 THEN 'senior'"
                  " ELSE 'puppy' END, COUNT(*), COUNT(insurer) FROM pets"
                  " WHERE species = 'dog' AND died_on IS NULL GROUP BY 1"),
        note="The CASE is worked out for every dog and GROUP BY 1"
             " groups by its result, so three bands come from a"
             " column that holds only birthdays. The branches are"
             " tried in order and the first true one wins, which is"
             " what lets the second branch say only '< 8': anything"
             " that reaches it is already 1 or more. The trap asks"
             " '>= 1' first. Every dog of 8 or more is also 1 or"
             " more, so it is called an adult and the 'senior' branch"
             " is never reached: 1,702 adults, no seniors, and no"
             " error. With thresholds going up, test with <, smallest"
             " first; going down, with >=, largest first. Only 13"
             " living dogs are under a year old.",
        claims=[("three bands, 1,715 living dogs",
                 lambda rows, c: len(rows) == 3 and sum(r[1] for r in rows) == 1715),
                ("13 puppies, 1,115 adults, 587 seniors; 192 of the seniors are insured",
                 lambda rows, c: sorted(rows) == [("adult", 1115, 393), ("puppy", 13, 2), ("senior", 587, 192)])],
    ),
    # ================================================ 3 Money and time
    dict(
        id=7, ledger="Q1423", concept="WEEK", tier="3 - Money and time",
        title="One week at Riverside, day by day",
        prompt=(
            "Riverside (clinic 1) opens Monday to Saturday. For the"
            " week of Monday 2026-03-09 to Saturday 2026-03-14, both"
            " days included, give each day's number of attended"
            " appointments at that clinic and the number of different"
            " vets who had one. starts_at is a timestamp: 'on or"
            " before the 14th' written against the bare date leaves"
            " out everything that happened ON the 14th, because"
            " '2026-03-14 09:00' sorts after '2026-03-14'. Close the"
            " far end of the range so that the whole of Saturday is"
            " inside it.\n\n"
            "Return: day, visits, vets -- day is the date part of"
            " starts_at"
        ),
        solution=("SELECT date(a.starts_at), COUNT(*), COUNT(DISTINCT a.vet_id) FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 1 AND a.status = 'attended'"
                  " AND a.starts_at >= '2026-03-09' AND a.starts_at < '2026-03-15' GROUP BY 1"),
        trap_sql=("SELECT date(a.starts_at), COUNT(*), COUNT(DISTINCT a.vet_id) FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 1 AND a.status = 'attended'"
                  " AND a.starts_at BETWEEN '2026-03-09' AND '2026-03-14' GROUP BY 1"),
        note="A range of timestamps is closed with 'less than the"
             " day AFTER the last one': starts_at >= '2026-03-09' AND"
             " starts_at < '2026-03-15'. Both ends are stated, and"
             " the far one works whatever the time of day. BETWEEN"
             " '2026-03-09' AND '2026-03-14', the trap, stops at the"
             " text '2026-03-14', and every timestamp on that day is"
             " longer and so sorts after it: five rows, and"
             " Saturday's seven appointments are gone. The near end"
             " is safe only because '2026-03-09 09:00' sorts after"
             " '2026-03-09'. date(starts_at) BETWEEN the two dates"
             " would also be right, at the cost of working date()"
             " out for every row in the table.",
        claims=[("six days, 67 appointments",
                 lambda rows, c: len(rows) == 6 and sum(r[1] for r in rows) == 67),
                ("Saturday the 14th had 7, shared by 4 vets; Tuesday was busiest with 14",
                 lambda rows, c: ("2026-03-14", 7, 4) in rows and ("2026-03-10", 14, 5) in rows
                 and max(r[1] for r in rows) == 14)],
    ),
    dict(
        id=8, ledger="Q1424", concept="RUNNING", tier="3 - Money and time",
        title="Old Forge's billing as it mounts up",
        prompt=(
            "Old Forge Vets (clinic 5) opened in October 2025. For"
            " each month since, written 'YYYY-MM' from the"
            " appointment's starts_at, give what the clinic billed --"
            " the sum of qty times unit_cents over its treatments --"
            " and the running total: that month and every month"
            " before it added together. A window SUM with an ORDER BY"
            " in its OVER adds up everything from the first row to"
            " the current one, and it can be laid over a grouped"
            " query: a SUM of the group's SUM.\n\n"
            "Return: month, billed_cents, running_cents"
        ),
        solution=("SELECT strftime('%Y-%m', a.starts_at), SUM(t.qty * t.unit_cents),"
                  " SUM(SUM(t.qty * t.unit_cents)) OVER (ORDER BY strftime('%Y-%m', a.starts_at))"
                  " FROM treatments t JOIN appointments a ON a.appt_id = t.appt_id"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 5 GROUP BY 1"),
        trap_sql=("SELECT strftime('%Y-%m', a.starts_at), SUM(t.qty * t.unit_cents),"
                  " SUM(SUM(t.qty * t.unit_cents)) OVER ()"
                  " FROM treatments t JOIN appointments a ON a.appt_id = t.appt_id"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 5 GROUP BY 1"),
        note="GROUP BY makes twelve rows, one a month, each with its"
             " SUM. The window then runs over those twelve: the inner"
             " SUM belongs to the GROUP BY, the outer one to the"
             " OVER. With ORDER BY in the OVER, the window for each"
             " row reaches from the first month to that one, so the"
             " figure grows down the page and the last row is the"
             " grand total, 19,114,900. Take the ORDER BY out, the"
             " trap, and the window is the whole result for every"
             " row: the grand total twelve times, a share-of-total"
             " column and not a running one. One word decides which."
             " strftime('%Y-%m', ...) sorts correctly as text, which"
             " is why the year comes first.",
        claims=[("twelve months, October 2025 to September 2026",
                 lambda rows, c: len(rows) == 12 and min(r[0] for r in rows) == "2025-10"
                 and max(r[0] for r in rows) == "2026-09"),
                ("November 2025 billed 1,346,100, bringing the total to 2,498,150",
                 lambda rows, c: ("2025-11", 1346100, 2498150) in rows),
                ("by September 2026 the running total is 19,114,900",
                 lambda rows, c: [r[2] for r in rows if r[0] == "2026-09"] == [19114900])],
    ),
    dict(
        id=9, ledger="Q1425", concept="BIGSPEND", tier="3 - Money and time",
        title="The owners with the biggest bills this year",
        prompt=(
            "Which owners were billed more than 400,000 cents in all"
            " for appointments that started in 2026 -- every"
            " treatment of every one of their pets added together?"
            " The owner is three joins from the money: a treatment"
            " knows its appointment, the appointment its pet, the pet"
            " its owner. The test is on an owner's total, a whole"
            " group, so it belongs in HAVING, and the group is the"
            " OWNER: an owner whose two pets cost 250,000 each"
            " qualifies, though neither pet does.\n\n"
            "Return: owner_id, name, billed_cents"
        ),
        solution=("SELECT o.owner_id, o.name, SUM(t.qty * t.unit_cents) " + _BILL
                  + " GROUP BY o.owner_id HAVING SUM(t.qty * t.unit_cents) > 400000"),
        trap_sql=("SELECT o.owner_id, o.name, SUM(t.qty * t.unit_cents) " + _BILL
                  + " GROUP BY o.owner_id, p.pet_id HAVING SUM(t.qty * t.unit_cents) > 400000"),
        note="Three joins bring every 2026 treatment line together"
             " with its owner; GROUP BY o.owner_id folds them into"
             " one row an owner; HAVING keeps the rows whose total"
             " passes. The joins run in a straight line from child to"
             " parent, so nothing is counted twice. The trap adds"
             " the pet to the GROUP BY. That makes a group for each"
             " pet, the HAVING tests each pet's total, and an owner"
             " appears only if a single animal cost that much -- and"
             " would appear twice if two did. What you group by is"
             " what the test is about. No single line of any bill"
             " reaches 400,000, so a WHERE on the row would find"
             " nothing at all.",
        claims=[("seven owners",
                 lambda rows, c: len(rows) == 7),
                ("each of them over 400,000 cents",
                 lambda rows, c: min(r[2] for r in rows) > 400000)],
    ),
    # ================================================= 4 Changing rows
    dict(
        id=10, ledger="Q1426", concept="SWAP", tier="4 - Changing rows",
        kind="script",
        title="Two insurers entered the wrong way round",
        prompt=(
            "At registration in Settle the two commonest insurers"
            " were mixed up. For every pet whose OWNER's town is"
            " 'Settle': a pet recorded with 'Petsure' is really with"
            " 'Tailwind', and a pet recorded with 'Tailwind' is"
            " really with 'Petsure'. Pets with 'Fourpaws' or with no"
            " insurer are correct as they stand, and so is every pet"
            " elsewhere. In ONE UPDATE: a CASE on the right of SET"
            " decides each row's new value from its old one. Two"
            " UPDATEs, one after the other, cannot do a swap. Mind"
            " what a CASE gives a row that none of its branches"
            " names.\n\n"
            "Checked: pets by insurer, for Settle and for everywhere"
            " else: how many, and the sum of their pet_ids"
        ),
        solution=("UPDATE pets SET insurer = CASE insurer WHEN 'Petsure' THEN 'Tailwind'\n"
                  "                                  WHEN 'Tailwind' THEN 'Petsure'\n"
                  "                                  ELSE insurer END\n"
                  "WHERE owner_id IN (SELECT owner_id FROM owners WHERE town = 'Settle');"),
        trap_sql=("UPDATE pets SET insurer = 'Tailwind'\n"
                  "WHERE insurer = 'Petsure' AND owner_id IN (SELECT owner_id FROM owners WHERE town = 'Settle');\n"
                  "UPDATE pets SET insurer = 'Petsure'\n"
                  "WHERE insurer = 'Tailwind' AND owner_id IN (SELECT owner_id FROM owners WHERE town = 'Settle');"),
        probe_sql=("SELECT o.town = 'Settle', p.insurer, COUNT(*), SUM(p.pet_id) FROM pets p"
                   " JOIN owners o ON o.owner_id = p.owner_id GROUP BY 1, 2"),
        note="An UPDATE reads each row's OLD values and writes its"
             " new ones, row by row, so within one statement a"
             " Petsure pet becomes Tailwind and a Tailwind pet"
             " becomes Petsure and neither sees the other's change."
             " Two statements cannot do it: the trap moves the 65"
             " Petsure pets to Tailwind, and then the second UPDATE"
             " moves all 103 Tailwind pets -- the 38 real ones and"
             " the 65 just arrived -- to Petsure. Nobody is left with"
             " Tailwind. The ELSE insurer matters as much: a CASE"
             " with no ELSE gives NULL to anything it does not name,"
             " and the sixteen Fourpaws pets in Settle would silently"
             " lose their insurer. A WHERE insurer IN ('Petsure',"
             " 'Tailwind') would protect them too.",
        claims=[("in Settle 65 pets are now with Tailwind and 38 with Petsure",
                 lambda rows, c: [r[2] for r in rows if r[:2] == (1, "Tailwind")] == [65]
                 and [r[2] for r in rows if r[:2] == (1, "Petsure")] == [38]),
                ("Settle's 16 Fourpaws pets and 282 uninsured ones are as they were, and so is everywhere else",
                 lambda rows, c: [r[2] for r in rows if r[:2] == (1, "Fourpaws")] == [16]
                 and [r[2] for r in rows if r[:2] == (1, None)] == [282]
                 and [r[2] for r in rows if r[:2] == (0, "Petsure")] == [426]
                 and [r[2] for r in rows if r[:2] == (0, "Tailwind")] == [268])],
    ),
    dict(
        id=11, ledger="Q1427", concept="UPSERT", tier="4 - Changing rows",
        kind="script",
        title="A clinic moves, and a clinic opens",
        prompt=(
            "Head office sends two lines, each a clinic's name, its"
            " town and an opening date: ('Old Forge Vets',"
            " 'Northallerton', '2026-10-12') and ('Dale End Vets',"
            " 'Grassington', '2026-10-12'). The rule: if no clinic"
            " has that name, add it. If one has, it has MOVED -- set"
            " its town to the new one and leave everything else"
            " about it, its opened_on included, as it was. The name"
            " column of clinics is UNIQUE. One INSERT of both rows"
            " with an ON CONFLICT clause that says what to do"
            " instead when a row collides: inside DO UPDATE, the row"
            " that was refused is called excluded.\n\n"
            "Checked: every clinic's id, name, town and opened_on"
        ),
        solution=("INSERT INTO clinics (name, town, opened_on)\n"
                  "VALUES ('Old Forge Vets', 'Northallerton', '2026-10-12'),\n"
                  "       ('Dale End Vets', 'Grassington', '2026-10-12')\n"
                  "ON CONFLICT (name) DO UPDATE SET town = excluded.town;"),
        trap_sql=("INSERT OR IGNORE INTO clinics (name, town, opened_on)\n"
                  "VALUES ('Old Forge Vets', 'Northallerton', '2026-10-12'),\n"
                  "       ('Dale End Vets', 'Grassington', '2026-10-12');"),
        probe_sql="SELECT clinic_id, name, town, opened_on FROM clinics",
        note="An upsert is an INSERT with a plan B. ON CONFLICT"
             " (name) names the unique column that might collide, and"
             " DO UPDATE SET town = excluded.town says what to do to"
             " the row ALREADY THERE: take the town from the row that"
             " was refused, and nothing else. Old Forge keeps its id,"
             " its three vets and its 2025 opening date and moves to"
             " Northallerton; Dale End, colliding with nothing, is"
             " inserted as clinic 7. The trap, INSERT OR IGNORE,"
             " throws a colliding row away: Dale End goes in and Old"
             " Forge stays in Thirsk, without a word. INSERT OR"
             " REPLACE would be louder -- it deletes the old row"
             " first, and the foreign key from vets stops it. The"
             " conflict target has to be a column with a UNIQUE or"
             " PRIMARY KEY on it.",
        claims=[("seven clinics; Old Forge Vets is still clinic 5, opened 2025-10-01, now in Northallerton",
                 lambda rows, c: len(rows) == 7 and (5, "Old Forge Vets", "Northallerton", "2025-10-01") in rows),
                ("Dale End Vets is clinic 7, in Grassington, opening 2026-10-12",
                 lambda rows, c: (7, "Dale End Vets", "Grassington", "2026-10-12") in rows)],
    ),
    dict(
        id=12, ledger="Q1428", concept="FOLLOWUP", tier="4 - Changing rows",
        kind="script",
        title="A check-up two weeks after surgery",
        prompt=(
            "Every animal that had surgery in the week of Monday"
            " 2026-09-21 to Friday 2026-09-25 (status 'attended',"
            " reason 'surgery', both days included) gets a follow-up."
            " Insert one appointment for each: the same pet and vet,"
            " booked_at '2026-09-30 17:00', starting exactly 14 days"
            " after the surgery started, at the same time of day, and"
            " ending 20 minutes later, reason 'checkup', status"
            " 'booked'. An INSERT ... SELECT fills the columns BY"
            " POSITION, first to first. datetime() adds seconds to"
            " its answer; strftime with '%Y-%m-%d %H:%M' takes the"
            " same '+14 days' modifiers and keeps the table's"
            " format.\n\n"
            "Checked: the appointments booked at 17:00 that day, by"
            " date: how many, sums of pet and vet ids, first start,"
            " last end, minutes, checkups booked"
        ),
        solution=("INSERT INTO appointments (pet_id, vet_id, booked_at, starts_at, ends_at, reason, status)\n"
                  "SELECT pet_id, vet_id, '2026-09-30 17:00',\n"
                  "       strftime('%Y-%m-%d %H:%M', starts_at, '+14 days'),\n"
                  "       strftime('%Y-%m-%d %H:%M', starts_at, '+14 days', '+20 minutes'),\n"
                  "       'checkup', 'booked'\n"
                  "FROM appointments\n"
                  "WHERE status = 'attended' AND reason = 'surgery'\n"
                  "  AND starts_at >= '2026-09-21' AND starts_at < '2026-09-26';"),
        trap_sql=("INSERT INTO appointments (pet_id, vet_id, booked_at, starts_at, ends_at, reason, status)\n"
                  "SELECT pet_id, vet_id, '2026-09-30 17:00',\n"
                  "       strftime('%Y-%m-%d %H:%M', starts_at, '+14 days'),\n"
                  "       strftime('%Y-%m-%d %H:%M', starts_at, '+14 days', '+20 minutes'),\n"
                  "       'checkup', 'booked'\n"
                  "FROM appointments\n"
                  "WHERE status = 'attended' AND reason = 'surgery'\n"
                  "  AND starts_at BETWEEN '2026-09-21' AND '2026-09-25';"),
        probe_sql=("SELECT date(starts_at), COUNT(*), SUM(pet_id), SUM(vet_id), MIN(starts_at), MAX(ends_at),"
                   " SUM((strftime('%s', ends_at) - strftime('%s', starts_at)) / 60),"
                   " SUM(reason = 'checkup' AND status = 'booked')"
                   " FROM appointments WHERE booked_at = '2026-09-30 17:00' GROUP BY 1"),
        note="Seven columns are named after INSERT INTO and seven"
             " values come back from the SELECT, and they are paired"
             " by position, not by name: swap two and the statement"
             " still runs, with a vet's id in the pet column or the"
             " status where the reason belongs. Read the two lists"
             " side by side before running it. The times come from"
             " strftime('%Y-%m-%d %H:%M', starts_at, '+14 days'),"
             " which moves the timestamp on and writes it in the"
             " table's own sixteen characters; datetime() would add"
             " ':00' and the rows would no longer sort or compare"
             " with the others. Fourteen surgeries qualify. The trap"
             " ends the week with BETWEEN ... AND '2026-09-25' and"
             " loses Friday's surgery, the timestamp-against-a-date"
             " slip again: thirteen follow-ups.",
        claims=[("fourteen follow-ups, on the five days from 2026-10-05 to 2026-10-09",
                 lambda rows, c: sum(r[1] for r in rows) == 14
                 and sorted(r[0] for r in rows) == ["2026-10-05", "2026-10-06", "2026-10-07",
                                                    "2026-10-08", "2026-10-09"]),
                ("each is a booked check-up of 20 minutes; Friday the 9th has one",
                 lambda rows, c: all(r[6] == 20 * r[1] and r[7] == r[1] for r in rows)
                 and [r[1] for r in rows if r[0] == "2026-10-09"] == [1])],
    ),
    # ==================================================== 5 Procedures
    dict(
        id=13, ledger="Q1429", concept="REFUND", tier="5 - Procedures",
        kind="script",
        title="Cancel in good time and the money goes back",
        prompt=(
            "Make refunds automatic. Create a trigger that fires"
            " AFTER UPDATE OF status ON appointments. When an"
            " appointment goes from 'booked' to 'cancelled', and it"
            " was cancelled AT LEAST 48 hours before it was due to"
            " start (starts_at less cancelled_at, by julianday, is 2"
            " or more), and money has been paid on it (its payments"
            " sum to more than 0), the trigger inserts one payment"
            " that gives it all back: minus that sum, method 'card',"
            " paid_at the cancelled_at. Otherwise it does nothing."
            " OLD and NEW are the row before and after the change,"
            " and a WHEN clause holds the conditions. The question"
            " then pays 20,000 more on one surgery and cancels"
            " five appointments.\n\n"
            "Checked: every payment on the five test appointments"
        ),
        solution=("CREATE TRIGGER refund_on_cancel AFTER UPDATE OF status ON appointments\n"
                  "WHEN NEW.status = 'cancelled' AND OLD.status = 'booked'\n"
                  "  AND julianday(NEW.starts_at) - julianday(NEW.cancelled_at) >= 2\n"
                  "  AND (SELECT SUM(amount_cents) FROM payments WHERE appt_id = NEW.appt_id) > 0\n"
                  "BEGIN\n"
                  "  INSERT INTO payments (appt_id, paid_at, amount_cents, method)\n"
                  "  VALUES (NEW.appt_id, NEW.cancelled_at,\n"
                  "          -(SELECT SUM(amount_cents) FROM payments WHERE appt_id = NEW.appt_id), 'card');\n"
                  "END;"),
        trap_sql=("CREATE TRIGGER refund_on_cancel AFTER UPDATE OF status ON appointments\n"
                  "WHEN NEW.status = 'cancelled' AND OLD.status = 'booked'\n"
                  "  AND (SELECT SUM(amount_cents) FROM payments WHERE appt_id = NEW.appt_id) > 0\n"
                  "BEGIN\n"
                  "  INSERT INTO payments (appt_id, paid_at, amount_cents, method)\n"
                  "  VALUES (NEW.appt_id, NEW.cancelled_at,\n"
                  "          -(SELECT SUM(amount_cents) FROM payments WHERE appt_id = NEW.appt_id), 'card');\n"
                  "END;"),
        driver_sql=("INSERT INTO payments (appt_id, paid_at, amount_cents, method)"
                    " VALUES (22922, '2026-09-30 19:00', 20000, 'transfer');\n"
                    + _CANCEL + "'2026-09-30 19:30' WHERE appt_id = 23006;\n"
                    + _CANCEL + "'2026-09-30 19:30' WHERE appt_id = 23108;\n"
                    + _CANCEL + "'2026-09-30 19:30' WHERE appt_id = 22922;\n"
                    + _CANCEL + "'2026-09-30 19:30' WHERE appt_id = 22776;\n"
                    + _CANCEL + "'2026-09-30 09:00' WHERE appt_id = 22992;"),
        probe_sql=("SELECT appt_id, paid_at, amount_cents, method FROM payments"
                   " WHERE appt_id IN (23006, 23108, 22922, 22776, 22992)"),
        note="AFTER UPDATE OF status runs the trigger whenever an"
             " UPDATE touches that column, and the WHEN decides"
             " whether the body runs: the change is booked to"
             " cancelled, there are two days or more to go, and there"
             " is money to return. The body is one INSERT whose"
             " amount is worked out from the payments already there,"
             " so it refunds whatever was paid: 5,000 for a plain"
             " deposit and 25,000 for the surgery that had paid"
             " 20,000 on top. Of the five cancellations, 23006 is"
             " for tomorrow morning and keeps its deposit; 23108 and"
             " 22922 are days away and are refunded; 22776 is a"
             " check-up with nothing paid; and 22992 was cancelled"
             " exactly 48 hours ahead, which 'at least' includes."
             " The trap leaves out the 48-hour test and refunds"
             " 23006 as well. A rule in a trigger applies whoever"
             " makes the change, from whatever program.",
        claims=[("three refunds: 5,000 on 23108, 25,000 on 22922 and 5,000 on 22992",
                 lambda rows, c: sorted((r[0], r[2]) for r in rows if r[2] < 0)
                 == [(22922, -25000), (22992, -5000), (23108, -5000)]),
                ("23006, cancelled the evening before, keeps its deposit, and 22776 has no payment at all",
                 lambda rows, c: [r[2] for r in rows if r[0] == 23006] == [5000]
                 and not [r for r in rows if r[0] == 22776]),
                ("each refund is by card and timed at the cancellation",
                 lambda rows, c: all(r[3] == "card" and r[1] in ("2026-09-30 19:30", "2026-09-30 09:00")
                                     for r in rows if r[2] < 0))],
    ),
    dict(
        id=14, ledger="Q1430", concept="SEEN", tier="5 - Procedures",
        kind="script",
        title="When was each pet last seen?",
        prompt=(
            "Three steps. Add a column last_seen to pets with ALTER"
            " TABLE ... ADD COLUMN; it holds a date as text and"
            " starts NULL. Fill it: for each pet the latest DATE on"
            " which it had an attended appointment (the date part of"
            " starts_at), left NULL for a pet never seen. Then keep"
            " it right: a trigger AFTER INSERT ON appointments that,"
            " when the new appointment is 'attended', sets that"
            " pet's last_seen to the new appointment's date -- but"
            " only if the pet has no last_seen yet or the new date is"
            " LATER. Paper records get typed in late, and an old"
            " visit must not move the date backwards. The question"
            " then inserts four appointments.\n\n"
            "Checked: pets, how many have a last_seen and the latest;"
            " and the last_seen of pets 5, 7, 8 and 3600"
        ),
        solution=("ALTER TABLE pets ADD COLUMN last_seen TEXT;\n"
                  "UPDATE pets SET last_seen =\n"
                  "  (SELECT MAX(date(a.starts_at)) FROM appointments a\n"
                  "   WHERE a.pet_id = pets.pet_id AND a.status = 'attended');\n"
                  "CREATE TRIGGER pets_last_seen AFTER INSERT ON appointments\n"
                  "WHEN NEW.status = 'attended'\n"
                  "BEGIN\n"
                  "  UPDATE pets SET last_seen = date(NEW.starts_at)\n"
                  "  WHERE pet_id = NEW.pet_id\n"
                  "    AND (last_seen IS NULL OR last_seen < date(NEW.starts_at));\n"
                  "END;"),
        trap_sql=("ALTER TABLE pets ADD COLUMN last_seen TEXT;\n"
                  "UPDATE pets SET last_seen =\n"
                  "  (SELECT MAX(date(a.starts_at)) FROM appointments a\n"
                  "   WHERE a.pet_id = pets.pet_id AND a.status = 'attended');\n"
                  "CREATE TRIGGER pets_last_seen AFTER INSERT ON appointments\n"
                  "WHEN NEW.status = 'attended'\n"
                  "BEGIN\n"
                  "  UPDATE pets SET last_seen = date(NEW.starts_at)\n"
                  "  WHERE pet_id = NEW.pet_id;\n"
                  "END;"),
        driver_sql=(_APPT + "5, 3, '2026-09-30 17:00', '2026-09-30 17:30', '2026-09-30 17:50', 'illness', 'attended');\n"
                    + _APPT + "3600, 3, '2026-09-30 17:00', '2026-09-30 17:50', '2026-09-30 18:10', 'checkup',"
                    " 'attended');\n"
                    + _APPT + "8, 3, '2025-03-03 09:00', '2025-03-03 10:00', '2025-03-03 10:20', 'checkup',"
                    " 'attended');\n"
                    + _APPT + "7, 3, '2026-09-30 17:00', '2026-10-12 10:00', '2026-10-12 10:20', 'checkup',"
                    " 'booked');"),
        probe_sql=("SELECT 'all', COUNT(*), COUNT(last_seen), MAX(last_seen) FROM pets"
                   " UNION ALL SELECT 'pet', pet_id, last_seen, NULL FROM pets WHERE pet_id IN (5, 7, 8, 3600)"),
        note="The column is added empty, filled once from history by"
             " a correlated subquery -- MAX over no rows is NULL, so"
             " the pets never seen stay NULL -- and from then on the"
             " trigger does the work that the fill cannot: a trigger"
             " only knows about rows inserted after it exists. Its"
             " WHEN lets attended appointments through, and the WHERE"
             " of its UPDATE carries the rule about direction."
             " Pet 5, last in on 31 July, moves to 30 September. Pet"
             " 3600 had never been seen, and last_seen < ... is not"
             " true of a NULL, which is why IS NULL is tested too."
             " Pet 8, last seen on 24 September, gets a visit from"
             " March 2025 typed in late and must not move; the trap"
             " drops the test and sends it back eighteen months."
             " Pet 7's new appointment is only booked. A stored copy"
             " of what a query could work out is worth having only"
             " if something keeps it true.",
        claims=[("3,523 of the 3,715 pets have a last_seen, the latest 2026-09-30",
                 lambda rows, c: ("all", 3715, 3523, "2026-09-30") in rows),
                ("pets 5 and 3600 were seen on 2026-09-30; pet 8 stays at 2026-09-24 and pet 7 at 2026-09-09",
                 lambda rows, c: sorted(r[1:3] for r in rows if r[0] == "pet")
                 == [(5, "2026-09-30"), (7, "2026-09-09"), (8, "2026-09-24"), (3600, "2026-09-30")])],
    ),
    dict(
        id=15, ledger="Q1431", concept="SICKDAY", tier="5 - Procedures",
        kind="script",
        title="A vet is off sick tomorrow",
        prompt=(
            "Daniel Hartley (vet 8) will be off on 2026-10-02. In ONE"
            " transaction, two steps whose order matters. First move"
            " each of his 'booked' appointments that start on that"
            " day to Aisha Ghani (vet 7) -- but only where she is"
            " free: she has no appointment of her own with status"
            " 'booked' or 'attended' that overlaps it, by the"
            " half-open test. Then cancel whatever he still has"
            " 'booked' that day: status 'cancelled', cancelled_at"
            " exactly '2026-10-01 17:00'. His appointment that day"
            " that is cancelled already stays as it is. An UPDATE's"
            " NOT EXISTS can compare the row being updated with"
            " other rows of the same table. A ROLLBACK follows:"
            " committed work survives it.\n\n"
            "Checked: every appointment of vets 7 and 8 on that day:"
            " its vet, status and cancelled_at"
        ),
        solution=("BEGIN;\n"
                  "UPDATE appointments SET vet_id = 7\n"
                  "WHERE vet_id = 8 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-02' AND starts_at < '2026-10-03'\n"
                  "  AND NOT EXISTS (SELECT 1 FROM appointments o\n"
                  "                  WHERE o.vet_id = 7 AND o.status IN ('booked', 'attended')\n"
                  "                    AND o.starts_at < appointments.ends_at\n"
                  "                    AND appointments.starts_at < o.ends_at);\n"
                  "UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-10-01 17:00'\n"
                  "WHERE vet_id = 8 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-02' AND starts_at < '2026-10-03';\n"
                  "COMMIT;"),
        trap_sql=("BEGIN;\n"
                  "UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-10-01 17:00'\n"
                  "WHERE vet_id = 8 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-02' AND starts_at < '2026-10-03';\n"
                  "UPDATE appointments SET vet_id = 7\n"
                  "WHERE vet_id = 8 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-02' AND starts_at < '2026-10-03'\n"
                  "  AND NOT EXISTS (SELECT 1 FROM appointments o\n"
                  "                  WHERE o.vet_id = 7 AND o.status IN ('booked', 'attended')\n"
                  "                    AND o.starts_at < appointments.ends_at\n"
                  "                    AND appointments.starts_at < o.ends_at);\n"
                  "COMMIT;"),
        driver_sql="ROLLBACK;",
        probe_sql=("SELECT appt_id, vet_id, status, cancelled_at FROM appointments"
                   " WHERE vet_id IN (7, 8) AND starts_at >= '2026-10-02' AND starts_at < '2026-10-03'"),
        note="The two statements have nearly the same WHERE -- his"
             " booked appointments that day -- and that is why the"
             " order matters. The first moves what can be moved:"
             " NOT EXISTS looks for a live appointment of Aisha's"
             " that overlaps the row in hand, each starting before"
             " the other ends, and the 13:50 and the 15:30 go to"
             " her. His 09:00 collides with her 09:00 to 09:20, and"
             " so does his surgery from 09:15, which starts inside"
             " it. By the time the second statement runs, 'his"
             " booked appointments that day' means only those two,"
             " and they are cancelled. Run them the other way round,"
             " the trap, and the cancel takes all four before"
             " anything can be moved. The one already cancelled is"
             " not 'booked' and is untouched by both. Inside one"
             " transaction nobody ever sees the day half-arranged.",
        claims=[("appointments 22781 and 23176 now belong to vet 7 and are still booked",
                 lambda rows, c: (22781, 7, "booked", None) in rows and (23176, 7, "booked", None) in rows),
                ("22258 and 22872, which clash with her morning, are cancelled at 17:00 the day before",
                 lambda rows, c: (22258, 8, "cancelled", "2026-10-01 17:00") in rows
                 and (22872, 8, "cancelled", "2026-10-01 17:00") in rows),
                ("seven appointments in all; his old cancellation keeps its own timestamp",
                 lambda rows, c: len(rows) == 7 and sum(r[3] == "2026-10-01 17:00" for r in rows) == 2
                 and [r[2] for r in rows if r[0] == 23192] == ["cancelled"])],
    ),
]

BY_ID = {ex["id"]: ex for ex in EXERCISES}
TIERS = list(dict.fromkeys(ex["tier"] for ex in EXERCISES))

def query_plan(conn, sql):
    """The rows of EXPLAIN QUERY PLAN, joined into one searchable string.

    SQLite's plan output is a small tree; the `detail` column carries the text
    everyone actually reads -- "SCAN enrolments", "SEARCH ... USING INDEX ...",
    "USE TEMP B-TREE FOR ORDER BY". Joining them gives one string that a
    question can make assertions about.
    """
    return " | ".join(
        r[3] for r in conn.execute("EXPLAIN QUERY PLAN " + sql).fetchall())


def plan_ok(exercise, plan):
    """(passed, message) for an exercise's plan assertions.

    Efficiency questions cannot be graded on their result, because the slow
    way and the fast way return exactly the same rows -- that is what makes
    them worth asking. So they carry `plan_requires` and/or `plan_forbids`,
    checked against EXPLAIN QUERY PLAN, and a right answer has to be BOTH
    correct and taken by the intended route.

    Matching is case-insensitive substring, which is coarse on purpose: it
    should accept any query that reaches the plan the question is about, not
    just the reference wording.
    """
    up = plan.upper()
    for needle in exercise.get("plan_requires", ()):
        if needle.upper() not in up:
            return False, (f"Right rows, but the query plan does not contain"
                           f" {needle!r}.\n  Plan: {plan}")
    for needle in exercise.get("plan_forbids", ()):
        if needle.upper() in up:
            return False, (f"Right rows, but the query plan contains"
                           f" {needle!r}, which this question asks you to"
                           f" avoid.\n  Plan: {plan}")
    return True, ""


def is_script(exercise):
    """True for a writable question: graded on the database AFTER the script.

    A query question is graded on what its SELECT returns. A script question
    runs the editor's contents -- any number of statements, DML or DDL -- in
    a throwaway copy of the database, then runs the question's `probe_sql`
    against the result and grades THAT. So the answer is a state, not a
    result set, and the reference solution is whatever script produces the
    same state.
    """
    return exercise.get("kind") == "script"


def script_result(exercise, script, db_path=None):
    """(rows, error, info) from running `script` and then the probe.

    The pipeline every grader path shares, so the GUI and check_questions.py
    cannot drift:

      1. a fresh sandbox copy of the database
      2. the script, statement by statement, time-limited
      3. `driver_sql`, if the question has one: statements the question itself
         runs afterwards to EXERCISE what the script built -- an INSERT that
         should fire a trigger, or one that a CHECK or trigger should reject.
         Each runs separately and a rejection is recorded, not fatal, because
         "this row must be refused" is a legitimate thing to test.
      4. `probe_sql`, whose rows are the answer

    info carries statement/change counts and any driver rejections, for the
    status bar. error is a string if the script itself failed.
    """
    import db
    conn = db.sandbox(db_path)
    info = {"statements": 0, "changes": 0, "rejected": []}
    try:
        try:
            n, changed, _, _ = db.run_script(conn, script)
            info["statements"], info["changes"] = n, changed
        except (db.QueryTimeout, db.TooManyRows) as exc:
            return None, str(exc), info
        except sqlite3.Error as exc:
            return None, f"SQL error: {exc}", info
        for stmt in db.split_statements(exercise.get("driver_sql", "")):
            try:
                with db.time_limit(conn):
                    conn.execute(stmt)
            except sqlite3.Error as exc:
                info["rejected"].append((stmt, str(exc)))
        try:
            with db.time_limit(conn):
                cur = conn.execute(exercise["probe_sql"])
                info["headers"] = [d[0] for d in cur.description]
                rows = db.fetch_capped(cur)
        except (db.QueryTimeout, db.TooManyRows, sqlite3.Error) as exc:
            return None, f"probe failed: {exc}", info
        return [tuple(r) for r in rows], None, info
    finally:
        conn.close()


def normalise(rows):
    """Canonical form for comparison: floats rounded, rows sorted, order ignored."""
    out = []
    for row in rows:
        out.append(tuple(
            round(v, 2) if isinstance(v, float) else v
            for v in row
        ))
    # Sort by a string key so mixed types and None never blow up the comparison.
    return sorted(out, key=lambda r: [(v is None, str(v)) for v in r])


CELL_CHARS = 70          # per value in a sample row
SAMPLE_CHARS = 300       # per sample row, after the per-value trim


def brief(row):
    """One sample row, short enough to sit in a one-line status bar.

    A wrong GROUP_CONCAT can hold every value in the table -- 300,000
    characters in a single cell -- so the feedback has to be trimmed at the
    point it is built, not left to whatever displays it.
    """
    parts = []
    for v in row:
        s = repr(v)
        if len(s) > CELL_CHARS:
            s = s[:CELL_CHARS - 4] + "..." + s[-1]
        parts.append(s)
    out = "(" + ", ".join(parts) + ")"
    if len(out) > SAMPLE_CHARS:
        out = out[:SAMPLE_CHARS - 3] + "..."
    return out


def compare(user_rows, expected_rows):
    """Return (passed, message) describing how the two result sets line up."""
    got, want = normalise(user_rows), normalise(expected_rows)

    if got == want:
        return True, f"Correct - {len(want)} row(s) matched."

    if not user_rows:
        return False, f"Your query returned no rows; expected {len(want)}."

    got_cols = len(got[0]) if got else 0
    want_cols = len(want[0]) if want else 0
    if got_cols != want_cols:
        return False, (f"Wrong number of columns: you returned {got_cols}, "
                       f"expected {want_cols}. Check the 'Return:' line in the question.")

    if len(got) != len(want):
        extra = len(got) - len(want)
        direction = f"{extra} too many" if extra > 0 else f"{-extra} too few"
        return False, (f"Wrong number of rows: you returned {len(got)}, "
                       f"expected {len(want)} ({direction}).")

    missing = [r for r in want if r not in got]
    unexpected = [r for r in got if r not in want]
    detail = ""
    if missing:
        detail += f"\n  Expected but missing:  {brief(missing[0])}"
    if unexpected:
        detail += f"\n  Returned but wrong:    {brief(unexpected[0])}"
    return False, (f"Right row count ({len(got)}), but the values differ "
                   f"in {len(missing)} row(s).{detail}")
