# SQL and Python practice exercises

Thirty questions in two tabs. **Fifteen SQL** on the vet-clinic schema, the
second set on it. Ten questions use a tool these tables have not met: a ranking
window, an outer join kept for its empty side, COUNT of a column with a
percentage, GROUP_CONCAT, CASE bands, a running total, a swap by CASE, an
upsert, an AFTER UPDATE trigger, and ALTER TABLE with a trigger behind it. Five
return to what the first set needed hints on, in a new task: the order of the
columns in an INSERT ... SELECT, closing BOTH ends of a range of timestamps, the
overlap of two ranges, and a total tested in HAVING. Two tools per question,
with the tiers named by task. Nine read the data and **six change it**: three
single statements and three procedures of several steps. The prompts name the
tool but do not write the statement. **Fifteen Python** at the easy level of the
last sixteen sets: everyday tasks over plain lists and strings in a vet's terms,
with no maths, no dicts and nothing to import.

**The database is the one the last set used.** If the app offers to re-seed when
it starts, accept; from a terminal it is `python seed.py`.

| Stage | SQL questions |
|---|---|
| 1 - Clinics and their vets | 1-3 |
| 2 - Owners and pets | 4-6 |
| 3 - Money and time | 7-9 |
| 4 - Changing rows | 10-12 |
| 5 - Procedures | 13-15 |

| Stage | Python questions |
|---|---|
| 1 - Counting and money | 1-5 |
| 2 - Text on the screen | 6-10 |
| 3 - Lists and rows | 11-15 |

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

Questions 10 to 15 change the data. 10 to 12 are one statement each: an UPDATE
and two INSERTs. 13 to 15 are **procedures**. SQLite has no CREATE PROCEDURE,
variables, loops or TRY/CATCH; what it has instead is the trigger body, which is
stored in the database and runs when something calls it, the script whose steps
depend on each other, and the transaction, whose steps all happen or none do.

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

**Run it twice and it fails.** After a script that adds a column or creates a
trigger, a second Run stops because the first one's is still there: press Reset.
The same goes for a script that stopped half-way with its transaction open.
`BEGIN;` opens a transaction and `COMMIT;` makes everything since permanent; the
sandbox does not commit for you.

**Before an INSERT ... SELECT, run the SELECT on its own.** The columns of its
result are matched to the columns named after INSERT INTO by position, so read
the two lists side by side. Before an UPDATE, run its WHERE as a SELECT
COUNT(*): 103 pets change in question 10, and 14 surgeries qualify in question
12.

**Driver statements.** Question 13 first adds a payment of 20,000 cents to
appointment 22922 and then cancels five appointments: 23006 (a surgery the next
morning), 23108 and 22922 (surgeries days away), 22776 (a check-up with nothing
paid), all at '2026-09-30 19:30', and 22992 (a surgery at 09:00 on 2 October) at
'2026-09-30 09:00', exactly 48 hours ahead. Question 14 inserts four
appointments: attended ones on 2026-09-30 for pet 5 and for pet 3600, which has
never been seen; an attended one dated 2025-03-03 for pet 8, typed in late; and
a booked one in October for pet 7. Question 15 issues a `ROLLBACK`: committed
work stands, and a transaction left open is undone. Questions 10 to 12 are
graded on what your script leaves behind.

