# SQL and Python practice exercises

Thirty questions in two tabs. **Fifteen SQL** on a NEW schema, a small group of
veterinary clinics, which replaces the hotels. About half the questions go back
to what the hotel sets found hard, on tables that have to be learnt afresh: a
table joined to itself, two ranges that overlap (now times of day), a test on a
whole group in HAVING, a DELETE aimed at the table the rows are really in, and
carrying every condition a task states into the statement, down to the exact
value. The rest introduce the new tables with other tools: a recursive CTE, NOT
EXISTS, LAG, a sum of quantity times price, two sums joined with an outer join,
timestamps as seconds. Two tools per question, with the tiers named by task.
Nine read the data and **six change it**: three single statements and three
procedures of several steps. The prompts name the tool but do not write the
statement. **Fifteen Python** at the easy level of the last fifteen sets:
everyday tasks over plain lists and strings, now in a vet's terms, with no
maths, no dicts and nothing to import.

**The database has changed**: the hotel tables are gone and seven new ones are
in their place. If the app says the database is from an earlier schema and
offers to re-seed when it starts, accept; from a terminal it is `python
seed.py`.

| Stage | SQL questions |
|---|---|
| 1 - Clinics and their vets | 1-3 |
| 2 - Owners and pets | 4-6 |
| 3 - Money and time | 7-9 |
| 4 - Changing rows | 10-12 |
| 5 - Procedures | 13-15 |

| Stage | Python questions |
|---|---|
| 1 - Numbers at the surgery | 1-5 |
| 2 - Words on the record | 6-10 |
| 3 - Lists in the diary | 11-15 |

## The schema

Seven tables. `clinics` are the 6 sites, each in a `town`, opened on a date and
perhaps closed. `vets` work at one clinic: a `grade` (partner, senior, vet or
graduate), the day they were `hired_on`, a `left_on` that is NULL while they are
employed, and `reports_to`, which is the `vet_id` of ANOTHER vet -- the table
points at itself -- and is NULL for a partner. `owners` are people: a `town`, an
`email` that may be NULL, a care `plan` (basic, plus, or NULL for the many who
have none) and the day they `registered_on`. `pets` belong to one owner: a
`species` (dog, cat, rabbit, bird or reptile), a `sex`, the day they were
`born_on`, a `died_on` that is NULL for the living, a `microchip` number that
may be NULL, and an `insurer` (Petsure, Tailwind, Fourpaws, or NULL for the
uninsured). `appointments` is the centre: a pet, a vet, when it was `booked_at`,
a `starts_at` and an `ends_at`, a `reason` (checkup, vaccination, illness,
injury, dental, surgery or emergency), a `status`, a `cancelled_at` that is NULL
unless it was cancelled, and `weight_g`, the pet's weight in grams if it was
weighed that day. `treatments` are the lines of the bill for a visit: a `kind`,
a `qty` and `unit_cents`, the price of one. `payments` are money against an
appointment, with a NEGATIVE amount for a refund. Double-click a table in the
left pane to see its columns.

**The chain is four links long.** A payment or a treatment knows only its
appointment; the appointment knows its pet and its vet; the pet knows its owner
and the vet their clinic. An appointment has no clinic and no owner of its own:
the clinic is the vet's, the owner is the pet's.

**An appointment is a half-open range of time.** `starts_at` is the minute it
begins and `ends_at` the minute the vet is free again, both on the same day. A
vet is busy at time `t` when `starts_at <= t AND ends_at > t`, one appointment
may begin the very minute another ends, and two overlap when each starts before
the other ends.

**Status.** There are four and no others. 'attended' means the visit happened.
'booked' is an appointment that was not yet due when the data ends. 'cancelled'
appointments keep their times, so they can overlap whoever took the slot next.
'no_show' is an owner who never came. Only attended appointments have
treatments.

**A line of a bill costs `qty * unit_cents`.** Most quantities are 1, which is
what makes forgetting the multiplication hard to notice.

