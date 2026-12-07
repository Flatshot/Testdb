# SQL and Python practice exercises

Thirty questions in two tabs. **Fifteen SQL** on the vet-clinic schema, the
third set on it. Ten questions use a tool these tables have not met: LEAD, UNION
ALL, ROW_NUMBER for the latest row of each group, INTERSECT and EXCEPT, a
grouped query grouped again, a share of the total, a moving average, UPDATE ...
FROM, a working table made by CREATE TABLE ... AS SELECT, and a BEFORE DELETE
trigger. Five return to the two things the second set needed hints on, in new
tasks: a condition the question states that never reaches the WHERE, and
timestamps written in the table's own format. Two tools per question, with the
tiers named by task. Nine read the data and **six change it**: three single
statements and three procedures of several steps. The prompts name the tool but
do not write the statement. **Fifteen Python** at the easy level of the last
seventeen sets: everyday tasks over plain lists and strings in a vet's terms,
with no maths, no dicts and nothing to import.

**The database is the one the last two sets used.** If the app offers to re-seed
when it starts, accept; from a terminal it is `python seed.py`.

**Count the conditions.** Several questions in this set state three or four
conditions in one sentence: a clinic, a status, a year, a time of day. Each is
one term in the WHERE. A query with one missing still runs and still looks
right; only the numbers are wrong.

| Stage | SQL questions |
|---|---|
| 1 - Clinics and their vets | 1-3 |
| 2 - Owners and pets | 4-6 |
| 3 - Money and time | 7-9 |
| 4 - Changing rows | 10-12 |
| 5 - Procedures | 13-15 |

| Stage | Python questions |
|---|---|
| 1 - Numbers and times | 1-5 |
| 2 - Words | 6-10 |
| 3 - Lists | 11-15 |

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

Questions 10 to 15 change the data. 10 to 12 are one statement each: two UPDATEs
and a DELETE. 13 to 15 are **procedures**. SQLite has no CREATE PROCEDURE,
variables, loops or TRY/CATCH; what it has instead is the script whose steps
depend on each other, the trigger body, which is stored in the database and runs
when something calls it, and the transaction, whose steps all happen or none do.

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

**Run it twice and it fails.** After a script that creates a table or a trigger,
a second Run stops because the first one's is still there: press Reset. The same
goes for a script that stopped half-way with its transaction open. `BEGIN;`
opens a transaction and `COMMIT;` makes everything since permanent; the sandbox
does not commit for you.

**Timestamps keep the table's format.** Every timestamp here is sixteen
characters, 'YYYY-MM-DD HH:MM'. `datetime(x, '+60 minutes')` answers with
seconds on the end, which is a different piece of text; `strftime('%Y-%m-%d
%H:%M', x, '+60 minutes')` takes the same modifiers and keeps the format.
Questions 10 and 15 are checked on the text.

**Before an UPDATE or a DELETE, run its WHERE as a SELECT COUNT(*).** The
figures to expect: 2 appointments in question 10, 52 owners in question 11, 17
owners in question 12, and in question 15 five appointments in each step.

**Driver statements.** Question 14 deletes five appointments *after* your
script, in four statements: 21456, which has treatments and payments; 22922, a
booked surgery with only a deposit; 22776, which has nothing; and 20904 and
20969 together. Question 15 issues a `ROLLBACK`: committed work stands, and a
transaction left open is undone. Questions 10 to 13 are graded on what your
script leaves behind.