| # | Construct |
|---|---|
| 10 | `UPDATE pets SET insurer = CASE insurer WHEN '...' THEN '...' WHEN '...' THEN '...' ELSE insurer END WHERE owner_id IN (SELECT owner_id FROM owners WHERE town = '...')` |
| 11 | `INSERT INTO clinics (name, town, opened_on) VALUES ('...', '...', '...'), ('...', '...', '...') ON CONFLICT (name) DO UPDATE SET town = excluded.town` |
| 12 | `INSERT INTO appointments (pet_id, vet_id, booked_at, starts_at, ends_at, reason, status) SELECT pet_id, vet_id, '...', strftime('%Y-%m-%d %H:%M', starts_at, '+14 days'), strftime('%Y-%m-%d %H:%M', starts_at, '+14 days', '+20 minutes'), '...', '...' FROM appointments WHERE status = '...' AND reason = '...' AND starts_at >= '...' AND starts_at < '...'` |
| 13 | `CREATE TRIGGER ... AFTER UPDATE OF status ON appointments WHEN NEW.status = '...' AND OLD.status = '...' AND julianday(NEW.starts_at) - julianday(NEW.cancelled_at) >= 2 AND (SELECT SUM(amount_cents) FROM payments WHERE appt_id = NEW.appt_id) > 0 BEGIN INSERT INTO payments (...) VALUES (NEW.appt_id, NEW.cancelled_at, -(SELECT SUM(...) ...), '...'); END` |
| 14 | `ALTER TABLE pets ADD COLUMN last_seen TEXT; UPDATE pets SET last_seen = (SELECT MAX(date(a.starts_at)) FROM appointments a WHERE a.pet_id = pets.pet_id AND ...); CREATE TRIGGER ... AFTER INSERT ON appointments WHEN NEW.status = '...' BEGIN UPDATE pets SET last_seen = date(NEW.starts_at) WHERE pet_id = NEW.pet_id AND (last_seen IS NULL OR last_seen < date(NEW.starts_at)); END` |
| 15 | `BEGIN; UPDATE appointments SET vet_id = 7 WHERE vet_id = 8 AND status = '...' AND starts_at >= '...' AND starts_at < '...' AND NOT EXISTS (SELECT 1 FROM appointments o WHERE o.vet_id = 7 AND o.status IN (...) AND o.starts_at < appointments.ends_at AND appointments.starts_at < o.ends_at); UPDATE appointments SET status = '...', cancelled_at = '...' WHERE ...; COMMIT;` |

## Things the data does on purpose

- **23 of the 25 vets had an attended appointment in 2026.** No two of a
  clinic's leaders are level, so RANK, DENSE_RANK and ROW_NUMBER agree on the
  top two, question 1.
- **Five vets saw nobody in September 2026**: the three who left when Mill Lane
  closed on 2026-04-30, one who left in November 2025, and Zoe Abbott, who has
  not started and has no appointment of any kind, question 2.
- **Appointments run into each other's time.** Four attended appointments at
  Hillcrest were in progress during the power cut of 2026-03-10, 10:15 to 11:30;
  one of them had begun at 10:05, question 3.
- **No bird or reptile has a microchip or an insurer.** 604 of the 1,766 dogs
  are insured, 34.2 per cent; worked out in whole numbers it is 34, question 4.
- **69 owners have exactly four living pets**, and some have two pets with the
  same name, question 5.
- **Only 13 of the 1,715 living dogs are under a year old**; 587 are eight or
  more, question 6.
- **A timestamp sorts after its own date.** '2026-03-14 09:00' is greater than
  '2026-03-14', so a range that ends at the bare date leaves that day out.
  Riverside had 67 attended appointments from Monday 9 to Saturday 14 March
  2026, seven of them on the Saturday, question 7. Fourteen surgeries were
  attended from Monday 21 to Friday 25 September 2026, one of them on the
  Friday, question 12.
- **Old Forge Vets opened in October 2025** and has billed 19,114,900 cents in
  its first twelve months, question 8.
- **Seven owners were billed more than 400,000 cents in 2026**, six of them only
  by adding their pets together. No single treatment line reaches that, question
  9.
- **Settle has 65 pets with Petsure, 38 with Tailwind, 16 with Fourpaws and 282
  with no insurer**, question 10.
- **A clinic's name is UNIQUE**, which is what lets an upsert find the clinic
  that is already there, question 11.
- **A surgery takes a deposit of 5,000 cents when it is booked**, so a booked
  surgery has one payment before it happens and a booked check-up has none,
  question 13.
- **3,522 of the 3,715 pets have had an attended appointment.** Pet 3600 never
  has; pet 8 was last in on 2026-09-24, question 14.
- **Daniel Hartley, vet 8, has four booked appointments on 2026-10-02 and one
  already cancelled.** Aisha Ghani, vet 7, has two that day, at 09:00 to 09:20
  and 10:50 to 11:10, and his 09:00 and his surgery from 09:15 both run into the
  first of them, question 15.