**Dates and times are text**: 'YYYY-MM-DD' for dates, 'YYYY-MM-DD HH:MM' for
timestamps. They compare correctly as text, but a timestamp is LONGER than a
date, so '2026-09-30 10:15' sorts after '2026-09-30'. `date()` cuts a timestamp
to its day, `julianday()` turns either into a number of days, and
`strftime('%s', ...)` into a whole number of seconds.

**The data ends at 2026-09-30 23:59.** Nothing later has happened: 230
appointments are booked for October and November, insurers have not yet paid for
many of September's visits, and every question that touches the edge says which
side of it to stand on.

**The definition of a table**, with its CHECKs and UNIQUE constraints, is in
`schema.sql`.

## The writable stage

Questions 10 to 15 change the data. 10 to 12 are one statement each: a DELETE,
an UPDATE and an INSERT. 13 to 15 are **procedures**. SQLite has no CREATE
PROCEDURE, variables, loops or TRY/CATCH; what it has instead is the view, which
is a query stored under a name, the trigger body, which is stored in the
database and runs when something calls it, and the transaction, whose steps all
happen or none do.

**How they run.** Press Run and your script executes, statement by statement, in
a private in-memory copy of the database. Nothing you write can reach the real
file. The copy **persists across Runs of the same question** -- so you can run
an `UPDATE`, then a `SELECT`, and see what it did -- and **Reset** throws it
away and starts again from the seeded data. Moving to another question also
starts fresh, so no question depends on what another one wrote. If your script
ends in a statement that returns rows, the results pane shows that; otherwise it
shows the question's *probe* query, which is what **Check answer** compares.
Check always grades a fresh copy, so nothing you ran earlier can affect the
grade.

**Start each statement on a new line.** The script is split where a line ends a
complete statement, so `BEGIN;` and `COMMIT;` get lines of their own. A
statement may run over several lines, and a CREATE TRIGGER, with the semicolons
inside its body, is kept whole.

**Transactions.** `BEGIN;` opens one and `COMMIT;` makes everything since
permanent. The sandbox does not commit for you. After a script that creates a
view or a trigger, a second Run fails because the first one's is still there:
press Reset. The same goes for a script that stopped half-way with its
transaction open.

**Before a DELETE or an UPDATE, run its WHERE as a SELECT COUNT(*).** The
figures to expect are in the list below: 5 treatments in question 10, 7
appointments in question 11, 36 no-shows in question 12.

**Driver statements.** Question 14 inserts six appointments *after* your script,
all with a booked_at of '2026-09-30 20:00'. Five are for Daniel Hartley (vet 8),
who has a live appointment on 2026-10-05 from 14:00 to 16:00 and a cancelled one
on 2026-10-06 from 16:05 to 16:50: 15:00 to 15:30 on the 5th, 16:00 to 16:20 on
the 5th, 16:10 to 16:30 on the 6th, 13:50 to 14:10 on the 5th, and 15:00 to
15:30 on the 5th again but with status 'cancelled'. The sixth is 15:00 to 15:30
on the 5th for another vet. The first and the fourth must be refused. Question
15 issues a `ROLLBACK`: committed work stands, and a transaction left open is
undone. Questions 10 to 13 are graded on what your script leaves behind.

