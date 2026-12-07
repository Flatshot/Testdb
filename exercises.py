"""Practice exercises: fifteen questions on the veterinary-clinics schema.

The third set on the vet schema (SEED 1416): six clinics, their vets,
the owners and their pets, the appointments in each vet's diary, the
treatments billed at a visit and the payments made against it. Nine
questions read and six change the data, the last three of them
procedures. Ten of the fifteen use a tool these tables have not met;
five bring back what the second set needed hints on -- a condition the
task states that never reaches the WHERE, and timestamps written in the
table's own format -- in a different task. The prompts name the tool
but do not write the statement. Clinics and their vets -- the free time
between one appointment and the next by LEAD, the busiest hour of the
day by strftime, hirings and leavings as one list by UNION ALL. Owners
and pets -- each rabbit's latest weight by ROW_NUMBER, owners of a dog
and a cat but no rabbit by INTERSECT and EXCEPT, how many pets came
once, twice, three times by a query grouped twice. Money and time --
each reason's share of the billing by a window over everything, a
moving average by a window frame, one day's till by sums that only
count one sign.

Changing rows, three single statements:

  * an UPDATE that moves two timestamps on by an hour
  * an UPDATE ... FROM a grouped subquery
  * a DELETE with NOT EXISTS and a date

Procedures, three scripts of several steps. SQLite has no CREATE
PROCEDURE; what it has is a script whose steps depend on each other, a
trigger body, which is stored and runs when called, and a transaction,
whose steps stand or fall together:

  * owners entered twice merged: a working table, pets moved, rows deleted
  * a BEFORE DELETE trigger that clears a row's children first
  * an afternoon's bookings moved, then one vet's day cancelled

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

_T = "t.qty * t.unit_cents"
_Y26 = ("FROM treatments t JOIN appointments a ON a.appt_id = t.appt_id"
        " WHERE a.starts_at >= '2026-01-01'")
_LIVE = "SELECT owner_id FROM pets WHERE died_on IS NULL AND species "
_FMT = "strftime('%Y-%m-%d %H:%M', "

EXERCISES = [
    # ====================================== 1 Clinics and their vets
    dict(
        id=1, ledger="Q1432", concept="GAPS", tier="1 - Clinics and their vets",
        title="The free time between appointments",
        prompt=(
            "Priya Chandra (vet 3) had four attended appointments on"
            " 2026-03-10. List them in order, each with the number of"
            " minutes she had free AFTER it: from the minute it ended"
            " to the minute the next one started. The last has"
            " nothing after it and shows NULL. LAG looked back one"
            " row; LEAD looks forward one, in the order the window"
            " names. Timestamps are subtracted as seconds, as before,"
            " and mind WHICH two timestamps the free time lies"
            " between.\n\n"
            "Return: starts_at, ends_at, free_minutes"
        ),
        solution=("SELECT starts_at, ends_at,"
                  " (strftime('%s', LEAD(starts_at) OVER (ORDER BY starts_at)) - strftime('%s', ends_at)) / 60"
                  " FROM appointments WHERE vet_id = 3 AND status = 'attended'"
                  " AND starts_at >= '2026-03-10' AND starts_at < '2026-03-11'"),
        trap_sql=("SELECT starts_at, ends_at,"
                  " (strftime('%s', LEAD(starts_at) OVER (ORDER BY starts_at)) - strftime('%s', starts_at)) / 60"
                  " FROM appointments WHERE vet_id = 3 AND status = 'attended'"
                  " AND starts_at >= '2026-03-10' AND starts_at < '2026-03-11'"),
        note="LEAD(starts_at) OVER (ORDER BY starts_at) is the start"
             " of the NEXT row in time order, and NULL on the last"
             " row, where there is none. The free time runs from"
             " this row's END to that next start, so the subtraction"
             " is next start minus ends_at: 40, 30 and 205 minutes."
             " The trap subtracts this row's own START, which"
             " measures from the beginning of one appointment to the"
             " beginning of the next and so counts the appointment"
             " itself as free time: 60, 60 and 235. Anything done"
             " with NULL gives NULL, which is how the last row comes"
             " out empty without a CASE. The WHERE picks the four"
             " rows before the window runs, so 'next' means next of"
             " these.",
        claims=[("four appointments, with 40, 30 and 205 minutes free after the first three",
                 lambda rows, c: [r[2] for r in sorted(rows)] == [40, 30, 205, None]),
                ("the last, at 15:55, has NULL",
                 lambda rows, c: ("2026-03-10 15:55", "2026-03-10 16:25", None) in rows)],
    ),
    dict(
        id=2, ledger="Q1433", concept="HOURS", tier="1 - Clinics and their vets",
        title="Hillcrest's busiest hour",
        prompt=(
            "For Hillcrest (clinic 3): how many ATTENDED appointments"
            " that started in 2026 began in each hour of the day?"
            " strftime turns a timestamp into text in a format you"
            " choose, and one of its codes is the hour as two"
            " digits, '09' to '17'; return it as strftime gives it."
            " There are three conditions in the first sentence -- the"
            " clinic, the status and the year -- and each one is a"
            " term in the WHERE or it is not there. The clinic is on"
            " the vet.\n\n"
            "Return: hour, visits"
        ),
        solution=("SELECT strftime('%H', a.starts_at), COUNT(*) FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 3 AND a.status = 'attended'"
                  " AND a.starts_at >= '2026-01-01' AND a.starts_at < '2027-01-01' GROUP BY 1"),
        trap_sql=("SELECT strftime('%H', a.starts_at), COUNT(*) FROM appointments a"
                  " JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 3"
                  " AND a.starts_at >= '2026-01-01' AND a.starts_at < '2027-01-01' GROUP BY 1"),
        note="strftime('%H', starts_at) is the hour as text, and"
             " grouping by it folds nine months of appointments into"
             " nine rows. The first hour is the busiest, 348, and the"
             " figures fall away to 47 in the half-hour after five."
             " The trap has the clinic and the year and leaves out"
             " the status. Nothing looks wrong -- nine rows, the same"
             " shape, 09 still on top -- but every figure is too"
             " high, 402 for nine o'clock, because the cancelled,"
             " the no-shows and the appointments still to come in"
             " October are all in the diary too. A missing condition"
             " never raises an error; the only defence is to count"
             " the conditions in the question and then count them in"
             " the WHERE.",
        claims=[("nine hours, '09' to '17', 2,227 attended appointments",
                 lambda rows, c: sorted(r[0] for r in rows) == ["09", "10", "11", "12", "13", "14", "15", "16", "17"]
                 and sum(r[1] for r in rows) == 2227),
                ("the busiest is '09' with 348; '17' has 47",
                 lambda rows, c: ("09", 348) in rows and ("17", 47) in rows and max(r[1] for r in rows) == 348)],
    ),
    dict(
        id=3, ledger="Q1434", concept="STAFF", tier="1 - Clinics and their vets",
        title="Comings and goings",
        prompt=(
            "Personnel wants one list of staff changes: a row for"
            " every vet HIRED on or after 2025-01-01, with the word"
            " 'hired', and a row for every vet who has LEFT, with the"
            " word 'left'. The two kinds of row come from different"
            " columns of the same table, so they are two SELECTs"
            " stacked into one result with UNION ALL; each SELECT has"
            " its own WHERE. A vet who was hired in the period and"
            " has since left appears twice. Most vets have not left,"
            " and a vet who has not left has no leaving date to"
            " list.\n\n"
            "Return: day, vet, event -- the date, the vet's name, and"
            " 'hired' or 'left'"
        ),
        solution=("SELECT hired_on, name, 'hired' FROM vets WHERE hired_on >= '2025-01-01'"
                  " UNION ALL SELECT left_on, name, 'left' FROM vets WHERE left_on IS NOT NULL"),
        trap_sql=("SELECT hired_on, name, 'hired' FROM vets WHERE hired_on >= '2025-01-01'"
                  " UNION ALL SELECT left_on, name, 'left' FROM vets"),
        note="UNION ALL puts one result under another. The SELECTs"
             " need the same number of columns and nothing else in"
             " common: here the first column is hired_on in one and"
             " left_on in the other, and the third is a constant"
             " that says which half a row came from. Each half is a"
             " complete query with its own WHERE. The trap gives the"
             " second half none, and every vet becomes a 'left' row:"
             " 21 of them with NULL where the date should be, people"
             " who are still at work. Six hirings and four leavings"
             " make ten rows. An ORDER BY written after the last"
             " SELECT would sort the whole stack, by the first"
             " SELECT's column names.",
        claims=[("ten rows: six hirings and four leavings",
                 lambda rows, c: len(rows) == 10 and sum(r[2] == "hired" for r in rows) == 6
                 and sum(r[2] == "left" for r in rows) == 4),
                ("no row has a NULL day; three vets left on 2026-04-30",
                 lambda rows, c: all(r[0] is not None for r in rows)
                 and sum(r[0] == "2026-04-30" and r[2] == "left" for r in rows) == 3),
                ("Zoe Abbott is hired on 2026-10-05",
                 lambda rows, c: ("2026-10-05", "Zoe Abbott", "hired") in rows)],
    ),
    # ================================================ 2 Owners and pets
    dict(
        id=4, ledger="Q1435", concept="LATEST", tier="2 - Owners and pets",
        title="What each rabbit weighed last time",
        prompt=(
            "For every LIVING rabbit that has ever been weighed: the"
            " day of its most recent weigh-in and the weight then."
            " A weigh-in is an appointment whose weight_g is not"
            " NULL. The latest weight is not the largest weight, so"
            " MAX of the weight will not do. A numbering window"
            " function numbers each pet's weigh-ins from the most"
            " recent backwards, restarting for every pet, and the"
            " row numbered 1 is kept in an outer query.\n\n"
            "Return: pet_id, name, day, weight_g -- day is the date"
            " part of starts_at"
        ),
        solution=("SELECT pet_id, name, day, weight_g FROM (SELECT p.pet_id, p.name, date(a.starts_at) AS day,"
                  " a.weight_g, ROW_NUMBER() OVER (PARTITION BY p.pet_id ORDER BY a.starts_at DESC) AS n"
                  " FROM appointments a JOIN pets p ON p.pet_id = a.pet_id"
                  " WHERE p.species = 'rabbit' AND p.died_on IS NULL AND a.weight_g IS NOT NULL) WHERE n = 1"),
        trap_sql=("SELECT p.pet_id, p.name, MAX(date(a.starts_at)), MAX(a.weight_g)"
                  " FROM appointments a JOIN pets p ON p.pet_id = a.pet_id"
                  " WHERE p.species = 'rabbit' AND p.died_on IS NULL AND a.weight_g IS NOT NULL"
                  " GROUP BY p.pet_id"),
        note="ROW_NUMBER() OVER (PARTITION BY the pet ORDER BY"
             " starts_at DESC) gives each rabbit's weigh-ins the"
             " numbers 1, 2, 3 from the latest back, and n = 1,"
             " tested outside because a window cannot be filtered"
             " where it is made, keeps one whole row per rabbit: the"
             " day AND the weight from the same visit. The trap takes"
             " MAX of each column separately. The day is right; the"
             " weight is the heaviest the rabbit has ever been,"
             " which belongs to some other visit. Two aggregates in"
             " one SELECT are worked out independently and nothing"
             " ties them to the same row. 'The X of the latest Y' is"
             " always a job for a numbering window or a correlated"
             " subquery.",
        claims=[("291 rabbits",
                 lambda rows, c: len(rows) == 291 and len({r[0] for r in rows}) == 291),
                ("every weight is the one recorded at that rabbit's latest weigh-in",
                 lambda rows, c: all(c.execute(
                     "SELECT weight_g FROM appointments WHERE pet_id = ? AND weight_g IS NOT NULL"
                     " ORDER BY starts_at DESC LIMIT 1", (r[0],)).fetchone()[0] == r[3] for r in rows[:40]))],
    ),
    dict(
        id=5, ledger="Q1436", concept="DOGCAT", tier="2 - Owners and pets",
        title="A dog and a cat, but no rabbit",
        prompt=(
            "Which owners have at least one living dog AND at least"
            " one living cat, and NO living rabbit? Living means"
            " died_on is NULL. No single pet is both a dog and a"
            " cat, so this is not a WHERE on one row. Three lists of"
            " owner_ids, one for each species, compared as whole"
            " lists: INTERSECT keeps what is in both of two lists,"
            " and EXCEPT takes one list away from another.\n\n"
            "Return: owner_id"
        ),
        solution=(_LIVE + "= 'dog' INTERSECT " + _LIVE + "= 'cat' EXCEPT " + _LIVE + "= 'rabbit'"),
        trap_sql=(_LIVE + "IN ('dog', 'cat') EXCEPT " + _LIVE + "= 'rabbit'"),
        note="Each SELECT is a list of owner_ids with one property:"
             " has a living dog, has a living cat, has a living"
             " rabbit. INTERSECT of the first two is the owners on"
             " both lists, 407 of them, and EXCEPT strikes off the"
             " 31 who also keep a rabbit. Both words drop duplicates,"
             " so an owner with three dogs appears once, and the"
             " three are worked from left to right. The trap writes"
             " species IN ('dog', 'cat'), which is true of an owner"
             " with a dog OR a cat: most of the owners in the table."
             " 'And' between two facts about DIFFERENT rows cannot be"
             " said with AND or IN on one row; it needs two lists"
             " compared, or a GROUP BY with a count of each.",
        claims=[("376 owners, each once",
                 lambda rows, c: len(rows) == 376 and len(set(rows)) == 376),
                ("every one of them has a living dog and a living cat",
                 lambda rows, c: all(c.execute(
                     "SELECT COUNT(DISTINCT species) FROM pets WHERE owner_id = ? AND died_on IS NULL"
                     " AND species IN ('dog', 'cat')", (r[0],)).fetchone()[0] == 2 for r in rows[:40]))],
    ),
    dict(
        id=6, ledger="Q1437", concept="HOWMANY", tier="2 - Owners and pets",
        title="Once, twice, three times a patient",
        prompt=(
            "How many pets had exactly one ATTENDED appointment that"
            " started in 2026, how many had exactly two, how many"
            " three, and so on up? Two steps, each a GROUP BY. First"
            " count each pet's attended appointments from 2026-01-01"
            " on; that query, in a CTE or a subquery, has one row"
            " per pet. Then group ITS rows by the count and count"
            " the pets. Pets with no such appointment are not"
            " wanted.\n\n"
            "Return: visits, pets"
        ),
        solution=("WITH per_pet AS (SELECT pet_id, COUNT(*) AS visits FROM appointments"
                  " WHERE status = 'attended' AND starts_at >= '2026-01-01' GROUP BY pet_id)"
                  " SELECT visits, COUNT(*) FROM per_pet GROUP BY visits"),
        trap_sql=("WITH per_pet AS (SELECT pet_id, COUNT(*) AS visits FROM appointments"
                  " WHERE starts_at >= '2026-01-01' GROUP BY pet_id)"
                  " SELECT visits, COUNT(*) FROM per_pet GROUP BY visits"),
        note="One GROUP BY cannot do this, because the thing to"
             " group by -- how many visits a pet had -- does not"
             " exist until a GROUP BY has made it. So the first"
             " query counts per pet and the second treats that"
             " result as a table: the count becomes an ordinary"
             " column, grouped and counted in its turn. 843 pets"
             " came once, 860 twice, and three came twelve times."
             " The trap is the missing condition again: without"
             " status = 'attended' the inner query counts every"
             " appointment in the diary, the cancelled, the missed"
             " and the still-to-come, and the whole table shifts"
             " upwards and grows extra rows at the top. The shape"
             " is right and every number is wrong.",
        claims=[("twelve rows, for 1 to 12 visits; 3,095 pets in all",
                 lambda rows, c: sorted(r[0] for r in rows) == list(range(1, 13))
                 and sum(r[1] for r in rows) == 3095),
                ("843 pets came once, 860 twice, and 3 came twelve times",
                 lambda rows, c: (1, 843) in rows and (2, 860) in rows and (12, 3) in rows)],
    ),
    # ================================================ 3 Money and time
    dict(
        id=7, ledger="Q1438", concept="SHARE", tier="3 - Money and time",
        title="What each kind of visit brings in",
        prompt=(
            "For appointments that started in 2026, add up what was"
            " billed (qty times unit_cents) by the appointment's"
            " reason, and give each reason's total as a percentage"
            " of all seven together, rounded to one decimal place."
            " The grand total has to stand on every row beside the"
            " group's own figure. A window with empty brackets,"
            " OVER (), spans the whole result, and it can be laid"
            " over a grouped query: a SUM of the group's SUM.\n\n"
            "Return: reason, billed_cents, pct"
        ),
        solution=("SELECT a.reason, SUM(" + _T + "), ROUND(100.0 * SUM(" + _T + ")"
                  " / SUM(SUM(" + _T + ")) OVER (), 1) " + _Y26 + " GROUP BY a.reason"),
        trap_sql=("SELECT a.reason, SUM(" + _T + "), ROUND(100.0 * SUM(" + _T + ")"
                  " / (SELECT SUM(qty * unit_cents) FROM treatments), 1) " + _Y26 + " GROUP BY a.reason"),
        note="GROUP BY has made seven rows by the time the window"
             " runs, so SUM(SUM(...)) OVER () adds the seven group"
             " totals and writes the answer on each row: the inner"
             " SUM belongs to the GROUP BY and the outer one to the"
             " window. With an ORDER BY inside the brackets this was"
             " the running total; with nothing inside, it is"
             " everything. The older way is a scalar subquery for"
             " the total, and the trap shows its weakness: the"
             " subquery is a separate query and must repeat every"
             " filter. It forgets the year, divides 2026's figures"
             " by the billing of both years, and the seven shares"
             " add up to 42.8. Surgery brings in nearly a quarter"
             " of the money from about a twentieth of the visits.",
        claims=[("seven reasons whose shares add up to 100.0",
                 lambda rows, c: len(rows) == 7 and round(sum(r[2] for r in rows), 1) == 100.0),
                ("surgery leads with 32,920,800 cents, 24.6 per cent; vaccination is last with 8.2",
                 lambda rows, c: ("surgery", 32920800, 24.6) in rows
                 and [r[2] for r in rows if r[0] == "vaccination"] == [8.2])],
    ),
    dict(
        id=8, ledger="Q1439", concept="SMOOTH", tier="3 - Money and time",
        title="Riverside's months, smoothed",
        prompt=(
            "Count Riverside's (clinic 1) ATTENDED appointments by"
            " the month they started in, written 'YYYY-MM', for all"
            " 21 months of data. Beside each month put the average"
            " of that month and the two before it, a three-month"
            " moving average; the first month averages itself alone"
            " and the second averages two. A window frame: after the"
            " window's ORDER BY, a ROWS BETWEEN clause says how far"
            " back from the current row the window reaches. The"
            " average is compared to two decimal places.\n\n"
            "Return: month, visits, avg3"
        ),
        solution=("SELECT strftime('%Y-%m', a.starts_at), COUNT(*),"
                  " AVG(COUNT(*)) OVER (ORDER BY strftime('%Y-%m', a.starts_at)"
                  " ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)"
                  " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id"
                  " WHERE v.clinic_id = 1 AND a.status = 'attended' GROUP BY 1"),
        trap_sql=("SELECT strftime('%Y-%m', a.starts_at), COUNT(*),"
                  " AVG(COUNT(*)) OVER (ORDER BY strftime('%Y-%m', a.starts_at))"
                  " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id"
                  " WHERE v.clinic_id = 1 AND a.status = 'attended' GROUP BY 1"),
        note="A window with an ORDER BY and no frame reaches from"
             " the first row to the current one, which made the"
             " running total. ROWS BETWEEN 2 PRECEDING AND CURRENT"
             " ROW cuts it down to three rows that slide down the"
             " result, and near the top, where two rows back do not"
             " exist, it uses what there is. The trap leaves the"
             " frame out and averages EVERY month so far: the first"
             " three rows agree, and after that it flattens, ending"
             " at 233.86 where the last three months averaged"
             " 243.33. AVG(COUNT(*)) is the same nesting as"
             " SUM(SUM()): the COUNT belongs to the GROUP BY and the"
             " AVG to the window. February 2025, with 169, is the"
             " quietest month and December 2025, with 287, the"
             " busiest.",
        claims=[("21 months; the first two average what there is, 225.0 and 197.0",
                 lambda rows, c: len(rows) == 21 and [(r[0], r[1], round(r[2], 2)) for r in sorted(rows)[:2]]
                 == [("2025-01", 225, 225.0), ("2025-02", 169, 197.0)]),
                ("March 2025 had 209 visits and its average is 201.0",
                 lambda rows, c: [(r[1], round(r[2], 2)) for r in rows if r[0] == "2025-03"] == [(209, 201.0)]),
                ("September 2026's average is 243.33",
                 lambda rows, c: [round(r[2], 2) for r in rows if r[0] == "2026-09"] == [243.33])],
    ),
    dict(
        id=9, ledger="Q1440", concept="TILL", tier="3 - Money and time",
        title="The till on the last day",
        prompt=(
            "For payments made ON 2026-09-30, by method: how many"
            " payment rows there were, how much money was TAKEN (the"
            " positive amounts added up) and how much was REFUNDED"
            " (the negative amounts added up and shown as a positive"
            " number). A refund is a payment with a negative amount,"
            " so the two totals are sums that each count only one"
            " sign: a CASE inside the SUM. paid_at is a timestamp,"
            " and 'on the 30th' has to take in the whole day.\n\n"
            "Return: method, payments, taken_cents, refunded_cents"
        ),
        solution=("SELECT method, COUNT(*), SUM(CASE WHEN amount_cents > 0 THEN amount_cents ELSE 0 END),"
                  " SUM(CASE WHEN amount_cents < 0 THEN -amount_cents ELSE 0 END) FROM payments"
                  " WHERE paid_at >= '2026-09-30' AND paid_at < '2026-10-01' GROUP BY method"),
        trap_sql=("SELECT method, COUNT(*), SUM(amount_cents),"
                  " SUM(CASE WHEN amount_cents < 0 THEN -amount_cents ELSE 0 END) FROM payments"
                  " WHERE paid_at >= '2026-09-30' AND paid_at < '2026-10-01' GROUP BY method"),
        note="SUM(CASE WHEN amount_cents > 0 THEN amount_cents ELSE 0"
             " END) adds a row's amount when it is a payment in and"
             " 0 when it is not, so one pass over the day gives both"
             " columns. The trap adds everything up for 'taken'. For"
             " cash, transfer and insurance that is right, because"
             " nothing was refunded; for cards it gives 341,150,"
             " which is the 346,150 taken less the 5,000 given back"
             " -- the net, and the refund has now been counted in"
             " both columns. The day is the half-open range from"
             " '2026-09-30' up to but not including '2026-10-01';"
             " paid_at = '2026-09-30' matches nothing, since every"
             " payment has a time on it. The ELSE 0 keeps a method"
             " with no refunds at 0 where it would be NULL.",
        claims=[("four methods, 49 payments",
                 lambda rows, c: len(rows) == 4 and sum(r[1] for r in rows) == 49),
                ("cards took 346,150 cents in 30 payments and refunded 5,000; nothing else was refunded",
                 lambda rows, c: ("card", 30, 346150, 5000) in rows and sum(r[3] for r in rows) == 5000)],
    ),
    # ================================================= 4 Changing rows
    dict(
        id=10, ledger="Q1441", concept="HOURLATE", tier="4 - Changing rows",
        kind="script",
        title="Laura Whitlock will be an hour late",
        prompt=(
            "Laura Whitlock (vet 23) cannot get in until late morning"
            " on Monday 2026-10-05. Move every appointment of hers"
            " that has status 'booked' and starts on that day BEFORE"
            " 12:00 exactly one hour later: its starts_at AND its"
            " ends_at. Her afternoon is unchanged, and so are the two"
            " cancelled appointments still in her morning. The new"
            " times must look like every other timestamp in the"
            " table, 'YYYY-MM-DD HH:MM': datetime() adds seconds, and"
            " strftime with a format takes the same '+60 minutes'"
            " modifier and does not. Four conditions pick the"
            " rows.\n\n"
            "Checked: every appointment of vet 23 on that day: its"
            " id, start, end and status"
        ),
        solution=("UPDATE appointments\n"
                  "SET starts_at = " + _FMT + "starts_at, '+60 minutes'),\n"
                  "    ends_at = " + _FMT + "ends_at, '+60 minutes')\n"
                  "WHERE vet_id = 23 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-05' AND starts_at < '2026-10-05 12:00';"),
        trap_sql=("UPDATE appointments\n"
                  "SET starts_at = " + _FMT + "starts_at, '+60 minutes'),\n"
                  "    ends_at = " + _FMT + "ends_at, '+60 minutes')\n"
                  "WHERE vet_id = 23\n"
                  "  AND starts_at >= '2026-10-05' AND starts_at < '2026-10-05 12:00';"),
        probe_sql=("SELECT appt_id, starts_at, ends_at, status FROM appointments"
                   " WHERE vet_id = 23 AND starts_at >= '2026-10-05' AND starts_at < '2026-10-06'"),
        note="SET takes a list, and every expression in it sees the"
             " row as it was BEFORE the update, so the two columns"
             " can be moved in one statement without either"
             " disturbing the other. strftime('%Y-%m-%d %H:%M', x,"
             " '+60 minutes') adds the hour and writes the answer in"
             " the table's own sixteen characters; datetime(x, '+60"
             " minutes') would write '2026-10-05 10:45:00', which is"
             " a different piece of text and no longer sorts or"
             " compares with its neighbours. The WHERE has four"
             " parts: the vet, the status, and the two ends of the"
             " morning. The trap drops the status, and the two"
             " appointments cancelled weeks ago move as well -- rows"
             " that are a record of what happened. Moving only the"
             " start would break the CHECK that an appointment ends"
             " after it starts.",
        claims=[("her two booked morning appointments now run 10:45 to 11:05 and 11:15 to 11:30",
                 lambda rows, c: (22802, "2026-10-05 10:45", "2026-10-05 11:05", "booked") in rows
                 and (23168, "2026-10-05 11:15", "2026-10-05 11:30", "booked") in rows),
                ("the two cancelled ones are still at 09:45 and 10:15, and the 15:10 has not moved",
                 lambda rows, c: (22498, "2026-10-05 09:45", "2026-10-05 10:05", "cancelled") in rows
                 and (22739, "2026-10-05 10:15", "2026-10-05 10:30", "cancelled") in rows
                 and (23081, "2026-10-05 15:10", "2026-10-05 15:30", "booked") in rows and len(rows) == 5)],
    ),
    dict(
        id=11, ledger="Q1442", concept="FREQUENT", tier="4 - Changing rows",
        kind="script",
        title="A care plan for the regulars",
        prompt=(
            "Owners who come often are to be put on the 'basic' care"
            " plan. An owner qualifies when their pets, taken"
            " together, had 14 or more ATTENDED appointments that"
            " started in 2026. It applies only to owners who have no"
            " plan (plan is NULL): nobody on 'basic' or 'plus'"
            " already is touched. UPDATE ... FROM joins a second"
            " table into an UPDATE, and that table can be a"
            " subquery: one that counts the visits for each owner,"
            " joined to owners in the WHERE. Appointments reach"
            " owners through pets.\n\n"
            "Checked: for each plan, the number of owners and the"
            " sum of their owner_ids"
        ),
        solution=("UPDATE owners SET plan = 'basic'\n"
                  "FROM (SELECT p.owner_id, COUNT(*) AS visits FROM appointments a\n"
                  "      JOIN pets p ON p.pet_id = a.pet_id\n"
                  "      WHERE a.status = 'attended' AND a.starts_at >= '2026-01-01'\n"
                  "      GROUP BY p.owner_id) s\n"
                  "WHERE s.owner_id = owners.owner_id AND s.visits >= 14 AND owners.plan IS NULL;"),
        trap_sql=("UPDATE owners SET plan = 'basic'\n"
                  "FROM (SELECT p.owner_id, COUNT(*) AS visits FROM appointments a\n"
                  "      JOIN pets p ON p.pet_id = a.pet_id\n"
                  "      WHERE a.status = 'attended' AND a.starts_at >= '2026-01-01'\n"
                  "      GROUP BY p.owner_id) s\n"
                  "WHERE s.owner_id = owners.owner_id AND s.visits >= 14;"),
        probe_sql="SELECT plan, COUNT(*), SUM(owner_id) FROM owners GROUP BY plan",
        note="The subquery after FROM is the reading question on its"
             " own: one row per owner with a count of 2026's"
             " attended visits. Joined to owners by s.owner_id ="
             " owners.owner_id, its columns can be used in the"
             " UPDATE's WHERE as if they belonged to the table being"
             " updated. The join condition goes in the WHERE;"
             " without it every owner meets every row of the"
             " subquery. 69 owners have 14 visits or more, and 52 of"
             " them have no plan and get one. The trap leaves out"
             " plan IS NULL: twelve are on basic already and nothing"
             " changes for them, and five are on 'plus' and are"
             " quietly moved DOWN. IN with a GROUP BY and HAVING"
             " subquery reaches the same rows; FROM also lets SET"
             " use the subquery's columns.",
        claims=[("389 owners on basic, 185 on plus, 1,826 with no plan",
                 lambda rows, c: sorted((r[0] or "", r[1]) for r in rows)
                 == [("", 1826), ("basic", 389), ("plus", 185)])],
    ),
    dict(
        id=12, ledger="Q1443", concept="PURGE", tier="4 - Changing rows",
        kind="script",
        title="Old registrations that came to nothing",
        prompt=(
            "Seventy owners are on the books with no pet. Delete the"
            " ones who have been there longest: every owner who has"
            " NO pet at all and whose registered_on is before"
            " 2021-01-01. Owners with no pet who registered later"
            " stay, and so, of course, does every owner who has a"
            " pet. 'Has no pet' is NOT EXISTS, with a subquery tied"
            " to the owner being considered. Two conditions; a"
            " foreign key would stop you deleting an owner with"
            " pets, but nothing will stop you deleting too many of"
            " the others.\n\n"
            "Checked: owners left, how many of them have no pet, the"
            " earliest registered_on among those, and owners"
            " registered before 2021"
        ),
        solution=("DELETE FROM owners\n"
                  "WHERE registered_on < '2021-01-01'\n"
                  "  AND NOT EXISTS (SELECT 1 FROM pets p WHERE p.owner_id = owners.owner_id);"),
        trap_sql=("DELETE FROM owners\n"
                  "WHERE NOT EXISTS (SELECT 1 FROM pets p WHERE p.owner_id = owners.owner_id);"),
        probe_sql=("SELECT (SELECT COUNT(*) FROM owners),"
                   " (SELECT COUNT(*) FROM owners o WHERE NOT EXISTS"
                   " (SELECT 1 FROM pets p WHERE p.owner_id = o.owner_id)),"
                   " (SELECT MIN(registered_on) >= '2021-01-01' FROM owners o WHERE NOT EXISTS"
                   " (SELECT 1 FROM pets p WHERE p.owner_id = o.owner_id)),"
                   " (SELECT COUNT(*) FROM owners WHERE registered_on < '2021-01-01')"),
        note="NOT EXISTS (SELECT 1 FROM pets p WHERE p.owner_id ="
             " owners.owner_id) is true for an owner when the"
             " subquery, run for that owner, finds no row. Seventy"
             " owners pass it; seventeen of those registered before"
             " 2021 and are deleted. The trap has the first condition"
             " and not the second, and deletes all seventy --"
             " including people who registered last month and have"
             " not brought their kitten in yet. No constraint"
             " objects, because none of them has a pet. The other"
             " half-statement, the date alone, would at least fail"
             " loudly: 255 of the 272 owners registered before 2021"
             " have pets, and the foreign key refuses the first of"
             " them. The database guards against rows that would be"
             " orphaned, not against a WHERE that is too wide.",
        claims=[("2,383 owners are left, 53 of them with no pet, none of those registered before 2021",
                 lambda rows, c: len(rows) == 1 and rows[0][:3] == (2383, 53, 1)),
                ("255 owners registered before 2021 remain, every one with a pet",
                 lambda rows, c: rows[0][3] == 255)],
    ),
    # ==================================================== 5 Procedures
    dict(
        id=13, ledger="Q1444", concept="MERGE", tier="5 - Procedures",
        kind="script",
        title="Owners who were entered twice",
        prompt=(
            "Ten people are in owners twice: two rows with the same"
            " email. In each pair the row with the LOWER owner_id is"
            " kept. Three steps. First CREATE TABLE dupes AS SELECT"
            " ... with one row for each owner to be removed and two"
            " columns, dupe_id (that owner's id) and keep_id (the id"
            " of the owner with the same email to keep): owners"
            " joined to itself on the email, the ids in the right"
            " order. Then give the duplicates' pets to the owners"
            " being kept: an UPDATE of pets that looks the new"
            " owner_id up in dupes. Then delete the duplicate"
            " owners. Foreign keys are enforced, so the pets move"
            " before their old owner goes. Owners with no email are"
            " nobody's duplicate.\n\n"
            "Checked: owners, emails and different emails; pets and"
            " the sum of their owner_ids; the rows of dupes"
        ),
        solution=("CREATE TABLE dupes AS\n"
                  "SELECT d.owner_id AS dupe_id, k.owner_id AS keep_id\n"
                  "FROM owners d JOIN owners k ON k.email = d.email AND k.owner_id < d.owner_id;\n"
                  "UPDATE pets SET owner_id = (SELECT keep_id FROM dupes WHERE dupe_id = pets.owner_id)\n"
                  "WHERE owner_id IN (SELECT dupe_id FROM dupes);\n"
                  "DELETE FROM owners WHERE owner_id IN (SELECT dupe_id FROM dupes);"),
        trap_sql=("CREATE TABLE dupes AS\n"
                  "SELECT d.owner_id AS dupe_id, k.owner_id AS keep_id\n"
                  "FROM owners d JOIN owners k ON k.email = d.email AND k.owner_id > d.owner_id;\n"
                  "UPDATE pets SET owner_id = (SELECT keep_id FROM dupes WHERE dupe_id = pets.owner_id)\n"
                  "WHERE owner_id IN (SELECT dupe_id FROM dupes);\n"
                  "DELETE FROM owners WHERE owner_id IN (SELECT dupe_id FROM dupes);"),
        probe_sql=("SELECT 'owners', COUNT(*), COUNT(email), COUNT(DISTINCT email) FROM owners"
                   " UNION ALL SELECT 'pets', COUNT(*), SUM(owner_id), NULL FROM pets"
                   " UNION ALL SELECT 'dupe', dupe_id, keep_id, NULL FROM dupes"),
        note="CREATE TABLE ... AS SELECT turns a query's result into"
             " a table, and dupes is the plan written down once: ten"
             " rows, each saying 'this owner goes, that one stays'."
             " The self-join pairs rows with the same email, and"
             " k.owner_id < d.owner_id makes k the keeper; a NULL"
             " email equals nothing, so the 452 owners without one"
             " never pair up. The UPDATE moves fourteen pets, looking"
             " each new owner up with a correlated subquery, and its"
             " WHERE matters: without it every other pet's owner_id"
             " would be set to the NULL the lookup returns. Only"
             " then can the DELETE run. The trap turns the < round"
             " and keeps the HIGHER id of each pair: the right"
             " number of owners is left, and they are the wrong"
             " ones. Both later steps read dupes, so they cannot"
             " disagree about who is who.",
        claims=[("2,390 owners with 1,938 emails, all different",
                 lambda rows, c: ("owners", 2390, 1938, 1938) in rows),
                ("all 3,715 pets still have an owner",
                 lambda rows, c: [r[1] for r in rows if r[0] == "pets"] == [3715]),
                ("ten rows in dupes; owner 2033 goes and 1259 is kept",
                 lambda rows, c: sum(r[0] == "dupe" for r in rows) == 10 and ("dupe", 2033, 1259, None) in rows
                 and all(r[1] > r[2] for r in rows if r[0] == "dupe"))],
    ),
    dict(
        id=14, ledger="Q1445", concept="CASCADE", tier="5 - Procedures",
        kind="script",
        title="Deleting an appointment takes its bill with it",
        prompt=(
            "An appointment cannot be deleted while treatments or"
            " payments still point at it: the foreign keys refuse."
            " Create a trigger that fires BEFORE DELETE ON"
            " appointments and, for each appointment about to go,"
            " deletes that appointment's treatments and its payments"
            " first. Inside the trigger OLD is the row being"
            " deleted; a trigger body may hold more than one"
            " statement, each ended by a semicolon. The question"
            " then deletes five appointments in three statements:"
            " one with a bill and payments, one booked surgery with"
            " only a deposit, one with nothing, and two at once.\n\n"
            "Checked: rows left in appointments, treatments and"
            " payments, the two totals, and how many of the five"
            " test appointments are still there"
        ),
        solution=("CREATE TRIGGER appointment_takes_its_bill BEFORE DELETE ON appointments\n"
                  "BEGIN\n"
                  "  DELETE FROM treatments WHERE appt_id = OLD.appt_id;\n"
                  "  DELETE FROM payments WHERE appt_id = OLD.appt_id;\n"
                  "END;"),
        trap_sql=("CREATE TRIGGER appointment_takes_its_bill BEFORE DELETE ON appointments\n"
                  "BEGIN\n"
                  "  DELETE FROM treatments WHERE appt_id = OLD.appt_id;\n"
                  "END;"),
        driver_sql=("DELETE FROM appointments WHERE appt_id = 21456;\n"
                    "DELETE FROM appointments WHERE appt_id = 22922;\n"
                    "DELETE FROM appointments WHERE appt_id = 22776;\n"
                    "DELETE FROM appointments WHERE appt_id IN (20904, 20969);"),
        probe_sql=("SELECT (SELECT COUNT(*) FROM appointments), (SELECT COUNT(*) FROM treatments),"
                   " (SELECT COUNT(*) FROM payments), (SELECT SUM(qty * unit_cents) FROM treatments),"
                   " (SELECT SUM(amount_cents) FROM payments),"
                   " (SELECT COUNT(*) FROM appointments WHERE appt_id IN (21456, 22922, 22776, 20904, 20969))"),
        note="The trigger runs once for EACH row a DELETE removes,"
             " with OLD holding that row, so the last test, which"
             " deletes two appointments in one statement, clears"
             " both bills. Its body is two DELETEs keyed on"
             " OLD.appt_id; they run before the appointment itself"
             " goes, and by then nothing points at it. This is the"
             " owner removed from five tables, done once and stored:"
             " whoever deletes an appointment, from whatever"
             " program, gets the same order of work. The trap clears"
             " the treatments and forgets the payments. The"
             " appointment with nothing attached still goes; the"
             " four that have a payment are refused by the foreign"
             " key, and a statement that fails is undone whole, so"
             " they stay with their treatments intact. A rule kept"
             " in a trigger is only as complete as its body.",
        claims=[("all five test appointments are gone: 23,188 appointments are left",
                 lambda rows, c: len(rows) == 1 and rows[0][0] == 23188 and rows[0][5] == 0),
                ("with them went their treatments and payments",
                 lambda rows, c: rows[0][1] < 35734 and rows[0][2] < 22485)],
    ),
    dict(
        id=15, ledger="Q1446", concept="HALFDAY", tier="5 - Procedures",
        kind="script",
        title="Riverside shuts at one o'clock",
        prompt=(
            "Riverside (clinic 1) closes at 13:00 on Thursday"
            " 2026-10-01. In ONE transaction, two steps whose order"
            " matters. First, every 'booked' appointment at clinic 1"
            " that starts that day at 13:00 or later moves to the"
            " same time on Monday 2026-10-05: starts_at and ends_at"
            " each four days on, in the table's 'YYYY-MM-DD HH:MM'"
            " format. Then, because Helen Ashworth (vet 1) is away"
            " that Monday, every 'booked' appointment she has on"
            " 2026-10-05 -- those just moved and those already there"
            " -- is cancelled: status 'cancelled', cancelled_at"
            " exactly '2026-09-30 18:00'. Cancelled rows and other"
            " clinics are untouched. A ROLLBACK follows: committed"
            " work survives it.\n\n"
            "Checked: clinic 1's appointments on the two days, and"
            " the other clinics' appointments by day and status"
        ),
        solution=("BEGIN;\n"
                  "UPDATE appointments\n"
                  "SET starts_at = " + _FMT + "starts_at, '+4 days'),\n"
                  "    ends_at = " + _FMT + "ends_at, '+4 days')\n"
                  "WHERE status = 'booked'\n"
                  "  AND starts_at >= '2026-10-01 13:00' AND starts_at < '2026-10-02'\n"
                  "  AND vet_id IN (SELECT vet_id FROM vets WHERE clinic_id = 1);\n"
                  "UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-09-30 18:00'\n"
                  "WHERE vet_id = 1 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-05' AND starts_at < '2026-10-06';\n"
                  "COMMIT;"),
        trap_sql=("BEGIN;\n"
                  "UPDATE appointments SET status = 'cancelled', cancelled_at = '2026-09-30 18:00'\n"
                  "WHERE vet_id = 1 AND status = 'booked'\n"
                  "  AND starts_at >= '2026-10-05' AND starts_at < '2026-10-06';\n"
                  "UPDATE appointments\n"
                  "SET starts_at = " + _FMT + "starts_at, '+4 days'),\n"
                  "    ends_at = " + _FMT + "ends_at, '+4 days')\n"
                  "WHERE status = 'booked'\n"
                  "  AND starts_at >= '2026-10-01 13:00' AND starts_at < '2026-10-02'\n"
                  "  AND vet_id IN (SELECT vet_id FROM vets WHERE clinic_id = 1);\n"
                  "COMMIT;"),
        driver_sql="ROLLBACK;",
        probe_sql=("SELECT a.appt_id, a.vet_id, a.starts_at, a.ends_at, a.status, a.cancelled_at"
                   " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id = 1"
                   " AND ((a.starts_at >= '2026-10-01' AND a.starts_at < '2026-10-02')"
                   " OR (a.starts_at >= '2026-10-05' AND a.starts_at < '2026-10-06'))"
                   " UNION ALL SELECT NULL, NULL, date(a.starts_at), 'other clinics', a.status, COUNT(*)"
                   " FROM appointments a JOIN vets v ON v.vet_id = a.vet_id WHERE v.clinic_id <> 1"
                   " AND a.starts_at >= '2026-10-01' AND a.starts_at < '2026-10-06' GROUP BY 3, 5"),
        note="The first UPDATE has four conditions: the status, the"
             " two ends of the afternoon, and the clinic, which is"
             " on the vet and so comes through a subquery. Five"
             " bookings move to Monday, and strftime with the format"
             " keeps them looking like every other timestamp. The"
             " second UPDATE says 'Helen's booked appointments on"
             " the 5th', and what that means depends on when it"
             " runs: after the move it is five rows, the three she"
             " already had and the two that have just arrived."
             " Run it first, the trap, and it cancels three; then"
             " the move brings two more bookings into a day when"
             " she is not there, and nobody cancels them. The"
             " afternoon appointment that was cancelled long ago"
             " keeps its place on Thursday, and twelve afternoon"
             " bookings at other clinics do not move. BEGIN and"
             " COMMIT make the two steps one.",
        claims=[("three bookings now stand on Monday for vets 3 and 4, at the times they had on Thursday",
                 lambda rows, c: (22392, 3, "2026-10-05 13:50", "2026-10-05 14:05", "booked", None) in rows
                 and (23145, 4, "2026-10-05 13:50", "2026-10-05 14:20", "booked", None) in rows
                 and (23088, 3, "2026-10-05 15:10", "2026-10-05 15:30", "booked", None) in rows),
                ("Helen Ashworth's five on Monday are cancelled at 18:00 on 30 September, the two moved ones among them",
                 lambda rows, c: sum(r[1] == 1 and r[4] == "cancelled" and r[5] == "2026-09-30 18:00"
                                     and str(r[2]).startswith("2026-10-05") for r in rows) == 5
                 and (22341, 1, "2026-10-05 13:30", "2026-10-05 13:45", "cancelled", "2026-09-30 18:00") in rows),
                ("Thursday keeps its morning and the appointment cancelled earlier; no booking is left after 13:00",
                 lambda rows, c: sum(r[0] is not None and str(r[2]).startswith("2026-10-01") for r in rows) == 6
                 and not [r for r in rows if r[0] is not None and r[4] == "booked"
                          and "2026-10-01 13:00" <= r[2] < "2026-10-02"])],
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