- **The data ends at 2026-09-30 23:59**, so an appointment with status 'booked'
  is always in the future, the latest of them on 13 November 2026.

## How the Python questions are graded

Every question in this set is a **function**: the editor defines a function with
the name the question gives, Run calls it once for each test input and shows
every call and its result in the output pane, and Check compares each result
with the reference function's. Values are compared, not their printed form --
but the type counts: a tuple is not a list, 4850.0 is not 4850, and the string
'6' is not the number 6. A function that prints its answer instead of returning
it returns None, and None matches nothing. The inputs are everyday values in a
vet's terms: cents, days and grams for questions 1 to 5, text as it is typed for
6 to 10, lists of names, dates and rows for 11 to 15. Each prompt shows one or
two example calls with their answers, and Run adds a few more, including the
empty list or the edge the question warns about.

**Nothing needs importing in this set.** Question 5 is the first for a long time
to want a while loop, question 11 returns a list of two lists, questions 13 and
15 are given a list of small lists, and question 15 returns None for an empty
list.

Your code runs in a separate interpreter with a five-second limit, so a loop
that never ends is stopped and reported, not fatal. It cannot see the database,
the app, or any file. Tab inserts four spaces and Return keeps the indentation
of the line above.

# SQL

## 1 - Clinics and their vets (3)

A ranking window that starts again for each clinic, an outer join used to find
the vets it could not match, and the overlap test against two fixed timestamps.

1. **The two busiest vets at each clinic** (Q1417)

   Count each vet's attended appointments that started in 2026 (status
   'attended', starts_at from 2026-01-01). Then, clinic by clinic, keep the two
   vets with the most, with their place: 1 for the busiest at that clinic, 2 for
   the next. A ranking window function, laid over the grouped query, numbers the
   vets in order of their counts, and PARTITION BY makes the numbering start
   again for each clinic. A window's result cannot be tested where it is made,
   so the test on the place goes in an outer query.

   *Return: clinic, vet, visits, place -- two names and two numbers*

2. **Vets who saw nobody in September** (Q1418)

   Which vets had NO attended appointment that started in September 2026 -- from
   2026-09-01 up to but not including 2026-10-01? Some have left, and one has
   not started. 'No matching row' is found by an outer join from the vets to the
   appointments, keeping the vets for whom the appointment side came back empty.
   What makes an appointment count -- its status and its month -- is part of the
   matching, so it belongs where the match is made.

   *Return: vet_id, name, left_on*

3. **The power cut at Hillcrest** (Q1419)

   Hillcrest (clinic 3) lost its power on 2026-03-10 from 10:15 until 11:30.
   Which attended appointments at that clinic were in progress at any moment
   during the cut? The cut is a range of time and so is each appointment, both
   half-open. An appointment that began before 10:15 and was still going when
   the lights went out counts, exactly as one that began during the cut does.
   The overlap test again, this time against two fixed timestamps: each range
   starts before the other ends.

   *Return: appt_id, vet, starts_at, ends_at -- vet is the vet's name*

## 2 - Owners and pets (3)

COUNT of a column to count what is not NULL, with a percentage that must not be
divided in whole numbers; GROUP_CONCAT to put a group's values on one line; and
CASE to make bands that can be grouped.

4. **Chipped and insured, by species** (Q1420)

   For each species: how many pets there are, how many have a microchip, how
   many are insured, and the insured as a percentage of the species, rounded to
   one decimal place. microchip and insurer are NULL for a pet that has none,
   and COUNT of a column counts only the rows where it is not NULL, so no WHERE
   and no CASE is needed. Dividing one whole number by another throws the
   fraction away; make one side a decimal first.

   *Return: species, pets, chipped, insured, pct_insured*