| # | Construct |
|---|---|
| 10 | `DELETE FROM treatments WHERE kind = '...' AND appt_id IN (SELECT a.appt_id FROM appointments a JOIN pets p ON ... JOIN owners o ON ... WHERE o.plan = '...' AND a.starts_at >= '...')` |
| 11 | `UPDATE appointments SET status = 'cancelled', cancelled_at = '...' WHERE status = '...' AND pet_id IN (SELECT pet_id FROM pets WHERE died_on IS NOT NULL)` |
| 12 | `INSERT INTO treatments (appt_id, kind, qty, unit_cents) SELECT appt_id, '...', 1, CASE WHEN reason IN ('...', '...') THEN ... ELSE ... END FROM appointments WHERE status = '...' AND starts_at >= '...' AND starts_at < '...'` |
| 13 | `CREATE VIEW bills AS SELECT a.appt_id, a.pet_id, a.starts_at, COALESCE((SELECT SUM(t.qty * t.unit_cents) FROM treatments t WHERE ...), 0) AS billed_cents, COALESCE((SELECT SUM(...) FROM payments ...), 0) AS paid_cents FROM appointments a WHERE ...; INSERT INTO payments (...) SELECT b.appt_id, '...', b.billed_cents - b.paid_cents, '...' FROM bills b JOIN pets p ON ... WHERE ...` |
| 14 | `CREATE TRIGGER ... BEFORE INSERT ON appointments WHEN NEW.status IN ('...', '...') BEGIN SELECT RAISE(ABORT, '...') WHERE EXISTS (SELECT 1 FROM appointments a WHERE a.vet_id = NEW.vet_id AND a.status IN (...) AND a.starts_at < NEW.ends_at AND NEW.starts_at < a.ends_at); END` |
| 15 | `BEGIN; DELETE FROM payments WHERE appt_id IN (SELECT appt_id FROM appointments WHERE pet_id IN (SELECT pet_id FROM pets WHERE owner_id = 112)); DELETE FROM treatments WHERE ...; DELETE FROM appointments WHERE ...; DELETE FROM pets WHERE ...; DELETE FROM owners WHERE ...; COMMIT;` |

## Things the data does on purpose

- **6 clinics and 25 vets.** Mill Lane Vets closed on 2026-04-30 and its three
  vets left that day; Old Forge Vets opened on 2025-10-01. One vet, Zoe Abbott,
  has not started yet and has no appointment at all.
- **Every vet but the six partners reports to another vet**, question 1. The
  line runs two steps below the partner at the two smallest clinics and three at
  the other four, Hillcrest among them, question 2.
- **Appointment ids follow the order of BOOKING, not of the visits.** An
  appointment made weeks ahead has a lower id than one made on the day, so
  sorting by appt_id is not sorting by time, question 6.
- **Cancelled appointments keep their times**, and about half of those slots
  were given to another animal, so a cancelled appointment often overlaps a live
  one. Live appointments should not overlap each other, but emergencies are
  squeezed in: 72 pairs of attended appointments clash. 1,260 times one attended
  appointment begins the very minute another ends, which is not a clash,
  question 3.
- **70 owners have no pet on the books, and 173 pets have never had an
  appointment.** 93 owners have pets none of which has ever been seen; another
  27 have one unseen pet and another that has been in, question 4.
- **108 pets have died.** 76 owners have three or more pets of three or more
  species; for nine of them that is only true if the dead are counted, question
  5. Seven dead pets still have an appointment booked, question 11.
- **A pet is weighed at about three attended visits in four.** Charlie, pet 288,
  a dog born in May 2025, has fourteen weigh-ins and five other appointments,
  question 6.
- **Most quantities are 1, but not all**: medication comes in quantities up to 4
  and vaccines up to 2, so the sum of unit_cents is about a tenth short of what
  was billed, question 7. 357 attended appointments were free re-checks with no
  treatment at all.
- **Not every bill is paid.** 1,134 attended appointments have been billed more
  than has been paid, 93 of them from September 2026, when insurers have not yet
  settled; 38 of those 93 have no payment row at all, question 8. Petsure's
  animals account for 160 of the unpaid bills, 138 of them from before
  September, question 13.
- **289 payments are negative.** A refund is a negative payment: a surgery
  deposit returned after a cancellation, or one line of a bill given back.
- **Owners on the plus plan were charged for 7 microchips, 5 of them in 2026**,
  question 10.
- **812 appointments were no-shows, 36 of them in September 2026 and 4 of those
  on the 30th**, which a careless date test loses, question 12.
- **Joanna Zielinski, owner 112, has 3 pets, 65 appointments, 95 treatment lines
  and 70 payments**, question 15.
- **The data ends at 2026-09-30 23:59**, so an appointment with status 'booked'
  is always in the future, the latest of them on 13 November 2026.