| # | Construct |
|---|---|
| 10 | `UPDATE appointments SET starts_at = strftime('%Y-%m-%d %H:%M', starts_at, '+60 minutes'), ends_at = strftime('%Y-%m-%d %H:%M', ends_at, '+60 minutes') WHERE vet_id = 23 AND status = '...' AND starts_at >= '...' AND starts_at < '...'` |
| 11 | `UPDATE owners SET plan = 'basic' FROM (SELECT p.owner_id, COUNT(*) AS visits FROM appointments a JOIN pets p ON ... WHERE a.status = '...' AND a.starts_at >= '...' GROUP BY p.owner_id) s WHERE s.owner_id = owners.owner_id AND s.visits >= 14 AND owners.plan IS NULL` |
| 12 | `DELETE FROM owners WHERE registered_on < '...' AND NOT EXISTS (SELECT 1 FROM pets p WHERE p.owner_id = owners.owner_id)` |
| 13 | `CREATE TABLE dupes AS SELECT d.owner_id AS dupe_id, k.owner_id AS keep_id FROM owners d JOIN owners k ON k.email = d.email AND k.owner_id < d.owner_id; UPDATE pets SET owner_id = (SELECT keep_id FROM dupes WHERE dupe_id = pets.owner_id) WHERE owner_id IN (SELECT dupe_id FROM dupes); DELETE FROM owners WHERE owner_id IN (SELECT dupe_id FROM dupes)` |
| 14 | `CREATE TRIGGER ... BEFORE DELETE ON appointments BEGIN DELETE FROM treatments WHERE appt_id = OLD.appt_id; DELETE FROM payments WHERE appt_id = OLD.appt_id; END` |
| 15 | `BEGIN; UPDATE appointments SET starts_at = strftime('%Y-%m-%d %H:%M', starts_at, '+4 days'), ends_at = strftime('%Y-%m-%d %H:%M', ends_at, '+4 days') WHERE status = '...' AND starts_at >= '...' AND starts_at < '...' AND vet_id IN (SELECT vet_id FROM vets WHERE clinic_id = 1); UPDATE appointments SET status = '...', cancelled_at = '...' WHERE vet_id = 1 AND status = '...' AND starts_at >= '...' AND starts_at < '...'; COMMIT;` |

## Things the data does on purpose

- **A vet's appointments do not fill the day.** Priya Chandra had four on
  2026-03-10, with 40, 30 and 205 minutes free between them, question 1.
- **The diary holds more than what happened.** Hillcrest has 2,585 appointments
  that start in 2026 and 2,227 of them were attended; the rest were cancelled,
  missed, or are booked for October and November, question 2. 3,095 pets had an
  attended appointment in 2026, question 6.
- **Six vets were hired on or after 2025-01-01 and four have left**, three of
  them on the day Mill Lane closed. The other 21 have no leaving date, question
  3.
- **A pet's latest weight is often not its heaviest.** 291 living rabbits have
  been weighed at least once, question 4.
- **407 owners have a living dog and a living cat, and 31 of those also have a
  living rabbit.** 1,892 owners have a dog or a cat and no rabbit, question 5.
- **Surgery is about a twentieth of the visits and nearly a quarter of the
  money**: 24.6 per cent of what was billed in 2026. Less than half of
  everything ever billed was billed in 2026, question 7.
- **Riverside's quietest month was February 2025, with 169 attended
  appointments, and its busiest December 2025, with 287**, question 8.
- **49 payments were made on 2026-09-30, one of them a refund**, of 5,000 cents
  by card. Every payment has a time on it, so none has a paid_at equal to the
  bare date, question 9.
- **Laura Whitlock, vet 23, has five appointments on 2026-10-05**: two booked
  and two cancelled in the morning, at the same two times, and one booked in the
  afternoon, question 10.
- **69 owners had fourteen or more attended appointments in 2026**: 52 with no
  plan, 12 on basic and 5 on plus, question 11.
- **70 owners have no pet; 17 of them registered before 2021.** 255 other owners
  registered before 2021 and all of them have pets, question 12.
- **Ten people are in owners twice**, with the same name and the same email
  under two ids, and pets under both; the duplicates have fourteen pets between
  them. 452 owners have no email at all, question 13.
- **An appointment's children are its treatments and its payments.** Appointment
  21456 has three treatments and two payments; 22922, a surgery still to come,
  has only its deposit; 22776 has nothing, question 14.
- **Riverside has eleven appointments on Thursday 2026-10-01**: nine booked,
  five of them starting at 13:00 or later, and two cancelled, one of those in
  the afternoon. One booked appointment ends at 13:00 exactly. Helen Ashworth
  has three bookings on the following Monday, question 15.