5. **Four pets on one line** (Q1421)

   For each owner with exactly four LIVING pets (died_on is NULL), give the
   owner and the four names as ONE piece of text: in alphabetical order,
   separated by a comma and a space, like 'Finn, Rolo, Shadow, Toffee'.
   GROUP_CONCAT is an aggregate that glues a group's values together. It takes
   the separator as a second argument, and an ORDER BY written inside its
   brackets, after the arguments, decides the order they are glued in. Two pets
   of one owner may share a name; both appear.

   *Return: owner_id, name, pet_names -- name is the owner's*

6. **Puppies, adults and seniors** (Q1422)

   Put every LIVING dog into an age band as of 2026-09-30: 'puppy' if it is
   under 1 year old, 'adult' from 1 year to under 8, 'senior' at 8 or more. Age
   in years is the number of days from born_on to 2026-09-30, by julianday,
   divided by 365.25. For each band give the number of dogs and how many of them
   are insured. A CASE expression makes the band, and it can be grouped by. CASE
   takes the FIRST branch that is true, so the order of the branches is part of
   the answer.

   *Return: band, dogs, insured*

## 3 - Money and time (3)

A range of timestamps with both ends stated, a running total laid over a grouped
query, and a sum tested in HAVING with the right thing grouped.

7. **One week at Riverside, day by day** (Q1423)

   Riverside (clinic 1) opens Monday to Saturday. For the week of Monday
   2026-03-09 to Saturday 2026-03-14, both days included, give each day's number
   of attended appointments at that clinic and the number of different vets who
   had one. starts_at is a timestamp: 'on or before the 14th' written against
   the bare date leaves out everything that happened ON the 14th, because
   '2026-03-14 09:00' sorts after '2026-03-14'. Close the far end of the range
   so that the whole of Saturday is inside it.

   *Return: day, visits, vets -- day is the date part of starts_at*

8. **Old Forge's billing as it mounts up** (Q1424)

   Old Forge Vets (clinic 5) opened in October 2025. For each month since,
   written 'YYYY-MM' from the appointment's starts_at, give what the clinic
   billed -- the sum of qty times unit_cents over its treatments -- and the
   running total: that month and every month before it added together. A window
   SUM with an ORDER BY in its OVER adds up everything from the first row to the
   current one, and it can be laid over a grouped query: a SUM of the group's
   SUM.

   *Return: month, billed_cents, running_cents*

9. **The owners with the biggest bills this year** (Q1425)

   Which owners were billed more than 400,000 cents in all for appointments that
   started in 2026 -- every treatment of every one of their pets added together?
   The owner is three joins from the money: a treatment knows its appointment,
   the appointment its pet, the pet its owner. The test is on an owner's total,
   a whole group, so it belongs in HAVING, and the group is the OWNER: an owner
   whose two pets cost 250,000 each qualifies, though neither pet does.

   *Return: owner_id, name, billed_cents*

## 4 - Changing rows (3)

Writable, one statement each: an UPDATE that swaps two values with CASE, an
INSERT that updates instead when the row is already there, and an INSERT ...
SELECT of seven columns matched by position.

10. **Two insurers entered the wrong way round** (Q1426)

    At registration in Settle the two commonest insurers were mixed up. For
    every pet whose OWNER's town is 'Settle': a pet recorded with 'Petsure' is
    really with 'Tailwind', and a pet recorded with 'Tailwind' is really with
    'Petsure'. Pets with 'Fourpaws' or with no insurer are correct as they
    stand, and so is every pet elsewhere. In ONE UPDATE: a CASE on the right of
    SET decides each row's new value from its old one. Two UPDATEs, one after
    the other, cannot do a swap. Mind what a CASE gives a row that none of its
    branches names.

    *Checked: pets by insurer, for Settle and for everywhere else: how many, and the sum of their pet_ids*