## How the Python questions are graded

Every question in this set is a **function**: the editor defines a function with
the name the question gives, Run calls it once for each test input and shows
every call and its result in the output pane, and Check compares each result
with the reference function's. Values are compared, not their printed form --
but the type counts: a tuple is not a list, 90.0 is not 90, and the string 'yes'
is not True. A function that prints its answer instead of returning it returns
None, and None matches nothing. The inputs are everyday values in a vet's terms:
grams, clock times and cents for questions 1 to 5, text as it is typed on a
record for 6 to 10, lists of names, times and visits for 11 to 15. Each prompt
shows one or two example calls with their answers, and Run adds a few more,
including the empty list or the edge the question warns about.

**Nothing needs importing in this set.** Questions 3 and 15 return None when
there is nothing to find, questions 4, 12 and 15 are given a list of small
lists, and question 6 returns True or False.

Your code runs in a separate interpreter with a five-second limit, so a loop
that never ends is stopped and reported, not fatal. It cannot see the database,
the app, or any file. Tab inserts four spaces and Return keeps the indentation
of the line above.

# SQL

## 1 - Clinics and their vets (3)

A table that points at itself, read with a self-join and then with a recursive
CTE, and two appointments in one diary that overlap: a self-join with the
half-open overlap test.

1. **Who answers to whom** (Q1402)

   Every vet but a partner reports to another vet: the reports_to column of vets
   holds that vet's vet_id, and is NULL for a partner. List all 25 vets with
   their grade and the NAME of the vet they report to. The name is in the same
   table, so vets is joined to itself under two aliases, one playing the vet and
   one the boss. A partner has nobody above them and must still be in the list,
   with NULL for the boss: which kind of join keeps a row that finds no match?

   *Return: vet, grade, boss -- two names and a grade*

2. **Everyone under Ruth Jessop** (Q1403)

   Ruth Jessop (vet_id 10) is the partner at Hillcrest. List every vet below her
   at any depth: those who report to her are at depth 1, those who report to
   them at depth 2, and so on down. Ruth herself is not in the list. One
   self-join reaches one level; nobody knows in advance how many levels there
   are. A recursive CTE (WITH RECURSIVE) starts from the rows at depth 1 and
   keeps joining vets to what it has found so far, adding 1 to the depth each
   time, until a pass finds nobody.

   *Return: vet, grade, depth -- vet is the name*

3. **One vet, two animals, the same minutes** (Q1404)

   A vet can be with only one animal at a time, but emergencies get squeezed in.
   Find every pair of appointments, both with status 'attended', that belong to
   the same vet and overlap in time. An appointment is a half-open range from
   starts_at to ends_at: one that begins at the very minute another ends does
   NOT overlap it, and that happens over a thousand times. A self-join with the
   overlap test: each of the two starts before the other ends. Each pair once,
   the lower appt_id first.

   *Return: vet_id, first_appt, second_appt, first_starts, second_starts*

## 2 - Owners and pets (3)

NOT EXISTS with a join inside it, tied to the owner and not to one pet; WHERE
for a fact about a row and HAVING for two facts about a group; and LAG over the
order things happened in.

4. **Owners whose animals have never been in** (Q1405)

   Some owners registered their pets and have never brought one in. List the
   owners who have at least one pet and for whom NO appointment of any status
   exists for ANY of their pets, with how many pets each has. An appointment
   knows its pet and a pet knows its owner, so the question 'does this owner
   have an appointment?' is asked through pets. NOT EXISTS, with a join inside
   it, and tied to the owner -- not to one pet. Seventy owners have no pet at
   all and do not belong in the answer.

   *Return: owner_id, name, pets*

5. **A house full of different animals** (Q1406)

   Which owners have three or more LIVING pets (died_on is NULL) of three or
   more DIFFERENT species? Two tests on one group, both in HAVING: how many
   pets, and how many different species among them. The group is the owner. A
   pet that has died is not counted in either.

   *Return: owner_id, name, pets, species -- two names of columns that are counts*