- **The data ends at 2026-09-30 23:59**, so an appointment with status 'booked'
  is always in the future, the latest of them on 13 November 2026.

## How the Python questions are graded

Every question in this set is a **function**: the editor defines a function with
the name the question gives, Run calls it once for each test input and shows
every call and its result in the output pane, and Check compares each result
with the reference function's. Values are compared, not their printed form --
but the type counts: a tuple is not a list, 4250.0 is not 4250, and the string
'True' is not True. A function that prints its answer instead of returning it
returns None, and None matches nothing. The inputs are everyday values in a
vet's terms: grams, minutes, days and hours for questions 1 to 5, text as it is
typed for 6 to 10, lists of names, rows and pairs of times for 11 to 15. Each
prompt shows one or two example calls with their answers, and Run adds a few
more, including the empty list or the edge the question warns about.

**Nothing needs importing in this set.** Question 1 must return a list, with
square brackets, where `return a, b` would give a tuple. Questions 13 and 15 are
given a list of small lists, and questions 3, 9 and 15 return True or False.

Your code runs in a separate interpreter with a five-second limit, so a loop
that never ends is stopped and reported, not fatal. It cannot see the database,
the app, or any file. Tab inserts four spaces and Return keeps the indentation
of the line above.

# SQL

## 1 - Clinics and their vets (3)

LEAD to look at the next row, strftime to take the hour out of a timestamp with
every condition in the WHERE, and UNION ALL to stack two SELECTs from one table.

1. **The free time between appointments** (Q1432)

   Priya Chandra (vet 3) had four attended appointments on 2026-03-10. List them
   in order, each with the number of minutes she had free AFTER it: from the
   minute it ended to the minute the next one started. The last has nothing
   after it and shows NULL. LAG looked back one row; LEAD looks forward one, in
   the order the window names. Timestamps are subtracted as seconds, as before,
   and mind WHICH two timestamps the free time lies between.

   *Return: starts_at, ends_at, free_minutes*

2. **Hillcrest's busiest hour** (Q1433)

   For Hillcrest (clinic 3): how many ATTENDED appointments that started in 2026
   began in each hour of the day? strftime turns a timestamp into text in a
   format you choose, and one of its codes is the hour as two digits, '09' to
   '17'; return it as strftime gives it. There are three conditions in the first
   sentence -- the clinic, the status and the year -- and each one is a term in
   the WHERE or it is not there. The clinic is on the vet.

   *Return: hour, visits*

3. **Comings and goings** (Q1434)

   Personnel wants one list of staff changes: a row for every vet HIRED on or
   after 2025-01-01, with the word 'hired', and a row for every vet who has
   LEFT, with the word 'left'. The two kinds of row come from different columns
   of the same table, so they are two SELECTs stacked into one result with UNION
   ALL; each SELECT has its own WHERE. A vet who was hired in the period and has
   since left appears twice. Most vets have not left, and a vet who has not left
   has no leaving date to list.

   *Return: day, vet, event -- the date, the vet's name, and 'hired' or 'left'*

## 2 - Owners and pets (3)

ROW_NUMBER to keep the latest row of each group whole, INTERSECT and EXCEPT to
compare lists, and a grouped query used as a table and grouped again.

4. **What each rabbit weighed last time** (Q1435)

   For every LIVING rabbit that has ever been weighed: the day of its most
   recent weigh-in and the weight then. A weigh-in is an appointment whose
   weight_g is not NULL. The latest weight is not the largest weight, so MAX of
   the weight will not do. A numbering window function numbers each pet's
   weigh-ins from the most recent backwards, restarting for every pet, and the
   row numbered 1 is kept in an outer query.

   *Return: pet_id, name, day, weight_g -- day is the date part of starts_at*

5. **A dog and a cat, but no rabbit** (Q1436)

   Which owners have at least one living dog AND at least one living cat, and NO
   living rabbit? Living means died_on is NULL. No single pet is both a dog and
   a cat, so this is not a WHERE on one row. Three lists of owner_ids, one for
   each species, compared as whole lists: INTERSECT keeps what is in both of two
   lists, and EXCEPT takes one list away from another.

   *Return: owner_id*

