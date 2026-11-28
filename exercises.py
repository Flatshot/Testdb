"""Practice exercises: fifteen questions on the veterinary-clinics schema.

The first set on a new schema (SEED 1416): six clinics, their vets, the
owners and their pets, the appointments in each vet's diary, the
treatments billed at a visit and the payments made against it. Nine
questions read and six change the data, the last three of them
procedures. About half go back to what the hotel sets found hard, on
tables that have to be learnt afresh: a table joined to itself, two
ranges that overlap -- now times of day -- a test on a whole group in
HAVING, a DELETE aimed at the table the rows are in, and every
condition a task states carried into the statement, down to the exact
value. The rest introduce the new tables with other tools. The prompts
name the tool but do not write the statement. Clinics and their vets --
who reports to whom by a self-join that keeps the partners, everyone
under one partner by a recursive CTE, vets double-booked by a self-join
with an overlap test. Owners and pets -- owners none of whose pets has
ever been seen by NOT EXISTS, big mixed households by two tests in
HAVING, a puppy's weight from visit to visit by LAG. Money and time --
what each clinic billed by a sum of quantity times price along a chain
of four tables, bills not fully paid by two sums made separately and an
outer join, the length of a visit by subtracting timestamps as seconds.

Changing rows, three single statements:

  * a DELETE from treatments, chosen by facts three tables away
  * an UPDATE of two columns, with an exact timestamp
  * an INSERT ... SELECT with a CASE, for one month of timestamps

Procedures, three scripts of several steps. SQLite has no CREATE
PROCEDURE; what it has is a view, which is a query stored under a name,
a trigger body, which is stored and runs when called, and a transaction,
whose steps stand or fall together:

  * a view of every bill, then an INSERT that reads the view
  * a BEFORE INSERT trigger that refuses a double booking
  * an owner removed from five tables, children first, in a transaction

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

_MINS = "(strftime('%s', ends_at) - strftime('%s', starts_at)) / 60"
_NEW = ("INSERT INTO appointments (pet_id, vet_id, booked_at, starts_at, ends_at, reason, status, cancelled_at)"
        " VALUES (1, ")

EXERCISES = [
    # ====================================== 1 Clinics and their vets
    dict(
        id=1, ledger="Q1402", concept="BOSS", tier="1 - Clinics and their vets",
        title="Who answers to whom",
        prompt=(
            "Every vet but a partner reports to another vet: the"
            " reports_to column of vets holds that vet's vet_id, and"
            " is NULL for a partner. List all 25 vets with their"
            " grade and the NAME of the vet they report to. The name"
            " is in the same table, so vets is joined to itself under"
            " two aliases, one playing the vet and one the boss. A"
            " partner has nobody above them and must still be in the"
            " list, with NULL for the boss: which kind of join keeps"
            " a row that finds no match?\n\n"
            "Return: vet, grade, boss -- two names and a grade"
        ),
        solution=("SELECT v.name, v.grade, b.name FROM vets v"
                  " LEFT JOIN vets b ON b.vet_id = v.reports_to"),
        trap_sql=("SELECT v.name, v.grade, b.name FROM vets v"
                  " JOIN vets b ON b.vet_id = v.reports_to"),
        note="A column that points at its own table is read with a"
             " self-join: alias v is the vet, alias b the boss, and"
             " the ON matches the vet's reports_to to the boss's"
             " vet_id. Which way round matters -- b.reports_to ="
             " v.vet_id would list each vet beside the people who"
             " report to THEM. A partner's reports_to is NULL, NULL"
             " matches nothing, and a plain JOIN, the trap, drops all"
             " six partners: 19 rows. LEFT JOIN keeps every row of v"
             " and fills the boss with NULL. The same shape -- a row"
             " and its parent in one table -- turns up as categories"
             " and sub-categories, replies to a message, parts of a"
             " part.",
        claims=[("25 vets, six of them partners with no boss",
                 lambda rows, c: len(rows) == 25 and sum(r[2] is None for r in rows) == 6
                 and all(r[1] == "partner" for r in rows if r[2] is None)),
                ("Ben Oyelaran, a graduate, reports to Nadia Novak",
                 lambda rows, c: ("Ben Oyelaran", "graduate", "Nadia Novak") in rows)],
    ),
    dict(
        id=2, ledger="Q1403", concept="UNDER", tier="1 - Clinics and their vets",
        title="Everyone under Ruth Jessop",
        prompt=(
            "Ruth Jessop (vet_id 10) is the partner at Hillcrest."
            " List every vet below her at any depth: those who report"
            " to her are at depth 1, those who report to them at"
            " depth 2, and so on down. Ruth herself is not in the"
            " list. One self-join reaches one level; nobody knows in"
            " advance how many levels there are. A recursive CTE"
            " (WITH RECURSIVE) starts from the rows at depth 1 and"
            " keeps joining vets to what it has found so far, adding"
            " 1 to the depth each time, until a pass finds"
            " nobody.\n\n"
            "Return: vet, grade, depth -- vet is the name"
        ),
        solution=("WITH RECURSIVE under(vet_id, name, grade, depth) AS ("
                  "SELECT vet_id, name, grade, 1 FROM vets WHERE reports_to = 10"
                  " UNION ALL SELECT v.vet_id, v.name, v.grade, u.depth + 1 FROM vets v"
                  " JOIN under u ON v.reports_to = u.vet_id)"
                  " SELECT name, grade, depth FROM under"),
        trap_sql=("SELECT v.name, v.grade, 1 FROM vets v WHERE v.reports_to = 10"
                  " UNION ALL SELECT v.name, v.grade, 2 FROM vets v"
                  " JOIN vets m ON v.reports_to = m.vet_id WHERE m.reports_to = 10"),
        note="The CTE has two halves joined by UNION ALL. The first"
             " is an ordinary SELECT: the vets whose reports_to is"
             " 10, at depth 1. The second joins vets to the CTE"
             " itself -- the vets who report to anyone already found"
             " -- and runs again and again on each pass's new rows"
             " until it adds none. Hillcrest goes three levels down:"
             " two seniors, two vets under them, and a graduate under"
             " one of the vets. The trap writes out depth 1 and depth"
             " 2 by hand with a self-join and stops, missing Ben"
             " Oyelaran at depth 3. It would be right for Mill Lane"
             " and Old Forge, which stop at depth 2, and it goes"
             " wrong wherever the line is longer, or grows. The"
             " calendar of nights was this same tool walking along"
             " dates.",
        claims=[("five vets: two at depth 1, two at depth 2, one at depth 3",
                 lambda rows, c: sorted(r[2] for r in rows) == [1, 1, 2, 2, 3]),
                ("the deepest is Ben Oyelaran, a graduate",
                 lambda rows, c: [r for r in rows if r[2] == 3] == [("Ben Oyelaran", "graduate", 3)])],
    ),
    dict(
        id=3, ledger="Q1404", concept="CLASH", tier="1 - Clinics and their vets",
        title="One vet, two animals, the same minutes",
        prompt=(
            "A vet can be with only one animal at a time, but"
            " emergencies get squeezed in. Find every pair of"
            " appointments, both with status 'attended', that belong"
            " to the same vet and overlap in time. An appointment is"
            " a half-open range from starts_at to ends_at: one that"
            " begins at the very minute another ends does NOT overlap"
            " it, and that happens over a thousand times. A self-join"
            " with the overlap test: each of the two starts before"
            " the other ends. Each pair once, the lower appt_id"
            " first.\n\n"
            "Return: vet_id, first_appt, second_appt, first_starts,"
            " second_starts"
        ),
        solution=("SELECT a.vet_id, a.appt_id, b.appt_id, a.starts_at, b.starts_at FROM appointments a"
                  " JOIN appointments b ON b.vet_id = a.vet_id AND a.appt_id < b.appt_id"
                  " AND a.starts_at < b.ends_at AND b.starts_at < a.ends_at"
                  " WHERE a.status = 'attended' AND b.status = 'attended'"),
        trap_sql=("SELECT a.vet_id, a.appt_id, b.appt_id, a.starts_at, b.starts_at FROM appointments a"
                  " JOIN appointments b ON b.vet_id = a.vet_id AND a.appt_id < b.appt_id"
                  " AND b.starts_at BETWEEN a.starts_at AND a.ends_at"
                  " WHERE a.status = 'attended' AND b.status = 'attended'"),
        note="Two ranges overlap when each starts before the other"
             " ends: a.starts_at < b.ends_at AND b.starts_at <"
             " a.ends_at. It is one test, symmetrical, and it covers"
             " every case -- one inside the other, one hanging off"
             " either end. The trap asks whether b STARTS during a,"
             " and BETWEEN includes both ends. That is wrong twice"
             " over: it counts 672 pairs in which the second"
             " appointment begins the minute the first ends, and it"
             " misses the 13"
             " real clashes where the appointment with the higher id"
             " is the one that starts first. 731 rows where there are"
             " 72. The strict < is what makes back-to-back"
             " appointments legal, and a.appt_id < b.appt_id lists"
             " each pair once, as with the interchangeable rooms.",
        claims=[("72 pairs",
                 lambda rows, c: len(rows) == 72),
                ("in 13 of them the appointment with the lower id starts later",
                 lambda rows, c: sum(r[3] > r[4] for r in rows) == 13),
                ("vet 13's appointments 482 and 485 on New Year's Day 2025 are one",
                 lambda rows, c: (13, 482, 485, "2025-01-01 15:40", "2025-01-01 15:45") in rows)],
    ),
    # ================================================ 2 Owners and pets
    dict(
        id=4, ledger="Q1405", concept="UNSEEN", tier="2 - Owners and pets",
        title="Owners whose animals have never been in",
        prompt=(
            "Some owners registered their pets and have never brought"
            " one in. List the owners who have at least one pet and"
            " for whom NO appointment of any status exists for ANY of"
            " their pets, with how many pets each has. An appointment"
            " knows its pet and a pet knows its owner, so the"
            " question 'does this owner have an appointment?' is"
            " asked through pets. NOT EXISTS, with a join inside it,"
            " and tied to the owner -- not to one pet. Seventy owners"
            " have no pet at all and do not belong in the answer.\n\n"
            "Return: owner_id, name, pets"
        ),
        solution=("SELECT o.owner_id, o.name, COUNT(*) FROM owners o JOIN pets p ON p.owner_id = o.owner_id"
                  " WHERE NOT EXISTS (SELECT 1 FROM pets q JOIN appointments a ON a.pet_id = q.pet_id"
                  " WHERE q.owner_id = o.owner_id) GROUP BY o.owner_id"),
        trap_sql=("SELECT o.owner_id, o.name, COUNT(*) FROM owners o JOIN pets p ON p.owner_id = o.owner_id"
                  " WHERE NOT EXISTS (SELECT 1 FROM appointments a WHERE a.pet_id = p.pet_id)"
                  " GROUP BY o.owner_id"),
        note="The subquery asks one thing of each owner: is there a"
             " pet of THIS owner with an appointment? It joins pets"
             " to appointments and is tied to the outer query by"
             " owner_id. The trap ties it to the pet in the outer"
             " row, which answers a different question -- is THIS pet"
             " unseen? -- and so keeps an owner who has one pet that"
             " comes every month and one that never has: 120 owners"
             " where there should be 93, and for those the count is"
             " of unseen pets only. What the inner query is"
             " correlated with decides whose property is being"
             " tested. The inner join to pets in the outer query is"
             " what leaves out the seventy owners with no animal.",
        claims=[("93 owners",
                 lambda rows, c: len(rows) == 93),
                ("they have 146 pets between them; Rosa Womersley, owner 2291, has four",
                 lambda rows, c: sum(r[2] for r in rows) == 146 and (2291, "Rosa Womersley", 4) in rows)],
    ),
    dict(
        id=5, ledger="Q1406", concept="HOUSE", tier="2 - Owners and pets",
        title="A house full of different animals",
        prompt=(
            "Which owners have three or more LIVING pets (died_on is"
            " NULL) of three or more DIFFERENT species? Two tests on"
            " one group, both in HAVING: how many pets, and how many"
            " different species among them. The group is the owner."
            " A pet that has died is not counted in either.\n\n"
            "Return: owner_id, name, pets, species -- two names of"
            " columns that are counts"
        ),
        solution=("SELECT o.owner_id, o.name, COUNT(*), COUNT(DISTINCT p.species) FROM owners o"
                  " JOIN pets p ON p.owner_id = o.owner_id WHERE p.died_on IS NULL GROUP BY o.owner_id"
                  " HAVING COUNT(*) >= 3 AND COUNT(DISTINCT p.species) >= 3"),
        trap_sql=("SELECT o.owner_id, o.name, COUNT(*), COUNT(DISTINCT p.species) FROM owners o"
                  " JOIN pets p ON p.owner_id = o.owner_id GROUP BY o.owner_id"
                  " HAVING COUNT(*) >= 3 AND COUNT(DISTINCT p.species) >= 3"),
        note="WHERE and HAVING each have a job here. WHERE works on"
             " rows before the grouping: it removes the pets that"
             " have died, so they are in neither count. HAVING works"
             " on the groups after it: three or more pets AND three"
             " or more different species, two tests joined by AND as"
             " with the guests faithful to one hotel. The trap leaves"
             " the WHERE out and counts the dead: 76 owners, nine of"
             " whom qualify only by an animal that is no longer"
             " there. 'Living' is a fact about a pet, a row, so it"
             " cannot go in HAVING; 'three or more' is a fact about"
             " an owner's pets together, so it cannot go in WHERE.",
        claims=[("67 owners",
                 lambda rows, c: len(rows) == 67),
                ("nobody has five; Matteo Iqbal, owner 71, has four pets of three species",
                 lambda rows, c: max(r[2] for r in rows) == 4 and (71, "Matteo Iqbal", 4, 3) in rows)],
    ),
    dict(
        id=6, ledger="Q1407", concept="GROWTH", tier="2 - Owners and pets",
        title="A puppy on the scales",
        prompt=(
            "Charlie (pet_id 288) is a dog born in May 2025. For each"
            " attended appointment at which he was weighed (weight_g"
            " is not NULL), give the day, the weight, and the gain"
            " since the weigh-in before it, which is NULL for the"
            " first. A window function that looks back one row does"
            " the subtraction's other half. The order that matters is"
            " the order of the visits, and appt_id is not that:"
            " appointments are numbered as they are BOOKED.\n\n"
            "Return: day, weight_g, gain -- day is the date part of"
            " starts_at"
        ),
        solution=("SELECT date(starts_at), weight_g, weight_g - LAG(weight_g) OVER (ORDER BY starts_at)"
                  " FROM appointments WHERE pet_id = 288 AND weight_g IS NOT NULL"),
        trap_sql=("SELECT date(starts_at), weight_g, weight_g - LAG(weight_g) OVER (ORDER BY appt_id)"
                  " FROM appointments WHERE pet_id = 288 AND weight_g IS NOT NULL"),
        note="LAG(weight_g) OVER (ORDER BY starts_at) is the weight"
             " on the previous row in visit order, NULL when there is"
             " none, and subtracting it gives the gain. The WHERE"
             " runs before the window, so the two visits where"
             " Charlie was not weighed are gone and each weigh-in is"
             " compared with the last real one. The trap orders the"
             " window by appt_id. An appointment made weeks ahead has"
             " a lower id than one made on the day, so twice a"
             " weigh-in is taken out of turn and six of the fourteen"
             " gains come out wrong: the two small losses he really"
             " had, at Christmas and in June, disappear, and a loss"
             " of 180 grams appears in July that never happened. An"
             " id says in what order rows were created; when"
             " something happened is in a date column.",
        claims=[("fourteen weigh-ins, from 7,260 grams to 27,580",
                 lambda rows, c: len(rows) == 14 and min(r[1] for r in rows) == 7260
                 and max(r[1] for r in rows) == 27580),
                ("the first has no gain; the second, on 2025-10-01, is 6,970 up",
                 lambda rows, c: ("2025-05-28", 7260, None) in rows and ("2025-10-01", 14230, 6970) in rows),
                ("on 2025-12-26 he was 170 grams down on the day before",
                 lambda rows, c: ("2025-12-26", 18330, -170) in rows)],
    ),
    # ================================================ 3 Money and time
    dict(
        id=7, ledger="Q1408", concept="BILLED", tier="3 - Money and time",
        title="What each clinic billed in 2026",
        prompt=(
            "A treatment is one line of a bill: qty of something at"
            " unit_cents each, so the line costs qty times"
            " unit_cents. For appointments that started in 2026, give"
            " each clinic's name, the number of different"
            " appointments that were billed anything, and the total"
            " billed. The clinic is four tables from the money: a"
            " treatment knows its appointment, an appointment its"
            " vet, a vet their clinic. Treatments exist only on"
            " attended appointments, so no status test is"
            " needed.\n\n"
            "Return: clinic, visits, billed_cents"
        ),
        solution=("SELECT c.name, COUNT(DISTINCT a.appt_id), SUM(t.qty * t.unit_cents) FROM treatments t"
                  " JOIN appointments a ON a.appt_id = t.appt_id JOIN vets v ON v.vet_id = a.vet_id"
                  " JOIN clinics c ON c.clinic_id = v.clinic_id WHERE a.starts_at >= '2026-01-01'"
                  " GROUP BY c.clinic_id"),
        trap_sql=("SELECT c.name, COUNT(DISTINCT a.appt_id), SUM(t.unit_cents) FROM treatments t"
                  " JOIN appointments a ON a.appt_id = t.appt_id JOIN vets v ON v.vet_id = a.vet_id"
                  " JOIN clinics c ON c.clinic_id = v.clinic_id WHERE a.starts_at >= '2026-01-01'"
                  " GROUP BY c.clinic_id"),
        note="The joins follow the foreign keys in a straight line,"
             " each ON matching a child to its parent, and no step"
             " multiplies rows because each treatment has exactly one"
             " appointment, one vet, one clinic. The row of the"
             " result is a treatment line until GROUP BY folds them,"
             " which is why the appointments need COUNT(DISTINCT):"
             " a visit with three lines is three rows. The multiplying"
             " happens inside the SUM, row by row. The trap adds up"
             " unit_cents alone, as if every quantity were 1; most"
             " are, which is what makes it hard to see, and each"
             " clinic comes out about a tenth short -- Riverside"
             " 32,706,600 against 36,401,400. Mill Lane closed at the"
             " end of April and has four months' worth.",
        claims=[("six clinics; Riverside Vets billed 36,401,400 cents on 2,177 visits",
                 lambda rows, c: len(rows) == 6 and ("Riverside Vets", 2177, 36401400) in rows),
                ("Mill Lane Vets, which closed in April, billed 6,497,550 on 529",
                 lambda rows, c: ("Mill Lane Vets", 529, 6497550) in rows)],
    ),
    dict(
        id=8, ledger="Q1409", concept="OWING", tier="3 - Money and time",
        title="September's bills that are not settled",
        prompt=(
            "For appointments that started on or after 2026-09-01,"
            " find those that were billed something and have not been"
            " paid in full: what was billed (the sum of qty times"
            " unit_cents), what has been paid (the sum of"
            " amount_cents, 0 if there is no payment at all), and the"
            " difference. An appointment has many treatments and many"
            " payments, so each is added up on its own, grouped by"
            " appointment, before the two meet. Many of these bills"
            " have had NO payment yet, so the payments side must not"
            " be allowed to throw the appointment away.\n\n"
            "Return: appt_id, billed_cents, paid_cents, owing_cents"
        ),
        solution=("WITH b AS (SELECT appt_id, SUM(qty * unit_cents) AS billed FROM treatments GROUP BY appt_id),"
                  " p AS (SELECT appt_id, SUM(amount_cents) AS paid FROM payments GROUP BY appt_id)"
                  " SELECT a.appt_id, b.billed, COALESCE(p.paid, 0), b.billed - COALESCE(p.paid, 0)"
                  " FROM appointments a JOIN b ON b.appt_id = a.appt_id LEFT JOIN p ON p.appt_id = a.appt_id"
                  " WHERE a.starts_at >= '2026-09-01' AND b.billed > COALESCE(p.paid, 0)"),
        trap_sql=("WITH b AS (SELECT appt_id, SUM(qty * unit_cents) AS billed FROM treatments GROUP BY appt_id),"
                  " p AS (SELECT appt_id, SUM(amount_cents) AS paid FROM payments GROUP BY appt_id)"
                  " SELECT a.appt_id, b.billed, p.paid, b.billed - p.paid"
                  " FROM appointments a JOIN b ON b.appt_id = a.appt_id JOIN p ON p.appt_id = a.appt_id"
                  " WHERE a.starts_at >= '2026-09-01' AND b.billed > p.paid"),
        note="Two CTEs, each one row per appointment: the bill and"
             " the payments. Joined after they are summed, neither"
             " can multiply the other, which a join of both child"
             " tables to the appointment would do. The bill side is"
             " an inner join, because an appointment billed nothing"
             " is not wanted. The payments side is a LEFT JOIN with"
             " COALESCE, because 'no payment yet' is the commonest"
             " way of owing: 38 of the 93. The trap joins payments"
             " with a plain JOIN and finds only the 55 that have paid"
             " something; and were it a LEFT JOIN without the"
             " COALESCE, billed > NULL would be neither true nor"
             " false and the 38 would vanish all the same. September"
             " is high because insurers pay weeks after the visit.",
        claims=[("93 appointments, owing 2,122,750 cents between them",
                 lambda rows, c: len(rows) == 93 and sum(r[3] for r in rows) == 2122750),
                ("for 40 of them paid_cents is 0",
                 lambda rows, c: sum(r[2] == 0 for r in rows) == 40)],
    ),
    dict(
        id=9, ledger="Q1410", concept="MINUTES", tier="3 - Money and time",
        title="How long a visit lasts",
        prompt=(
            "For attended appointments, by reason: how many there"
            " were, their average length in minutes and the longest."
            " starts_at and ends_at are text, and one piece of text"
            " cannot be taken from another. strftime can turn a"
            " timestamp into the number of SECONDS since 1970, a"
            " whole number that can be subtracted; sixty of those"
            " make a minute. The average is compared to two decimal"
            " places.\n\n"
            "Return: reason, visits, avg_minutes, longest"
        ),
        solution=("SELECT reason, COUNT(*), AVG(" + _MINS + "), MAX(" + _MINS + ")"
                  " FROM appointments WHERE status = 'attended' GROUP BY reason"),
        trap_sql=("SELECT reason, COUNT(*), AVG(ends_at - starts_at), MAX(ends_at - starts_at)"
                  " FROM appointments WHERE status = 'attended' GROUP BY reason"),
        note="strftime('%s', starts_at) is the timestamp as seconds"
             " since 1970, so the difference of two is a length in"
             " seconds and dividing by 60 gives minutes, exactly,"
             " because every appointment starts and ends on a"
             " minute. The trap subtracts the columns as they are."
             " SQLite does not refuse: it reads each text as a number"
             " as far as it can, which is the year, 2026, and 2026"
             " minus 2026 is 0 for every appointment in the table. A"
             " wrong answer with no error is the worst kind."
             " julianday would give the length in days, and"
             " multiplying by 1440 leaves fractions like"
             " 19.99999999; seconds stay whole. Surgery averages 88"
             " minutes and a vaccination is always 15.",
        claims=[("seven reasons, 20,266 visits",
                 lambda rows, c: len(rows) == 7 and sum(r[1] for r in rows) == 20266),
                ("a vaccination is always 15 minutes; surgery averages 88.32 and can take 120",
                 lambda rows, c: [(r[1], round(r[2], 2), r[3]) for r in rows if r[0] == "vaccination"]
                 == [(4108, 15.0, 15)]
                 and [(round(r[2], 2), r[3]) for r in rows if r[0] == "surgery"] == [(88.32, 120)])],
    ),
    # ================================================= 4 Changing rows
    dict(
        id=10, ledger="Q1411", concept="CHIPFREE", tier="4 - Changing rows",
        kind="script",
        title="Microchips are free on the plus plan",
        prompt=(
            "Owners on the 'plus' care plan should not have been"
            " charged for microchips this year. Delete every"
            " treatment of kind 'microchip' that is on an appointment"
            " starting 2026-01-01 or later, for a pet whose owner's"
            " plan is 'plus'. The rows to go are treatments and"
            " nothing else: the appointments, the pets, the owners"
            " and every other line of those bills stay. The facts"
            " that pick them out are up to three tables away -- the"
            " date is on the appointment and the plan is on the owner"
            " -- so they are reached through a subquery on appt_id."
            " One statement. Count the conditions.\n\n"
            "Checked: treatments by kind, by whether the owner is on"
            " the plus plan, and by whether the appointment is in"
            " 2026: how many and their total"
        ),
        solution=("DELETE FROM treatments\n"
                  "WHERE kind = 'microchip'\n"
                  "  AND appt_id IN (SELECT a.appt_id FROM appointments a\n"
                  "                  JOIN pets p ON p.pet_id = a.pet_id\n"
                  "                  JOIN owners o ON o.owner_id = p.owner_id\n"
                  "                  WHERE o.plan = 'plus' AND a.starts_at >= '2026-01-01');"),
        trap_sql=("DELETE FROM treatments\n"
                  "WHERE kind = 'microchip'\n"
                  "  AND appt_id IN (SELECT a.appt_id FROM appointments a\n"
                  "                  JOIN pets p ON p.pet_id = a.pet_id\n"
                  "                  JOIN owners o ON o.owner_id = p.owner_id\n"
                  "                  WHERE o.plan = 'plus');"),
        probe_sql=("SELECT t.kind, o.plan IS 'plus', a.starts_at >= '2026-01-01', COUNT(*), SUM(t.qty * t.unit_cents)"
                   " FROM treatments t JOIN appointments a ON a.appt_id = t.appt_id"
                   " JOIN pets p ON p.pet_id = a.pet_id JOIN owners o ON o.owner_id = p.owner_id"
                   " GROUP BY 1, 2, 3"),
        note="DELETE names the table whose rows go, and here that is"
             " treatments -- not appointments, pets or owners, which"
             " are only consulted. One condition is about the"
             " treatment itself, its kind, and sits in the DELETE's"
             " own WHERE. The other two live elsewhere, so a subquery"
             " walks appointments to pets to owners and hands back"
             " the appt_ids that qualify. Five lines go, 10,900"
             " cents. The trap carries the kind and the plan and"
             " drops the date, taking 2025's two microchips as well."
             " Three conditions in the task, three terms in the"
             " statement: it is worth ticking them off. Run the"
             " WHERE as a SELECT COUNT(*) first -- a DELETE outside a"
             " transaction has no undo.",
        claims=[("no microchip line is left for a plus-plan owner in 2026",
                 lambda rows, c: not [r for r in rows if r[:3] == ("microchip", 1, 1)]),
                ("their two from 2025 are still there, 4,550 cents, and 35,729 treatments remain",
                 lambda rows, c: ("microchip", 1, 0, 2, 4550) in rows and sum(r[3] for r in rows) == 35729)],
    ),
    dict(
        id=11, ledger="Q1412", concept="LATE", tier="4 - Changing rows",
        kind="script",
        title="Appointments for animals that have died",
        prompt=(
            "A few pets have died with an appointment still in the"
            " diary. Cancel every appointment that has status"
            " 'booked' and belongs to a pet whose died_on is not"
            " NULL: set its status to 'cancelled' and its"
            " cancelled_at to exactly '2026-09-30 18:00'. Those pets'"
            " earlier appointments -- attended, missed or already"
            " cancelled -- are history and must not change. A CHECK"
            " ties the two columns together, so both are set in the"
            " one UPDATE.\n\n"
            "Checked: appointments by status, for pets that have died"
            " and for the rest: how many, how many have a"
            " cancelled_at, and how many were cancelled at"
            " '2026-09-30 18:00'"
        ),
        solution=("UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-09-30 18:00'\n"
                  "WHERE status = 'booked'\n"
                  "  AND pet_id IN (SELECT pet_id FROM pets WHERE died_on IS NOT NULL);"),
        trap_sql=("UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-09-30 18:00'\n"
                  "WHERE pet_id IN (SELECT pet_id FROM pets WHERE died_on IS NOT NULL);"),
        probe_sql=("SELECT p.died_on IS NOT NULL, a.status, COUNT(*), COUNT(a.cancelled_at),"
                   " SUM(a.cancelled_at = '2026-09-30 18:00') FROM appointments a"
                   " JOIN pets p ON p.pet_id = a.pet_id GROUP BY 1, 2"),
        note="Two conditions pick the rows: the appointment is still"
             " 'booked', and its pet has died. The second is a fact"
             " on another table, reached with IN and a subquery;"
             " IS NOT NULL, because nothing equals or differs from"
             " NULL. Seven appointments change. The trap forgets the"
             " status and cancels everything those animals ever had:"
             " 721 rows, 628 of them visits that really happened,"
             " now marked as cancelled this evening, with their"
             " treatments and payments hanging off appointments that"
             " claim not to have taken place. An UPDATE with too"
             " wide a WHERE does not fail; it succeeds. And the"
             " value is checked to the character: '2026-09-30"
             " 18:00:00' is a different piece of text.",
        claims=[("dead pets have no booked appointment left, and 67 cancelled, 7 of them at six that evening",
                 lambda rows, c: not [r for r in rows if r[:2] == (1, "booked")]
                 and (1, "cancelled", 67, 67, 7) in rows),
                ("their 628 attended visits, and the other pets' 223 bookings, are as they were",
                 lambda rows, c: (1, "attended", 628, 0, None) in rows and (0, "booked", 223, 0, None) in rows)],
    ),
    dict(
        id=12, ledger="Q1413", concept="NOSHOW", tier="4 - Changing rows",
        kind="script",
        title="A fee for not turning up",
        prompt=(
            "From September 2026 a missed appointment is charged for."
            " For every appointment with status 'no_show' that"
            " started in September 2026, insert one treatment: kind"
            " 'consultation', qty 1, and a unit_cents of 1500 if the"
            " reason was 'checkup' or 'vaccination' and 3000 for any"
            " other reason. INSERT ... SELECT makes one new row for"
            " each row a query returns, and a CASE chooses the price."
            " starts_at is a timestamp, not a date: '2026-09-30"
            " 10:15' sorts AFTER '2026-09-30', so think about how to"
            " say 'in September' so that the last day is in it.\n\n"
            "Checked: treatments by the status of their appointment"
            " and kind: how many and their total; and no_show"
            " appointments with a treatment, by day, for the last"
            " three days of the month"
        ),
        solution=("INSERT INTO treatments (appt_id, kind, qty, unit_cents)\n"
                  "SELECT appt_id, 'consultation', 1,\n"
                  "       CASE WHEN reason IN ('checkup', 'vaccination') THEN 1500 ELSE 3000 END\n"
                  "FROM appointments\n"
                  "WHERE status = 'no_show' AND starts_at >= '2026-09-01' AND starts_at < '2026-10-01';"),
        trap_sql=("INSERT INTO treatments (appt_id, kind, qty, unit_cents)\n"
                  "SELECT appt_id, 'consultation', 1,\n"
                  "       CASE WHEN reason IN ('checkup', 'vaccination') THEN 1500 ELSE 3000 END\n"
                  "FROM appointments\n"
                  "WHERE status = 'no_show' AND starts_at BETWEEN '2026-09-01' AND '2026-09-30';"),
        probe_sql=("SELECT a.status, t.kind, COUNT(*), SUM(t.qty * t.unit_cents) FROM treatments t"
                   " JOIN appointments a ON a.appt_id = t.appt_id GROUP BY 1, 2"
                   " UNION ALL SELECT 'day', date(a.starts_at), COUNT(*), SUM(t.unit_cents) FROM treatments t"
                   " JOIN appointments a ON a.appt_id = t.appt_id"
                   " WHERE a.status = 'no_show' AND a.starts_at >= '2026-09-28' GROUP BY 2"),
        note="The SELECT is written and tested first, on its own; put"
             " INSERT INTO ... in front and each of its rows becomes"
             " a treatment. The constants 'consultation' and 1 are"
             " the same on every row and the CASE works the price out"
             " row by row: 17 fees at 1,500 and 19 at 3,000. The"
             " trap says 'in September' with BETWEEN '2026-09-01' AND"
             " '2026-09-30'. Text is compared character by character,"
             " and '2026-09-30 10:15' is longer than '2026-09-30', so"
             " it sorts after it: all four no-shows on the 30th fall"
             " outside, and the month is four fees short. A"
             " timestamp range wants a half-open test -- from the"
             " first of the month up to, but not including, the first"
             " of the next -- which is right whatever the time of"
             " day and whatever the length of the month.",
        claims=[("36 fees on no-shows, 82,500 cents in all",
                 lambda rows, c: ("no_show", "consultation", 36, 82500) in rows),
                ("four of them on the last day of the month",
                 lambda rows, c: [r[2] for r in rows if r[:2] == ("day", "2026-09-30")] == [4])],
    ),
    # ==================================================== 5 Procedures
    dict(
        id=13, ledger="Q1414", concept="CLAIMS", tier="5 - Procedures",
        kind="script",
        title="A view of every bill, and Petsure settles up",
        prompt=(
            "Two steps. First create a VIEW called bills, with one"
            " row for each ATTENDED appointment and exactly these"
            " columns: appt_id, pet_id, starts_at, billed_cents (the"
            " sum of qty times unit_cents over its treatments, 0 if"
            " it has none) and paid_cents (the sum of its payments, 0"
            " if none). Many treatments and many payments hang off"
            " one appointment: work each sum out on its own. Then use"
            " the view. The insurer Petsure has agreed to clear"
            " whatever is still owing on its animals' older bills:"
            " for every bill where the pet's insurer is 'Petsure',"
            " the appointment started BEFORE 2026-09-01, and"
            " billed_cents is more than paid_cents, INSERT one"
            " payment of exactly the difference, method 'insurance',"
            " paid_at '2026-09-30 16:00'.\n\n"
            "Checked: the view's rows and two totals; payments made"
            " at 16:00 and their total; Petsure bills from before"
            " September still owing; bills owing anywhere"
        ),
        solution=("CREATE VIEW bills AS\n"
                  "SELECT a.appt_id, a.pet_id, a.starts_at,\n"
                  "  COALESCE((SELECT SUM(t.qty * t.unit_cents) FROM treatments t WHERE t.appt_id = a.appt_id), 0)"
                  " AS billed_cents,\n"
                  "  COALESCE((SELECT SUM(y.amount_cents) FROM payments y WHERE y.appt_id = a.appt_id), 0)"
                  " AS paid_cents\n"
                  "FROM appointments a WHERE a.status = 'attended';\n"
                  "INSERT INTO payments (appt_id, paid_at, amount_cents, method)\n"
                  "SELECT b.appt_id, '2026-09-30 16:00', b.billed_cents - b.paid_cents, 'insurance'\n"
                  "FROM bills b JOIN pets p ON p.pet_id = b.pet_id\n"
                  "WHERE p.insurer = 'Petsure' AND b.starts_at < '2026-09-01' AND b.billed_cents > b.paid_cents;"),
        trap_sql=("CREATE VIEW bills AS\n"
                  "SELECT a.appt_id, a.pet_id, a.starts_at,\n"
                  "  COALESCE((SELECT SUM(t.qty * t.unit_cents) FROM treatments t WHERE t.appt_id = a.appt_id), 0)"
                  " AS billed_cents,\n"
                  "  COALESCE((SELECT SUM(y.amount_cents) FROM payments y WHERE y.appt_id = a.appt_id), 0)"
                  " AS paid_cents\n"
                  "FROM appointments a WHERE a.status = 'attended';\n"
                  "INSERT INTO payments (appt_id, paid_at, amount_cents, method)\n"
                  "SELECT b.appt_id, '2026-09-30 16:00', b.billed_cents - b.paid_cents, 'insurance'\n"
                  "FROM bills b JOIN pets p ON p.pet_id = b.pet_id\n"
                  "WHERE p.insurer = 'Petsure' AND b.billed_cents > b.paid_cents;"),
        probe_sql=("SELECT (SELECT COUNT(*) FROM bills), (SELECT SUM(billed_cents) FROM bills),"
                   " (SELECT SUM(paid_cents) FROM bills),"
                   " (SELECT COUNT(*) FROM payments WHERE paid_at = '2026-09-30 16:00'),"
                   " (SELECT SUM(amount_cents) FROM payments WHERE paid_at = '2026-09-30 16:00'),"
                   " (SELECT COUNT(*) FROM bills b JOIN pets p ON p.pet_id = b.pet_id"
                   " WHERE p.insurer = 'Petsure' AND b.starts_at < '2026-09-01' AND b.billed_cents > b.paid_cents),"
                   " (SELECT COUNT(*) FROM bills WHERE billed_cents > paid_cents)"),
        note="The view is the bill written once: one row per"
             " attended appointment, with each child table summed by"
             " its own correlated subquery so that neither multiplies"
             " the other, and COALESCE turning 'no rows' into 0. The"
             " INSERT then reads bills like a table, joins pets for"
             " the insurer, and carries three conditions and three"
             " fixed values: the insurer, the date and the debt; the"
             " method, the timestamp and the amount. 138 payments,"
             " 1,494,850 cents. The trap leaves out the date and"
             " also pays the 22 September bills Petsure has not"
             " agreed to, 160 payments. Because a view is run afresh"
             " each time it is read, the new payments show in"
             " paid_cents at once and those bills no longer owe. The"
             " timestamp is compared as text, to the minute.",
        claims=[("20,266 bills; 138 payments at 16:00, 1,494,850 cents",
                 lambda rows, c: len(rows) == 1 and rows[0][0] == 20266 and rows[0][3:5] == (138, 1494850)),
                ("no older Petsure bill is owing now; 996 bills elsewhere still are",
                 lambda rows, c: rows[0][5:] == (0, 996))],
    ),
    dict(
        id=14, ledger="Q1415", concept="DIARY", tier="5 - Procedures",
        kind="script",
        title="No vet in two places at once",
        prompt=(
            "Stop new double bookings at the door. Create a trigger"
            " that fires BEFORE INSERT ON appointments and refuses"
            " the new row -- RAISE(ABORT, ...) with a message of your"
            " choice -- when the new appointment is live and the same"
            " vet already has a live appointment that overlaps it in"
            " time. Live means status 'booked' or 'attended', for the"
            " new row and for the one it collides with. Inside the"
            " trigger NEW is the row about to go in. The overlap test"
            " is the one from the reading question: half-open, so an"
            " appointment starting the minute another ends is fine."
            " The question then tries six appointments. Daniel"
            " Hartley (vet 8) has a live one on 2026-10-05 from"
            " 14:00 to 16:00 and a CANCELLED one on 2026-10-06 from"
            " 16:05 to 16:50.\n\n"
            "Checked: which of the six test appointments got in"
        ),
        solution=("CREATE TRIGGER no_double_booking BEFORE INSERT ON appointments\n"
                  "WHEN NEW.status IN ('booked', 'attended')\n"
                  "BEGIN\n"
                  "  SELECT RAISE(ABORT, 'that vet is already busy then')\n"
                  "  WHERE EXISTS (SELECT 1 FROM appointments a\n"
                  "                WHERE a.vet_id = NEW.vet_id AND a.status IN ('booked', 'attended')\n"
                  "                  AND a.starts_at < NEW.ends_at AND NEW.starts_at < a.ends_at);\n"
                  "END;"),
        trap_sql=("CREATE TRIGGER no_double_booking BEFORE INSERT ON appointments\n"
                  "WHEN NEW.status IN ('booked', 'attended')\n"
                  "BEGIN\n"
                  "  SELECT RAISE(ABORT, 'that vet is already busy then')\n"
                  "  WHERE EXISTS (SELECT 1 FROM appointments a\n"
                  "                WHERE a.vet_id = NEW.vet_id AND a.status IN ('booked', 'attended')\n"
                  "                  AND NEW.starts_at >= a.starts_at AND NEW.starts_at < a.ends_at);\n"
                  "END;"),
        driver_sql=(_NEW + "8, '2026-09-30 20:00', '2026-10-05 15:00', '2026-10-05 15:30', 'checkup', 'booked', NULL);\n"
                    + _NEW + "8, '2026-09-30 20:00', '2026-10-05 16:00', '2026-10-05 16:20', 'checkup', 'booked', NULL);\n"
                    + _NEW + "8, '2026-09-30 20:00', '2026-10-06 16:10', '2026-10-06 16:30', 'checkup', 'booked', NULL);\n"
                    + _NEW + "8, '2026-09-30 20:00', '2026-10-05 13:50', '2026-10-05 14:10', 'illness', 'booked', NULL);\n"
                    + _NEW + "8, '2026-09-30 20:00', '2026-10-05 15:00', '2026-10-05 15:30', 'checkup', 'cancelled',"
                    " '2026-09-30 20:30');\n"
                    + _NEW + "7, '2026-09-30 20:00', '2026-10-05 15:00', '2026-10-05 15:30', 'checkup', 'booked', NULL);"),
        probe_sql=("SELECT vet_id, starts_at, status FROM appointments WHERE booked_at = '2026-09-30 20:00'"),
        note="A trigger is a rule with a body: BEFORE INSERT runs it"
             " for each new row, and SELECT RAISE(ABORT, ...) WHERE"
             " ... stops the insert whenever the WHERE finds"
             " something. The WHEN keeps the trigger out of the way"
             " of rows that are not live. The body asks whether a"
             " live appointment of NEW's vet overlaps NEW, with the"
             " symmetrical test: each starts before the other ends."
             " Of the six tests, 15:00 inside the surgery is"
             " refused, and so is 13:50 to 14:10, which starts"
             " before it and runs into it. 16:00 is let in, since"
             " the surgery ends at that minute; so are the one that"
             " overlaps only a cancelled appointment, the one that is"
             " itself cancelled, and the one for another vet. The"
             " trap tests only whether NEW STARTS inside an existing"
             " appointment, and lets 13:50 through: the same"
             " one-sided mistake as cancelling only the guests who"
             " arrived during the closure. The trigger guards new"
             " rows; the 72 clashes already in the table stay.",
        claims=[("four of the six got in",
                 lambda rows, c: len(rows) == 4),
                ("vet 8 has the 16:00 booking, the one over the cancelled slot and the cancelled row; vet 7 has 15:00",
                 lambda rows, c: sorted(rows) == [(7, "2026-10-05 15:00", "booked"),
                                                  (8, "2026-10-05 15:00", "cancelled"),
                                                  (8, "2026-10-05 16:00", "booked"),
                                                  (8, "2026-10-06 16:10", "booked")])],
    ),
    dict(
        id=15, ledger="Q1416", concept="FORGET", tier="5 - Procedures",
        kind="script",
        title="An owner asks to be forgotten",
        prompt=(
            "Joanna Zielinski (owner_id 112) has moved away and asked"
            " for everything the group holds about her and her"
            " animals to be removed. In ONE transaction, delete her"
            " pets' payments, her pets' treatments, her pets'"
            " appointments, her pets, and her own row in owners."
            " Foreign keys are enforced, so a row cannot be deleted"
            " while another row still points at it: the order runs"
            " from the bottom of the chain to the top. Each DELETE"
            " names one table, and reaches its rows through the"
            " tables above it with IN and a subquery -- a payment"
            " knows only its appointment, the appointment its pet,"
            " the pet its owner. The question then issues a ROLLBACK:"
            " committed work survives it.\n\n"
            "Checked: rows left in each of the five tables, what is"
            " left of the treatments and payments totals, and whether"
            " owner 112 is still there"
        ),
        solution=("BEGIN;\n"
                  "DELETE FROM payments WHERE appt_id IN\n"
                  "  (SELECT appt_id FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112));\n"
                  "DELETE FROM treatments WHERE appt_id IN\n"
                  "  (SELECT appt_id FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112));\n"
                  "DELETE FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112);\n"
                  "DELETE FROM pets WHERE owner_id = 112;\n"
                  "DELETE FROM owners WHERE owner_id = 112;\n"
                  "COMMIT;"),
        trap_sql=("BEGIN;\n"
                  "DELETE FROM payments WHERE appt_id IN\n"
                  "  (SELECT appt_id FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112));\n"
                  "DELETE FROM treatments WHERE appt_id IN\n"
                  "  (SELECT appt_id FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112));\n"
                  "DELETE FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112);\n"
                  "DELETE FROM pets WHERE owner_id = 112;\n"
                  "DELETE FROM owners WHERE owner_id = 112;"),
        driver_sql="ROLLBACK;",
        probe_sql=("SELECT (SELECT COUNT(*) FROM owners), (SELECT COUNT(*) FROM pets),"
                   " (SELECT COUNT(*) FROM appointments), (SELECT COUNT(*) FROM treatments),"
                   " (SELECT COUNT(*) FROM payments), (SELECT SUM(qty * unit_cents) FROM treatments),"
                   " (SELECT SUM(amount_cents) FROM payments),"
                   " (SELECT COUNT(*) FROM owners WHERE owner_id = 112)"),
        note="Five DELETEs, each naming the one table it empties."
             " The chain is four links long, so the bottom two"
             " statements nest one subquery inside another: her"
             " pets, their appointments, and then the payments or"
             " treatments on those. The order is forced. Delete the"
             " appointments first and the foreign key stops you,"
             " because 70 payments and 95 treatments still point at"
             " them; so the leaves go first and the owner last. As"
             " each level goes, the subqueries of the levels above"
             " still work, because they read tables not yet touched."
             " BEGIN and COMMIT make it all or nothing. The trap"
             " forgets the COMMIT: every DELETE runs, the script"
             " ends with the transaction still open, and the"
             " ROLLBACK that follows puts all 234 rows back. Work"
             " that is not committed has not happened.",
        claims=[("2,399 owners, 3,712 pets, 23,128 appointments, 35,639 treatments and 22,415 payments remain",
                 lambda rows, c: len(rows) == 1 and rows[0][:5] == (2399, 3712, 23128, 35639, 22415)),
                ("owner 112 is gone, and with her 783,700 cents of bills and 760,550 of payments",
                 lambda rows, c: rows[0][7] == 0 and rows[0][5] == 311561350 and rows[0][6] == 295792200)],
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