6. **A puppy on the scales** (Q1407)

   Charlie (pet_id 288) is a dog born in May 2025. For each attended appointment
   at which he was weighed (weight_g is not NULL), give the day, the weight, and
   the gain since the weigh-in before it, which is NULL for the first. A window
   function that looks back one row does the subtraction's other half. The order
   that matters is the order of the visits, and appt_id is not that:
   appointments are numbered as they are BOOKED.

   *Return: day, weight_g, gain -- day is the date part of starts_at*

## 3 - Money and time (3)

A sum of quantity times price at the end of a four-table chain, two sums made
separately and joined so that neither multiplies the other, and timestamps
turned into seconds so that they can be subtracted.

7. **What each clinic billed in 2026** (Q1408)

   A treatment is one line of a bill: qty of something at unit_cents each, so
   the line costs qty times unit_cents. For appointments that started in 2026,
   give each clinic's name, the number of different appointments that were
   billed anything, and the total billed. The clinic is four tables from the
   money: a treatment knows its appointment, an appointment its vet, a vet their
   clinic. Treatments exist only on attended appointments, so no status test is
   needed.

   *Return: clinic, visits, billed_cents*

8. **September's bills that are not settled** (Q1409)

   For appointments that started on or after 2026-09-01, find those that were
   billed something and have not been paid in full: what was billed (the sum of
   qty times unit_cents), what has been paid (the sum of amount_cents, 0 if
   there is no payment at all), and the difference. An appointment has many
   treatments and many payments, so each is added up on its own, grouped by
   appointment, before the two meet. Many of these bills have had NO payment
   yet, so the payments side must not be allowed to throw the appointment away.

   *Return: appt_id, billed_cents, paid_cents, owing_cents*

9. **How long a visit lasts** (Q1410)

   For attended appointments, by reason: how many there were, their average
   length in minutes and the longest. starts_at and ends_at are text, and one
   piece of text cannot be taken from another. strftime can turn a timestamp
   into the number of SECONDS since 1970, a whole number that can be subtracted;
   sixty of those make a minute. The average is compared to two decimal places.

   *Return: reason, visits, avg_minutes, longest*

## 4 - Changing rows (3)

Writable, one statement each: a DELETE from a child table chosen by facts three
tables away, an UPDATE of two columns that must leave history alone, and an
INSERT ... SELECT with a CASE over one month of timestamps.

10. **Microchips are free on the plus plan** (Q1411)

    Owners on the 'plus' care plan should not have been charged for microchips
    this year. Delete every treatment of kind 'microchip' that is on an
    appointment starting 2026-01-01 or later, for a pet whose owner's plan is
    'plus'. The rows to go are treatments and nothing else: the appointments,
    the pets, the owners and every other line of those bills stay. The facts
    that pick them out are up to three tables away -- the date is on the
    appointment and the plan is on the owner -- so they are reached through a
    subquery on appt_id. One statement. Count the conditions.

    *Checked: treatments by kind, by whether the owner is on the plus plan, and by whether the appointment is in 2026: how many and their total*

11. **Appointments for animals that have died** (Q1412)

    A few pets have died with an appointment still in the diary. Cancel every
    appointment that has status 'booked' and belongs to a pet whose died_on is
    not NULL: set its status to 'cancelled' and its cancelled_at to exactly
    '2026-09-30 18:00'. Those pets' earlier appointments -- attended, missed or
    already cancelled -- are history and must not change. A CHECK ties the two
    columns together, so both are set in the one UPDATE.

    *Checked: appointments by status, for pets that have died and for the rest: how many, how many have a cancelled_at, and how many were cancelled at '2026-09-30 18:00'*