6. **Once, twice, three times a patient** (Q1437)

   How many pets had exactly one ATTENDED appointment that started in 2026, how
   many had exactly two, how many three, and so on up? Two steps, each a GROUP
   BY. First count each pet's attended appointments from 2026-01-01 on; that
   query, in a CTE or a subquery, has one row per pet. Then group ITS rows by
   the count and count the pets. Pets with no such appointment are not wanted.

   *Return: visits, pets*

## 3 - Money and time (3)

A window over the whole result for a share of the total, a window frame for a
moving average, and sums that each count one sign over a day of timestamps.

7. **What each kind of visit brings in** (Q1438)

   For appointments that started in 2026, add up what was billed (qty times
   unit_cents) by the appointment's reason, and give each reason's total as a
   percentage of all seven together, rounded to one decimal place. The grand
   total has to stand on every row beside the group's own figure. A window with
   empty brackets, OVER (), spans the whole result, and it can be laid over a
   grouped query: a SUM of the group's SUM.

   *Return: reason, billed_cents, pct*

8. **Riverside's months, smoothed** (Q1439)

   Count Riverside's (clinic 1) ATTENDED appointments by the month they started
   in, written 'YYYY-MM', for all 21 months of data. Beside each month put the
   average of that month and the two before it, a three-month moving average;
   the first month averages itself alone and the second averages two. A window
   frame: after the window's ORDER BY, a ROWS BETWEEN clause says how far back
   from the current row the window reaches. The average is compared to two
   decimal places.

   *Return: month, visits, avg3*

9. **The till on the last day** (Q1440)

   For payments made ON 2026-09-30, by method: how many payment rows there were,
   how much money was TAKEN (the positive amounts added up) and how much was
   REFUNDED (the negative amounts added up and shown as a positive number). A
   refund is a payment with a negative amount, so the two totals are sums that
   each count only one sign: a CASE inside the SUM. paid_at is a timestamp, and
   'on the 30th' has to take in the whole day.

   *Return: method, payments, taken_cents, refunded_cents*

## 4 - Changing rows (3)

Writable, one statement each: an UPDATE that moves two timestamps and keeps
their format, an UPDATE ... FROM a grouped subquery that must spare some rows,
and a DELETE with NOT EXISTS and a date.

10. **Laura Whitlock will be an hour late** (Q1441)

    Laura Whitlock (vet 23) cannot get in until late morning on Monday
    2026-10-05. Move every appointment of hers that has status 'booked' and
    starts on that day BEFORE 12:00 exactly one hour later: its starts_at AND
    its ends_at. Her afternoon is unchanged, and so are the two cancelled
    appointments still in her morning. The new times must look like every other
    timestamp in the table, 'YYYY-MM-DD HH:MM': datetime() adds seconds, and
    strftime with a format takes the same '+60 minutes' modifier and does not.
    Four conditions pick the rows.

    *Checked: every appointment of vet 23 on that day: its id, start, end and status*

11. **A care plan for the regulars** (Q1442)

    Owners who come often are to be put on the 'basic' care plan. An owner
    qualifies when their pets, taken together, had 14 or more ATTENDED
    appointments that started in 2026. It applies only to owners who have no
    plan (plan is NULL): nobody on 'basic' or 'plus' already is touched. UPDATE
    ... FROM joins a second table into an UPDATE, and that table can be a
    subquery: one that counts the visits for each owner, joined to owners in the
    WHERE. Appointments reach owners through pets.

    *Checked: for each plan, the number of owners and the sum of their owner_ids*

12. **Old registrations that came to nothing** (Q1443)

    Seventy owners are on the books with no pet. Delete the ones who have been
    there longest: every owner who has NO pet at all and whose registered_on is
    before 2021-01-01. Owners with no pet who registered later stay, and so, of
    course, does every owner who has a pet. 'Has no pet' is NOT EXISTS, with a
    subquery tied to the owner being considered. Two conditions; a foreign key
    would stop you deleting an owner with pets, but nothing will stop you
    deleting too many of the others.

    *Checked: owners left, how many of them have no pet, the earliest registered_on among those, and owners registered before 2021*