11. **A clinic moves, and a clinic opens** (Q1427)

    Head office sends two lines, each a clinic's name, its town and an opening
    date: ('Old Forge Vets', 'Northallerton', '2026-10-12') and ('Dale End
    Vets', 'Grassington', '2026-10-12'). The rule: if no clinic has that name,
    add it. If one has, it has MOVED -- set its town to the new one and leave
    everything else about it, its opened_on included, as it was. The name column
    of clinics is UNIQUE. One INSERT of both rows with an ON CONFLICT clause
    that says what to do instead when a row collides: inside DO UPDATE, the row
    that was refused is called excluded.

    *Checked: every clinic's id, name, town and opened_on*

12. **A check-up two weeks after surgery** (Q1428)

    Every animal that had surgery in the week of Monday 2026-09-21 to Friday
    2026-09-25 (status 'attended', reason 'surgery', both days included) gets a
    follow-up. Insert one appointment for each: the same pet and vet, booked_at
    '2026-09-30 17:00', starting exactly 14 days after the surgery started, at
    the same time of day, and ending 20 minutes later, reason 'checkup', status
    'booked'. An INSERT ... SELECT fills the columns BY POSITION, first to
    first. datetime() adds seconds to its answer; strftime with '%Y-%m-%d %H:%M'
    takes the same '+14 days' modifiers and keeps the table's format.

    *Checked: the appointments booked at 17:00 that day, by date: how many, sums of pet and vet ids, first start, last end, minutes, checkups booked*

## 5 - Procedures (3)

Writable questions of several steps. SQLite has no CREATE PROCEDURE: a trigger
body is a rule the database runs for you, a column is added and then kept right,
and a transaction holds two UPDATEs that only work in one order.

13. **Cancel in good time and the money goes back** (Q1429)

    Make refunds automatic. Create a trigger that fires AFTER UPDATE OF status
    ON appointments. When an appointment goes from 'booked' to 'cancelled', and
    it was cancelled AT LEAST 48 hours before it was due to start (starts_at
    less cancelled_at, by julianday, is 2 or more), and money has been paid on
    it (its payments sum to more than 0), the trigger inserts one payment that
    gives it all back: minus that sum, method 'card', paid_at the cancelled_at.
    Otherwise it does nothing. OLD and NEW are the row before and after the
    change, and a WHEN clause holds the conditions. The question then pays
    20,000 more on one surgery and cancels five appointments.

    *Checked: every payment on the five test appointments*

14. **When was each pet last seen?** (Q1430)

    Three steps. Add a column last_seen to pets with ALTER TABLE ... ADD COLUMN;
    it holds a date as text and starts NULL. Fill it: for each pet the latest
    DATE on which it had an attended appointment (the date part of starts_at),
    left NULL for a pet never seen. Then keep it right: a trigger AFTER INSERT
    ON appointments that, when the new appointment is 'attended', sets that
    pet's last_seen to the new appointment's date -- but only if the pet has no
    last_seen yet or the new date is LATER. Paper records get typed in late, and
    an old visit must not move the date backwards. The question then inserts
    four appointments.

    *Checked: pets, how many have a last_seen and the latest; and the last_seen of pets 5, 7, 8 and 3600*

15. **A vet is off sick tomorrow** (Q1431)

    Daniel Hartley (vet 8) will be off on 2026-10-02. In ONE transaction, two
    steps whose order matters. First move each of his 'booked' appointments that
    start on that day to Aisha Ghani (vet 7) -- but only where she is free: she
    has no appointment of her own with status 'booked' or 'attended' that
    overlaps it, by the half-open test. Then cancel whatever he still has
    'booked' that day: status 'cancelled', cancelled_at exactly '2026-10-01
    17:00'. His appointment that day that is cancelled already stays as it is.
    An UPDATE's NOT EXISTS can compare the row being updated with other rows of
    the same table. A ROLLBACK follows: committed work survives it.

    *Checked: every appointment of vets 7 and 8 on that day: its vet, status and cancelled_at*

# Python

## 1 - Counting and money (5)

Rounding with floor division, a counter, a total that only some items join, int
on each character of a text, and a while loop.

1. **Prices end in 00 or 50** (P686)

   The clinics price everything to the nearest 50 cents. Write a function
   `round_to_50(cents)` that takes a whole number of cents, never negative, and
   returns the nearest multiple of 50; an amount exactly half way between two
   goes UP. Whole numbers only: add half of 50, then use // to count how many
   whole fifties fit, and multiply back.

   ```
   round_to_50(4830) -> 4850
   round_to_50(4820) -> 4800
   round_to_50(4825) -> 4850
   ```

   *Return: an int.*

2. **How many are overdue?** (P687)

   For each pet the system knows how many days it is since its last booster.
   Write a function `count_overdue(days, limit)` that returns how many of the
   numbers in the list are MORE than the limit. A pet exactly at the limit is
   not overdue yet. A counter that starts at 0 and goes up by one each time the
   test passes.

   ```
   count_overdue([400, 365, 30, 500], 365) -> 2
   count_overdue([], 365) -> 0
   ```

   *Return: an int.*

3. **How much was given back?** (P688)

   Payments are amounts in cents, and a refund is a NEGATIVE amount. Write a
   function `refunds_total(payments)` that returns the total refunded as a
   POSITIVE number: add up the negative amounts only, and turn the answer round.
   No refunds, or no payments at all, gives 0.

   ```
   refunds_total([5000, -5000, 12000, -1200]) -> 6200
   refunds_total([4800, 2200]) -> 0
   ```

   *Return: an int.*

4. **The digits of a chip number, added up** (P689)

   A simple check on a mistyped microchip number is to add up its digits. Write
   a function `digit_sum(code)` that takes a text made only of digits and
   returns the sum of them: for '123' that is 1 + 2 + 3. An empty text gives 0.
   A for loop over a string hands over one character at a time, and each
   character is still text until int makes it a number.

   ```
   digit_sum('123') -> 6
   digit_sum('982000123456789') -> 64
   ```

   *Return: an int.*

5. **How many weeks on the diet?** (P690)

   An overweight cat is put on a diet and loses the same number of grams every
   week. Write a function `weeks_to_target(weight, target, loss)` that returns
   how many whole weeks it takes until the weight is AT OR BELOW the target. A
   cat already at or below it needs 0 weeks. loss is more than 0. A while loop
   repeats for as long as its test is true: take a week's loss off, count the
   week, and test again.

   ```
   weeks_to_target(5200, 4500, 200) -> 4
   weeks_to_target(4500, 4500, 200) -> 0
   ```

   *Return: an int.*

## 2 - Text on the screen (5)

strip to find a blank, a string multiplied by a length, a rule for what to keep,
startswith with a tuple, and the parts of a date in another order.

6. **Is the note blank?** (P691)

   The form will not save a visit with a blank note. Write a function
   `is_blank(note)` that returns True when the note is empty OR is made of
   nothing but spaces and tabs, and False when it has any other character in it,
   a single '0' included. strip removes the white space from both ends; think
   about what is left of a note that was all white space.

   ```
   is_blank('   ') -> True
   is_blank(' recheck ') -> False
   ```

   *Return: a bool.*

7. **A title with a line under it** (P692)

   Printed reports put a row of dashes under each heading, exactly as long as
   the heading. Write a function `underline(title)` that returns the title, a
   newline character, and then one '-' for every character of the title. A
   string can be multiplied by a number, and len gives the number.

   ```
   underline('Bella') -> 'Bella\n-----'
   underline('X') -> 'X\n-'
   ```

   *Return: a string.*

8. **A phone number, digits only** (P693)

   Owners type their phone numbers with spaces, hyphens, brackets and plus
   signs. Write a function `digits_only(phone)` that returns a string holding
   only the digits, in their original order, and '' if there are none. Build the
   answer one character at a time, keeping a character only if it is a digit.

   ```
   digits_only('01756 123-456') -> '01756123456'
   digits_only('(01423) 55 66 77') -> '01423556677'
   ```

   *Return: a string.*

9. **Is that one of the vets?** (P694)

   Staff names are typed with a title. Write a function `is_doctor(name)` that
   returns True when the name BEGINS with 'Dr' followed by a space or by a full
   stop -- in capitals or not -- and False otherwise. 'Andrew' has the letters
   d-r inside it, and 'Drew' begins with them, and neither is a doctor. A
   string's startswith method tests the beginning, and it accepts a tuple of
   several beginnings to try.

   ```
   is_doctor('Dr Priya Chandra') -> True
   is_doctor('Andrew Farrow') -> False
   ```

   *Return: a bool.*

10. **A date the way letters write it** (P695)

    The database writes dates as year, month, day with hyphens; letters to
    owners write day, month, year with slashes. Write a function `uk_date(iso)`
    that turns 'YYYY-MM-DD' into 'DD/MM/YYYY'. The digits stay exactly as they
    are, leading zeros and all; only the order of the three parts and the
    separator change. split cuts the text into its parts.

    ```
    uk_date('2026-09-30') -> '30/09/2026'
    uk_date('2025-01-07') -> '07/01/2025'
    ```

    *Return: a string.*

## 3 - Lists and rows (5)

Two piles from one pass, a list rebuilt with one item first, a total for each
inner list, a slice with a step, and the row with the smallest value.

11. **Seen this year, and not** (P696)

    Reception has a list of every pet's name and a list of the names seen this
    year. Write a function `seen_and_not(pets, seen)` that returns a list of TWO
    lists: first the pets that are in seen, then the pets that are not, each in
    the order they had in pets. Two empty lists to start with, and every pet is
    appended to exactly one of them.

    ```
    seen_and_not(['Bella', 'Milo', 'Pip', 'Rex'], ['Pip', 'Bella']) -> [['Bella', 'Pip'], ['Milo', 'Rex']]
    seen_and_not(['Bella'], []) -> [[], ['Bella']]
    ```

    *Return: a list of two lists of strings.*

12. **An emergency goes to the front** (P697)

    The waiting list is in order of arrival. Write a function `to_front(queue,
    name)` that returns a NEW list in which that name comes first and everyone
    else follows in their original order. If the name is not in the queue, the
    new list is simply a copy of the queue: nobody is added. Names in the queue
    are all different.

    ```
    to_front(['Bella', 'Milo', 'Pip'], 'Pip') -> ['Pip', 'Bella', 'Milo']
    to_front(['Bella', 'Milo'], 'Rex') -> ['Bella', 'Milo']
    ```

    *Return: a list of strings.*

13. **Each day's takings** (P698)

    The week's payments are a list of days, and each day is a list of amounts in
    cents. Write a function `daily_totals(days)` that returns a list with ONE
    total for each day, in order. A day with no payments totals 0. The outer
    loop takes one day at a time, and sum adds up a list of numbers.

    ```
    daily_totals([[4800, 1200], [3600], [9500, 2200, 800]]) -> [6000, 3600, 12500]
    daily_totals([]) -> []
    ```

    *Return: a list of ints.*

14. **Every other Saturday** (P699)

    A vet works alternate Saturdays, starting with the first on the list. Write
    a function `every_other(days)` that returns a new list of the first, third,
    fifth ... items of the list. A slice has a third part after a second colon,
    the step, which says how far to jump each time.

    ```
    every_other(['3 Oct', '10 Oct', '17 Oct', '24 Oct', '31 Oct']) -> ['3 Oct', '17 Oct', '31 Oct']
    every_other(['3 Oct']) -> ['3 Oct']
    ```

    *Return: a list of strings.*

15. **Which is the youngest?** (P700)

    A list of rows holds each pet's name and its age in years. Write a function
    `youngest(pets)` that returns the NAME of the pet with the smallest age; the
    first of them in the list if several are equally young; and None for an
    empty list. Keep the best row found so far and replace it only when a row
    with a strictly smaller age turns up.

    ```
    youngest([['Rex', 9], ['Pip', 2], ['Bella', 5]]) -> 'Pip'
    youngest([['Coco', 4], ['Alfie', 4], ['Ziggy', 7]]) -> 'Coco'
    ```

    *Return: a string, or None.*

## The one concept with no question here

**Alias scope follows clause order.** SQLite accepts a `SELECT` alias in `WHERE`
where Postgres and SQL Server do not, so it cannot be graded here. Keep the rule
for portability, and reach for a CTE when you want a real column to filter on.

---

Every question is recorded in [QUESTIONS.md](QUESTIONS.md), along with the
2,101 retired ones.

Stuck? Ask and I'll walk through the approach rather than hand over the
answer -- unless you want the answer, in which case say so.