12. **A fee for not turning up** (Q1413)

    From September 2026 a missed appointment is charged for. For every
    appointment with status 'no_show' that started in September 2026, insert one
    treatment: kind 'consultation', qty 1, and a unit_cents of 1500 if the
    reason was 'checkup' or 'vaccination' and 3000 for any other reason. INSERT
    ... SELECT makes one new row for each row a query returns, and a CASE
    chooses the price. starts_at is a timestamp, not a date: '2026-09-30 10:15'
    sorts AFTER '2026-09-30', so think about how to say 'in September' so that
    the last day is in it.

    *Checked: treatments by the status of their appointment and kind: how many and their total; and no_show appointments with a treatment, by day, for the last three days of the month*

## 5 - Procedures (3)

Writable questions of several steps. SQLite has no CREATE PROCEDURE: a view
stores a query for later statements to read, a trigger body is a rule the
database runs for you, and a transaction makes five deletes stand or fall
together.

13. **A view of every bill, and Petsure settles up** (Q1414)

    Two steps. First create a VIEW called bills, with one row for each ATTENDED
    appointment and exactly these columns: appt_id, pet_id, starts_at,
    billed_cents (the sum of qty times unit_cents over its treatments, 0 if it
    has none) and paid_cents (the sum of its payments, 0 if none). Many
    treatments and many payments hang off one appointment: work each sum out on
    its own. Then use the view. The insurer Petsure has agreed to clear whatever
    is still owing on its animals' older bills: for every bill where the pet's
    insurer is 'Petsure', the appointment started BEFORE 2026-09-01, and
    billed_cents is more than paid_cents, INSERT one payment of exactly the
    difference, method 'insurance', paid_at '2026-09-30 16:00'.

    *Checked: the view's rows and two totals; payments made at 16:00 and their total; Petsure bills from before September still owing; bills owing anywhere*

14. **No vet in two places at once** (Q1415)

    Stop new double bookings at the door. Create a trigger that fires BEFORE
    INSERT ON appointments and refuses the new row -- RAISE(ABORT, ...) with a
    message of your choice -- when the new appointment is live and the same vet
    already has a live appointment that overlaps it in time. Live means status
    'booked' or 'attended', for the new row and for the one it collides with.
    Inside the trigger NEW is the row about to go in. The overlap test is the
    one from the reading question: half-open, so an appointment starting the
    minute another ends is fine. The question then tries six appointments.
    Daniel Hartley (vet 8) has a live one on 2026-10-05 from 14:00 to 16:00 and
    a CANCELLED one on 2026-10-06 from 16:05 to 16:50.

    *Checked: which of the six test appointments got in*

15. **An owner asks to be forgotten** (Q1416)

    Joanna Zielinski (owner_id 112) has moved away and asked for everything the
    group holds about her and her animals to be removed. In ONE transaction,
    delete her pets' payments, her pets' treatments, her pets' appointments, her
    pets, and her own row in owners. Foreign keys are enforced, so a row cannot
    be deleted while another row still points at it: the order runs from the
    bottom of the chain to the top. Each DELETE names one table, and reaches its
    rows through the tables above it with IN and a subquery -- a payment knows
    only its appointment, the appointment its pet, the pet its owner. The
    question then issues a ROLLBACK: committed work survives it.

    *Checked: rows left in each of the five tables, what is left of the treatments and payments totals, and whether owner 112 is still there*

# Python

## 1 - Numbers at the surgery (5)

A format spec for decimal places, a clock time taken apart and put back, a loop
that keeps the last real value, a sum of products, and a division with its
guard.

1. **Grams on the scales, kilos on the card** (P671)

   The scales give grams and the record card wants kilos. Write a function
   `kilos(grams)` that returns the weight in kilograms as text, ALWAYS with two
   digits after the point, followed by a space and 'kg'. Dividing by 1000 gives
   the number; inside an f-string's braces a format spec after a colon fixes how
   many decimal places are shown.

   ```
   kilos(4250) -> '4.25 kg'
   kilos(4500) -> '4.50 kg'
   ```

   *Return: a string.*