## 5 - Procedures (3)

Writable questions of several steps. SQLite has no CREATE PROCEDURE: a working
table holds a plan that later statements read, a trigger body does a row's
clearing-up for it, and a transaction holds two UPDATEs that only work in one
order.

13. **Owners who were entered twice** (Q1444)

    Ten people are in owners twice: two rows with the same email. In each pair
    the row with the LOWER owner_id is kept. Three steps. First CREATE TABLE
    dupes AS SELECT ... with one row for each owner to be removed and two
    columns, dupe_id (that owner's id) and keep_id (the id of the owner with the
    same email to keep): owners joined to itself on the email, the ids in the
    right order. Then give the duplicates' pets to the owners being kept: an
    UPDATE of pets that looks the new owner_id up in dupes. Then delete the
    duplicate owners. Foreign keys are enforced, so the pets move before their
    old owner goes. Owners with no email are nobody's duplicate.

    *Checked: owners, emails and different emails; pets and the sum of their owner_ids; the rows of dupes*

14. **Deleting an appointment takes its bill with it** (Q1445)

    An appointment cannot be deleted while treatments or payments still point at
    it: the foreign keys refuse. Create a trigger that fires BEFORE DELETE ON
    appointments and, for each appointment about to go, deletes that
    appointment's treatments and its payments first. Inside the trigger OLD is
    the row being deleted; a trigger body may hold more than one statement, each
    ended by a semicolon. The question then deletes five appointments in three
    statements: one with a bill and payments, one booked surgery with only a
    deposit, one with nothing, and two at once.

    *Checked: rows left in appointments, treatments and payments, the two totals, and how many of the five test appointments are still there*

15. **Riverside shuts at one o'clock** (Q1446)

    Riverside (clinic 1) closes at 13:00 on Thursday 2026-10-01. In ONE
    transaction, two steps whose order matters. First, every 'booked'
    appointment at clinic 1 that starts that day at 13:00 or later moves to the
    same time on Monday 2026-10-05: starts_at and ends_at each four days on, in
    the table's 'YYYY-MM-DD HH:MM' format. Then, because Helen Ashworth (vet 1)
    is away that Monday, every 'booked' appointment she has on 2026-10-05 --
    those just moved and those already there -- is cancelled: status
    'cancelled', cancelled_at exactly '2026-09-30 18:00'. Cancelled rows and
    other clinics are untouched. A ROLLBACK follows: committed work survives it.

    *Checked: clinic 1's appointments on the two days, and the other clinics' appointments by day and status*

# Python

## 1 - Numbers and times (5)

A list where a tuple would be easier, three shapes of one answer, and with or,
max as a floor, and round against int.

1. **The lightest and the heaviest** (P701)

   A pet's recorded weights, in grams, come as a list. Write a function
   `low_high(weights)` that returns a LIST of two numbers, the smallest and then
   the largest, and an empty list when there are no weights. min and max find
   the two. What matters is the last line: two values separated by a comma make
   a tuple, with round brackets, and the check does not accept a tuple where a
   list is asked for.

   ```
   low_high([4200, 3900, 4350]) -> [3900, 4350]
   low_high([510]) -> [510, 510]
   low_high([]) -> []
   ```

   *Return: a list of two ints, or an empty list.*

2. **Ninety minutes is 1h 30m** (P702)

   The diary shows how long an appointment lasts. Write a function
   `duration_text(minutes)` that returns the length as text: under an hour, just
   the minutes, like '45m'; an exact number of hours, just the hours, like '2h';
   otherwise both with a space between, like '1h 30m'. Zero minutes is '0m'. //
   60 gives the hours and % 60 the minutes left over; then decide which of the
   three forms to build.

   ```
   duration_text(90) -> '1h 30m'
   duration_text(45) -> '45m'
   duration_text(120) -> '2h'
   ```

   *Return: a string.*