2. **When does the appointment end?** (P672)

   An appointment starts at a time written 'HH:MM' and lasts a number of
   minutes. Write a function `add_minutes(clock, minutes)` that returns the time
   it ends, written the same way, two digits each side of the colon. It never
   runs past midnight. Turn the start into minutes since midnight, add, and turn
   the total back: // 60 gives the hours and % 60 the minutes left over.

   ```
   add_minutes('09:50', 25) -> '10:15'
   add_minutes('14:00', 120) -> '16:00'
   ```

   *Return: a string.*

3. **The last weight on record** (P673)

   A pet's visits are listed in order with the weight recorded at each, or None
   if it was not weighed. Write a function `last_weight(weights)` that returns
   the most recent weight that was actually recorded, or None if there is none.
   The answer is the last item that is not None, which is not always the last
   item. Compare with None using `is not`.

   ```
   last_weight([4200, None, 4350, None]) -> 4350
   last_weight([None, None]) -> None
   ```

   *Return: an int, or None.*

4. **Adding up the bill** (P674)

   A bill is a list of lines, and each line is a small list of two numbers: a
   quantity and the price of one, in cents. Write a function `bill_total(lines)`
   that returns what the whole bill comes to. A line costs its quantity TIMES
   its price. An empty bill comes to 0. A for loop can unpack each line into two
   names as it goes.

   ```
   bill_total([[1, 4800], [3, 1200], [1, 6500]]) -> 14900
   bill_total([]) -> 0
   ```

   *Return: an int.*

5. **What share turned up?** (P675)

   Of the appointments booked on a day, some were attended. Write a function
   `percent_seen(attended, booked)` that returns the share attended as a
   whole-number percentage, any fraction dropped. On a day with no appointments
   at all, booked is 0 and the answer is 0 -- dividing by zero is an error, so
   that case is dealt with first. Multiply before you divide, and divide with
   the operator that keeps whole numbers.

   ```
   percent_seen(45, 50) -> 90
   percent_seen(1, 3) -> 33
   percent_seen(0, 0) -> 0
   ```

   *Return: an int.*

## 2 - Words on the record (5)

len with isdigit, the last word by a negative index, a capital letter without
capitalize, in to test a letter against several, and find with a slice.

6. **Is that a microchip number?** (P676)

   A microchip number is exactly fifteen digits and nothing else. Write a
   function `chip_ok(code)` that returns True when the text is one, and False
   when it is too short, too long, or has anything in it that is not a digit --
   a letter, a space. len measures a string, a string method says whether it is
   all digits, and `and` joins two tests.

   ```
   chip_ok('982000123456789') -> True
   chip_ok('98200012345678') -> False
   ```

   *Return: a bool.*

7. **Filed under the surname** (P677)

   Record cards are filed by surname, which for this purpose is simply the LAST
   word of the name. Write a function `surname(name)` that returns it. A name
   has at least one word and may have middle names and stray spaces. split with
   no argument cuts at any run of spaces, and a negative index counts from the
   end.

   ```
   surname('Joanna Zielinski') -> 'Zielinski'
   surname('Ruth Mary Jessop') -> 'Jessop'
   ```

   *Return: a string.*

8. **A note that starts with a capital** (P678)

   Clinical notes should start with a capital letter. Write a function
   `sentence_case(note)` that returns the note with its first character made a
   capital and every other character left EXACTLY as it was -- names and
   abbreviations inside the note keep their own capitals. An empty note is
   returned empty. note[0] is the first character and note[1:] is the rest.

   ```
   sentence_case('given by Dr Evans') -> 'Given by Dr Evans'
   sentence_case('') -> ''
   ```

   *Return: a string.*

9. **A dog, an iguana** (P679)

   A letter reads 'we saw your dog today' or 'we saw your iguana'; a reminder
   says 'a dog' or 'an iguana'. Write a function `with_article(animal)` that
   returns the animal's name with 'an' in front if it begins with a vowel -- a,
   e, i, o or u, capital or small -- and 'a' otherwise, a space between. The
   name itself is returned as it was given. `in` tests whether a character is
   one of the characters in a string.

   ```
   with_article('dog') -> 'a dog'
   with_article('iguana') -> 'an iguana'
   with_article('Owl') -> 'an Owl'
   ```

   *Return: a string.*

10. **The warning in square brackets** (P680)

    Reception puts a warning in square brackets somewhere in a pet's note. Write
    a function `in_brackets(note)` that returns the text between the first '['
    and the ']' after it, without the brackets themselves, or '' if the note has
    no '['. A note never has one bracket without the other. find gives the
    position of a character, or -1 if it is not there, and a slice takes what
    lies between two positions.

    ```
    in_brackets('Bella [nervous] bites when cornered') -> 'nervous'
    in_brackets('no warnings') -> ''
    ```

    *Return: a string.*

## 3 - Lists in the diary (5)

max with a key, pairs unpacked in the for, enumerate from one, % to go round a
list, and the latest match in a list of rows.

11. **The longest name on the list** (P681)

    The label printer needs to know the longest name it will meet. Write a
    function `longest_name(names)` that returns the name with the most
    characters; the first of them if several are equally long; and '' for an
    empty list. max finds the largest item, and it can be told what 'largest'
    means by handing it a function as key.

    ```
    longest_name(['Pip', 'Bramble', 'Rex']) -> 'Bramble'
    longest_name(['Milo', 'Luna', 'Coco']) -> 'Milo'
    ```

    *Return: a string.*

12. **Minutes booked in a morning** (P682)

    A vet's appointments are a list of pairs, each the start and the end of one
    appointment in minutes since midnight. Write a function
    `minutes_booked(appts)` that returns the total number of minutes booked: for
    each appointment its end less its start, all added together. No
    appointments, no minutes. Unpack each pair into two names in the for.

    ```
    minutes_booked([[540, 560], [570, 600], [600, 645]]) -> 95
    minutes_booked([]) -> 0
    ```

    *Return: an int.*

13. **The waiting list, numbered** (P683)

    The waiting-room screen shows the queue with a number in front of each name.
    Write a function `numbered(names)` that returns a list of lines: the
    position counted from 1, a full stop, a space, and the name. enumerate hands
    over a counter with each item, and can be told where to start counting.

    ```
    numbered(['Bella', 'Milo']) -> ['1. Bella', '2. Milo']
    numbered([]) -> []
    ```

    *Return: a list of strings.*

14. **The vets take turns** (P684)

    Walk-in patients are shared out in turn: the first to the first vet, the
    second to the second, and after the last vet it goes back to the first.
    Write a function `take_turns(vets, n)` that returns a list of n names: which
    vet takes each of n patients. There is always at least one vet. The
    remainder operator % brings a counter back to 0 when it reaches the length
    of the list.

    ```
    take_turns(['Priya', 'Owen', 'Lucy'], 5) -> ['Priya', 'Owen', 'Lucy', 'Priya', 'Owen']
    take_turns(['Ruth'], 3) -> ['Ruth', 'Ruth', 'Ruth']
    ```

    *Return: a list of strings.*

15. **When was that pet last in?** (P685)

    The visit log is a list of rows in date order, each a pet's name and a date
    as text. Write a function `last_visit(log, pet)` that returns the date of
    that pet's most recent visit, or None if the pet is not in the log. The log
    is in order, so the most recent visit is the LAST row with that name. Unpack
    each row into a name and a date.

    ```
    last_visit([['Bella', '2026-03-02'], ['Milo', '2026-03-09'], ['Bella', '2026-06-15']], 'Bella') -> '2026-06-15'
    last_visit([['Bella', '2026-03-02']], 'Rex') -> None
    ```

    *Return: a string, or None.*

## The one concept with no question here

**Alias scope follows clause order.** SQLite accepts a `SELECT` alias in `WHERE`
where Postgres and SQL Server do not, so it cannot be graded here. Keep the rule
for portability, and reach for a CTE when you want a real column to filter on.

---

Every question is recorded in [QUESTIONS.md](QUESTIONS.md), along with the
2,071 retired ones.

Stuck? Ask and I'll walk through the approach rather than hand over the
answer -- unless you want the answer, in which case say so.