3. **Is the clinic open?** (P703)

   Days are numbered 0 for Monday to 6 for Sunday, and hours 0 to 23. The clinic
   is open Monday to Friday from 9 up to but not including 17, and on Saturday
   from 9 up to but not including 12. It is closed on Sunday. Write a function
   `is_open(day, hour)` that returns True or False. Two situations joined by
   `or`, each of them made of tests joined by `and`. Python does `and` before
   `or`; brackets make the grouping plain.

   ```
   is_open(2, 10) -> True
   is_open(5, 14) -> False
   is_open(6, 10) -> False
   ```

   *Return: a bool.*

4. **Tablets left in the pack** (P704)

   A pack holds a number of tablets and the pet takes the same number every day.
   Write a function `tablets_left(pack, per_day, days)` that returns how many
   tablets are left after that many days. When the pack has run out the answer
   is 0: there is no such thing as minus ten tablets. max returns the larger of
   two numbers, which is one way to say 'but never below zero'.

   ```
   tablets_left(30, 2, 5) -> 20
   tablets_left(30, 2, 20) -> 0
   ```

   *Return: an int.*

5. **Kilos typed in, grams stored** (P705)

   Staff type a weight in kilos, with 'kg' after it and spaces wherever they
   fall; the database stores whole grams. Write a function `to_grams(text)` that
   returns the weight in grams as an int. Take the 'kg' off, turn what is left
   into a float, and multiply by 1000. A float is not exact: the product can
   land a hair below the whole number, and int cuts DOWN. round goes to the
   nearest whole number, which is the one meant.

   ```
   to_grams('4.25 kg') -> 4250
   to_grams(' 12 kg ') -> 12000
   ```

   *Return: an int.*

## 2 - Words (5)

Two levels of indexing, split-slice-join, whole words against substrings,
endswith after strip, and a count that skips the blanks.

6. **P. Chandra on the door** (P706)

   The plate on a consulting-room door shows a vet's first initial and surname.
   Write a function `door_name(name)` that returns the first letter of the FIRST
   word as a capital, a full stop, a space, and the LAST word with its first
   letter made a capital and the rest left as typed. Middle names are dropped. A
   name of one word is returned as that word, first letter capital. split with
   no argument gives the words.

   ```
   door_name('Priya Chandra') -> 'P. Chandra'
   door_name('ruth mary jessop') -> 'R. Jessop'
   door_name('Cher') -> 'Cher'
   ```

   *Return: a string.*

7. **The start of a long note** (P707)

   The appointment list has room for only the start of each note. Write a
   function `first_words(note, n)` that returns the first n words of the note,
   joined by single spaces. A note with fewer than n words is returned whole,
   tidied the same way; n of 0, or an empty note, gives ''. split gives the
   words, a slice takes the first n, and join puts them back.

   ```
   first_words('Bella was sick twice in the night', 3) -> 'Bella was sick'
   first_words('Recheck in May', 5) -> 'Recheck in May'
   ```

   *Return: a string.*

8. **The pet has a new name** (P708)

   An owner has renamed their pet and the old notes should follow. Write a
   function `rename_pet(note, old, new)` that returns the note with every word
   that is EXACTLY the old name replaced by the new one. A longer word that
   merely contains the old name is left alone, and so is the same name in
   different capitals or with punctuation stuck to it. The words of the result
   are joined by single spaces. Split, change the words that match, join.

   ```
   rename_pet('Pip is fine', 'Pip', 'Pippa') -> 'Pippa is fine'
   rename_pet('no name here', 'Max', 'Rex') -> 'no name here'
   ```

   *Return: a string.*

9. **Is the owner asking something?** (P709)

   Messages from owners are sorted into questions and the rest. Write a function
   `is_question(text)` that returns True when the message ends with a question
   mark, ignoring any spaces after it, and False otherwise, the empty message
   included. A question mark in the middle does not count. strip removes spaces
   from the ends, and a string's endswith method tests how it finishes.

   ```
   is_question('Is Bella eating?  ') -> True
   is_question('What? No.') -> False
   ```

   *Return: a bool.*

10. **How many lines are in the note?** (P710)

    A clinical note is typed over several lines, with blank lines wherever the
    vet pressed Return twice. Write a function `count_lines(note)` that returns
    how many lines have something on them: a line that is empty, or holds only
    spaces, does not count. splitlines cuts a text at its line breaks, and strip
    shows whether anything is left of a line.

    ```
    count_lines('Ate well.\nSlept badly.\n') -> 2
    count_lines('first\n\n\nsecond\n   \nthird') -> 3
    ```

    *Return: an int.*

## 3 - Lists (5)

Two slices joined, sorted twice for ties, a filter with a choice of column,
range with the right stop, and neighbours compared in a list of pairs.

11. **One appointment drops out** (P711)

    The day's list is in order, and the appointment at one position is
    cancelled. Write a function `without(names, i)` that returns a NEW list
    holding everything except the item at position i, counted from 0, in the
    same order. i is always a real position. Two slices, the part before i and
    the part after it, joined with +.

    ```
    without(['Bella', 'Milo', 'Pip', 'Rex'], 1) -> ['Bella', 'Pip', 'Rex']
    without(['Bella'], 0) -> []
    ```

    *Return: a list of strings.*

12. **Short names first** (P712)

    Name tags are printed shortest first to save tape. Write a function
    `by_length(names)` that returns a NEW list of the names in order of length,
    shortest first, and names of the same length in alphabetical order. sorted
    returns a new list and can be told what to sort by with key. It also keeps
    items that tie in the order they arrived, so sorting twice -- first by the
    alphabet, then by length -- settles both.

    ```
    by_length(['Bramble', 'Pip', 'Rex', 'Coco']) -> ['Pip', 'Rex', 'Coco', 'Bramble']
    by_length(['Milo', 'Luna', 'Fern']) -> ['Fern', 'Luna', 'Milo']
    ```

    *Return: a list of strings.*

13. **Just the cats, please** (P713)

    The register is a list of rows, each a pet's name and its species. Write a
    function `names_of(pets, species)` that returns a list of the NAMES of the
    pets of that species, in the order of the register; an empty list if there
    are none. The species must match exactly, capitals included. Unpack each row
    into two names in the for: one is tested, the other is kept.

    ```
    names_of([['Bella', 'dog'], ['Milo', 'cat'], ['Pip', 'rabbit'], ['Luna', 'cat']], 'cat') -> ['Milo', 'Luna']
    names_of([['Bella', 'dog']], 'cat') -> []
    ```

    *Return: a list of strings.*

14. **How many slots fit in the morning?** (P714)

    Times are minutes since midnight. A vet is free from `start` until `end`,
    and appointments of `length` minutes are laid end to end from the start.
    Write a function `slots(start, end, length)` that returns the list of the
    START times of the appointments that fit completely: one that would run past
    `end` is not offered. range can count in steps; the question is where it has
    to stop.

    ```
    slots(540, 600, 20) -> [540, 560, 580]
    slots(540, 590, 20) -> [540, 560]
    ```

    *Return: a list of ints.*

15. **Is the vet double-booked?** (P715)

    A vet's day is a list of appointments in order of start time, each a pair:
    start and end, in minutes since midnight. Write a function
    `double_booked(appts)` that returns True if any appointment starts BEFORE
    the one before it has ended, and False otherwise. An appointment that starts
    at the very minute the previous one ends is fine. Compare each appointment
    with its neighbour, starting from the second.

    ```
    double_booked([[540, 560], [560, 580], [600, 630]]) -> False
    double_booked([[540, 570], [560, 580]]) -> True
    ```

    *Return: a bool.*

## The one concept with no question here

**Alias scope follows clause order.** SQLite accepts a `SELECT` alias in `WHERE`
where Postgres and SQL Server do not, so it cannot be graded here. Keep the rule
for portability, and reach for a CTE when you want a real column to filter on.

---

Every question is recorded in [QUESTIONS.md](QUESTIONS.md), along with the
2,131 retired ones.

Stuck? Ask and I'll walk through the approach rather than hand over the
answer -- unless you want the answer, in which case say so.
