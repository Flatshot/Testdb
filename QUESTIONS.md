# Question ledger

Every practice question that has been asked, so new ones don't repeat old ones.
**Check this file before authoring any new question.** Add a row for each new
question and give it the next free `Q` id.

## What counts as a duplicate

A new question is a **duplicate** if it targets the same SQL concept against the
same entity and produces the same shape of answer. Changing only a constant is a
duplicate, not a new question:

- top 2 per category -> top 3 per category
- average price above $75 -> above $100
- orders in March -> orders in April

A new question is an acceptable **variation** if it changes at least one of:

- **the entity** - top products by revenue -> top *customers* by revenue
- **the mechanism** - correlated subquery -> window function
- **the combination** - joins two concepts that have not been combined before

Similar questions are fine and useful. Re-asks are not.

Python questions (`P` ids) follow the same rule: the same construct on the
same kind of input with the same shape of answer is a duplicate.

## Live set

Thirty questions in two tracks, the third set on the vet-clinic schema
(7 tables, SEED 1416). **Fifteen SQL** at two tools per question, with
the tiers named by task -- clinics and their vets; owners and pets;
money and time; changing rows; procedures. Ten use a tool these tables
have not met: LEAD, UNION ALL, ROW_NUMBER for the latest row of each
group, INTERSECT and EXCEPT, a grouped query grouped again, a share of
the total by a window over everything, a window frame, UPDATE ... FROM
a subquery, CREATE TABLE ... AS SELECT as a working table, and a BEFORE
DELETE trigger. Five bring back what the second set needed hints on, in
a new task: a condition the task states that never reaches the WHERE
(three times, twice with a status), and timestamps written in the
table's own format with strftime (twice). Prompts name the tool but do
not write the statement. **Six writable**. Three change rows in one
statement: a morning's bookings moved an hour later, regular owners put
on a plan by UPDATE ... FROM, old registrations with no pet deleted.
Three are procedures, scripts of several steps: owners entered twice
merged by way of a working table, a trigger that clears an
appointment's bill before the appointment is deleted, and an
afternoon's bookings moved to another day before one vet's day there is
cancelled. **Fifteen Python** at the easy level of the last seventeen
sets: everyday tasks over plain lists and strings in a vet's terms, no
maths, no dicts, nothing to import.

### The writable stage

Your script runs in a sandbox copy of the database that persists across Runs
of one question, is thrown away by Reset or by changing question, and is
never the copy that Check answer grades.

| # | Construct | What the probe reads |
|---|---|---|
| 10 | `UPDATE appointments SET starts_at = strftime(..., starts_at, '+60 minutes'), ends_at = strftime(...) WHERE vet_id = ... AND status = ... AND starts_at >= ... AND starts_at < ...` | every appointment of one vet on one day: id, start, end, status |
| 11 | `UPDATE owners SET plan = 'basic' FROM (SELECT p.owner_id, COUNT(*) AS visits ... GROUP BY p.owner_id) s WHERE s.owner_id = owners.owner_id AND ...` | owners and the sum of their ids, by plan |
| 12 | `DELETE FROM owners WHERE registered_on < ... AND NOT EXISTS (SELECT 1 FROM pets ...)` | owners left, those with no pet, whether any of those is old, owners from before 2021 |
| 13 | `CREATE TABLE dupes AS SELECT d.owner_id AS dupe_id, k.owner_id AS keep_id FROM owners d JOIN owners k ON ...; UPDATE pets SET owner_id = (SELECT keep_id FROM dupes ...) WHERE ...; DELETE FROM owners WHERE ...` | owners, emails and different emails; pets and the sum of their owner ids; the rows of dupes |
| 14 | `CREATE TRIGGER ... BEFORE DELETE ON appointments BEGIN DELETE FROM treatments WHERE appt_id = OLD.appt_id; DELETE FROM payments WHERE appt_id = OLD.appt_id; END` | rows and totals left in three tables, and how many of five test appointments remain |
| 15 | `BEGIN; UPDATE appointments SET starts_at = strftime(..., '+4 days'), ends_at = ... WHERE ...; UPDATE appointments SET status = ..., cancelled_at = ... WHERE ...; COMMIT;` | one clinic's appointments on two days, and the other clinics' by day and status |

14 and 15 carry a `driver_sql`, run after your script: five
appointments deleted in four statements, and a ROLLBACK, which undoes
anything not committed.

| ID | Concept | Question | In GUI | Stage |
|----|---------|----------|--------|-------|
| Q1432 | GAPS LEAD, with timestamps subtracted as seconds | The free time between appointments | ex 1 | 1 - Clinics and their vets |
| Q1433 | HOURS strftime hour, three conditions in the WHERE | Hillcrest's busiest hour | ex 2 | 1 - Clinics and their vets |
| Q1434 | STAFF UNION ALL of two SELECTs from one table | Comings and goings | ex 3 | 1 - Clinics and their vets |
| Q1435 | LATEST ROW_NUMBER descending, row 1 per partition | What each rabbit weighed last time | ex 4 | 2 - Owners and pets |
| Q1436 | DOGCAT INTERSECT and EXCEPT | A dog and a cat, but no rabbit | ex 5 | 2 - Owners and pets |
| Q1437 | HOWMANY a grouped query grouped again | Once, twice, three times a patient | ex 6 | 2 - Owners and pets |
| Q1438 | SHARE share of a total by SUM(SUM()) OVER () | What each kind of visit brings in | ex 7 | 3 - Money and time |
| Q1439 | SMOOTH window frame, ROWS BETWEEN | Riverside's months, smoothed | ex 8 | 3 - Money and time |
| Q1440 | TILL sums by sign over one day of timestamps | The till on the last day | ex 9 | 3 - Money and time |
| Q1441 | HOURLATE UPDATE of two timestamps with strftime modifiers | Laura Whitlock will be an hour late **(script)** | ex 10 | 4 - Changing rows |
| Q1442 | FREQUENT UPDATE FROM a grouped subquery | A care plan for the regulars **(script)** | ex 11 | 4 - Changing rows |
| Q1443 | PURGE DELETE with NOT EXISTS and a date | Old registrations that came to nothing **(script)** | ex 12 | 4 - Changing rows |
| Q1444 | MERGE CREATE TABLE AS a self-join, then move and delete | Owners who were entered twice **(script)** | ex 13 | 5 - Procedures |
| Q1445 | CASCADE BEFORE DELETE trigger that clears child rows | Deleting an appointment takes its bill with it **(script)** | ex 14 | 5 - Procedures |
| Q1446 | HALFDAY two UPDATEs whose order matters, in a transaction | Riverside shuts at one o'clock **(script)** | ex 15 | 5 - Procedures |
| P701 | PY3 two results as a list, not a tuple | The lightest and the heaviest | py 1 | 1 - Numbers and times |
| P702 | PY3 minutes as hours and minutes text | Ninety minutes is 1h 30m | py 2 | 1 - Numbers and times |
| P703 | PY3 and, or, and the brackets between | Is the clinic open? | py 3 | 1 - Numbers and times |
| P704 | PY3 a subtraction that stops at zero | Tablets left in the pack | py 4 | 1 - Numbers and times |
| P705 | PY3 text with a unit to a whole number | Kilos typed in, grams stored | py 5 | 1 - Numbers and times |
| P706 | PY3 an initial and the last word | P. Chandra on the door | py 6 | 2 - Words |
| P707 | PY3 the first few words of a text | The start of a long note | py 7 | 2 - Words |
| P708 | PY4 replace a whole word only | The pet has a new name | py 8 | 2 - Words |
| P709 | PY3 does the text end with a mark | Is the owner asking something? | py 9 | 2 - Words |
| P710 | PY4 count the lines that say something | How many lines are in the note? | py 10 | 2 - Words |
| P711 | PY3 a list without one position | One appointment drops out | py 11 | 3 - Lists |
| P712 | PY3 sorted by a key, ties by the alphabet | Short names first | py 12 | 3 - Lists |
| P713 | PY4 pick a column from the rows that match | Just the cats, please | py 13 | 3 - Lists |
| P714 | PY3 the slots that fit, by range with a step | How many slots fit in the morning? | py 14 | 3 - Lists |
| P715 | PY4 does any item start before the last one ended | Is the vet double-booked? | py 15 | 3 - Lists |

## Retired

Asked previously and since replaced. **Kept so they are never regenerated** -
they still count as asked.

| ID | Concept | Question | In GUI | Status |
|----|---------|----------|--------|--------|
| Q432 | A2 COUNT and AVG | Refurbished, and not | - | retired |
| Q433 | general | Stations by the decade they opened | - | retired |
| Q434 | A3 WHERE vs HAVING | Roles that are numerous and well paid | - | retired |
| Q435 | A2 COUNT and AVG | What a ticket costs, by class | - | retired |
| Q436 | D1 dates & times | The five longest journeys | - | retired |
| Q437 | W2 window ranking | Where this service ends up | - | retired |
| Q438 | W3 window vs GROUP BY | The five longest waits between stops | - | retired |
| Q439 | S1 set operations | Always in the middle | - | retired |
| Q440 | STR string aggregation | The first three calls | - | retired |
| Q441 | UNP unpivot | Quarterly totals for the whole network | - | retired |
| Q442 | UNP unpivot | Each station's busiest quarter | - | retired |
| Q443 | S1 set operations | Arrived at, never departed from | - | retired |
| Q444 | S1 set operations | Grew in both directions | - | retired |
| Q445 | D1 dates & times | How far ahead people book | - | retired |
| Q446 | D1 dates & times | The busiest departure hour | - | retired |
| Q447 | D1 dates & times | Cancellations by day of the week | - | retired |
| Q448 | W3 window vs GROUP BY | Months when incidents rose | - | retired |
| Q449 | J2 outer joins | Stations no ticket is bought to | - | retired |
| Q450 | C2 grain | Revenue by line | - | retired |
| Q451 | J2 outer joins | Weather incidents per line | - | retired |
| Q452 | C2 grain | Tickets and incidents per line | - | retired |
| Q453 | A3 WHERE vs HAVING | Units that get around | - | retired |
| Q454 | W2 window ranking | Lines ranked by revenue | - | retired |
| Q455 | W1 window frames | Three-month rolling average of incidents | - | retired |
| Q456 | R1 recursive CTE | The chain of command | - | retired |
| Q457 | R1 recursive CTE | How deep the hierarchy runs | - | retired |
| Q458 | X3 composite index order | Add a condition to make it faster | - | retired |
| Q459 | X2 sorts and temp b-trees | One direction or the other, not both | - | retired |
| Q460 | X7 subquery vs join | When the join beats the subquery | - | retired |
| Q461 | X6 aggregate phrasing | Let the index do the deduplicating | - | retired |
| Q462 | general | Incidents by severity | - | retired |
| Q463 | C7 CASE bands | Step-free, not step-free, unknown | - | retired |
| Q464 | A3 WHERE vs HAVING | Roles with a wide pay spread | - | retired |
| Q465 | A2 COUNT and AVG | How long until refurbishment | - | retired |
| Q466 | STR string aggregation | Every station a line calls at | - | retired |
| Q467 | E1 all-or-none | Services reported all the way | - | retired |
| Q468 | W2 window ranking | Minutes into the journey | - | retired |
| Q469 | W3 window vs GROUP BY | How far through the journey | - | retired |
| Q470 | W3 window vs GROUP BY | The two shortest legs | - | retired |
| Q471 | UNP unpivot | Quarter on quarter, network wide | - | retired |
| Q472 | S1 set operations | Busy in both years | - | retired |
| Q473 | A3 WHERE vs HAVING | Towns on more than one line | - | retired |
| Q474 | N1 NULLs and NOT IN | Stations nobody buys a ticket to | - | retired |
| Q475 | D1 dates & times | When tickets are bought | - | retired |
| Q476 | D1 dates & times | Younger than the oldest station | - | retired |
| Q477 | D1 dates & times | Services on the last day of the month | - | retired |
| Q478 | D1 dates & times | Early or late in the month | - | retired |
| Q479 | J2 outer joins | Step-free stations nobody calls at | - | retired |
| Q480 | C2 grain | Seats offered by each line | - | retired |
| Q481 | J2 outer joins | Staff based at each station | - | retired |
| Q482 | C2 grain | Tickets and incidents per operator | - | retired |
| Q483 | S1 set operations | Units that have run in both positions | - | retired |
| Q484 | W1 window frames | Ticket sales accumulating | - | retired |
| Q485 | W3 window vs GROUP BY | Each unit's share of its model's work | - | retired |
| Q486 | R1 recursive CTE | Everyone under one manager | - | retired |
| Q487 | W2 window ranking | Stations by footfall quartile | - | retired |
| Q488 | X1 index vs expression | One function, three tables slower | - | retired |
| Q489 | X2 sorts and temp b-trees | Twenty rows, the whole table sorted | - | retired |
| Q490 | X6 grouping and indexes | Reformatting a date that was already formatted | - | retired |
| Q491 | X7 subquery vs join | The CTE that computes too much | - | retired |
| Q492 | A2 COUNT and AVG | Delay by kind of incident | - | retired |
| Q493 | N1 integer division | What a ticket costs | - | retired |
| Q494 | C7 CASE bands | Units by size | - | retired |
| Q495 | W2 window ranking | The next station | - | retired |
| Q496 | W1 window frames | Where each service finishes | - | retired |
| Q497 | STR string functions | Stations named after their town | - | retired |
| Q498 | E2 correlated subqueries | Origin and destination | - | retired |
| Q499 | UNP unpivot | Each station's busiest quarter | - | retired |
| Q500 | S1 set operations | Travelled from, never travelled to | - | retired |
| Q501 | A3 WHERE vs HAVING | Models that do not get everywhere | - | retired |
| Q502 | D1 dates & times | The week's shape | - | retired |
| Q503 | D2 date modifiers | The last Friday of each month | - | retired |
| Q504 | D1 dates & times | The longest-serving staff | - | retired |
| Q505 | D1 dates & times | When services depart | - | retired |
| Q506 | C2 grain | Tickets and incidents per line | - | retired |
| Q507 | J2 outer joins | Stations nobody travels from | - | retired |
| Q508 | C2 grain | Seats each line has run | - | retired |
| Q509 | J1 joins and NULL | Staff at step-free stations | - | retired |
| Q510 | W1 window frames | Revenue accumulating | - | retired |
| Q511 | W1 window frames | A three-month view of incidents | - | retired |
| Q512 | W2 window ranking | Two ways to rank a tie | - | retired |
| Q513 | W3 window vs GROUP BY | Each unit's share of its model | - | retired |
| Q514 | W2 window ranking | Where a station sits in the network | - | retired |
| Q515 | W3 window vs GROUP BY | Each line's share of the timetable | - | retired |
| Q516 | W2 window ranking | The two best days each line had | - | retired |
| Q517 | W1 window frames | Stops still to come | - | retired |
| Q518 | X1 index vs expression | A guard that costs four seconds | - | retired |
| Q519 | X7 subquery vs join | When EXISTS is the slow one | - | retired |
| Q520 | X2 sorts and temp b-trees | Fifty rows after grouping eleven thousand | - | retired |
| Q521 | C2 grain | The join that pays for itself twice | - | retired |
| Q522 | A2 COUNT and AVG | How full the trains are | - | retired |
| Q523 | C1 WHERE vs HAVING | Busy roles | - | retired |
| Q524 | N1 integer division | Revenue by class in pounds | - | retired |
| Q525 | W3 window vs GROUP BY | How long between stops | - | retired |
| Q526 | STR string aggregation | The calling pattern, backwards | - | retired |
| Q527 | W2 window ranking | Where each service came from | - | retired |
| Q528 | S1 set operations | Models both lines use | - | retired |
| Q529 | PIV pivot | Classes across the top | - | retired |
| Q530 | FIL FILTER clause | Filtered aggregates | - | retired |
| Q531 | S1 set operations | Units line 1 keeps to itself | - | retired |
| Q532 | SPN date spine | Every day of March, including the quiet ones | - | retired |
| Q533 | SPN date spine | Every line, every kind, every quarter | - | retired |
| Q534 | D2 date modifiers | The first Monday of each month | - | retired |
| Q535 | D1 dates & times | How long staff have served | - | retired |
| Q536 | J2 outer joins | Every station, tickets or not | - | retired |
| Q537 | GAP gaps and islands | The longest quiet spell | - | retired |
| Q538 | C2 grain | Revenue and incidents together | - | retired |
| Q539 | E1 all-or-none | Units that only ever work one line | - | retired |
| Q540 | W1 window frames | Revenue month by month, accumulating | - | retired |
| Q541 | W2 window ranking | The best-earning service on each line | - | retired |
| Q542 | RNG RANGE frames | Units of a similar size | - | retired |
| Q543 | EXC frame EXCLUDE | Everyone but your equals | - | retired |
| Q544 | WIN named windows | One window, three questions | - | retired |
| Q545 | GAP gaps and islands | Each line's best quiet streak | - | retired |
| Q546 | MED median | The median unit | - | retired |
| Q547 | W3 window vs GROUP BY | Share of the line's revenue | - | retired |
| Q548 | X8 correlated aggregate | An average recalculated thirty thousand times | - | retired |
| Q549 | X9 needless correlation | A correlation that buys nothing | - | retired |
| Q550 | X1 index vs expression | A date treated as a number | - | retired |
| Q551 | X5 covering indexes | The join that costs a covering index | - | retired |
| Q552 | A2 COUNT and AVG | Pay by role | - | retired |
| Q553 | A2 COUNT and AVG | Each class's share of the tickets | - | retired |
| Q554 | A3 WHERE vs HAVING | Large, well-paid roles | - | retired |
| Q555 | W3 window vs GROUP BY | Minutes between calls | - | retired |
| Q556 | STR string functions | The last word of a station's name | - | retired |
| Q557 | W2 window ranking | Minutes until the next call | - | retired |
| Q558 | S1 set operations | Towns line 3 serves that line 5 does not | - | retired |
| Q559 | UNP unpivot | The network by quarter, 2024 | - | retired |
| Q560 | J1 self-joins | Busier than the year before | - | retired |
| Q561 | S1 set operations | Models on every line | - | retired |
| Q562 | D1 dates & times | Weekdays and weekends, by month | - | retired |
| Q563 | W3 window vs GROUP BY | Which day of the week sells | - | retired |
| Q564 | D1 dates & times | How old units are when refurbished | - | retired |
| Q565 | D2 date modifiers | The second Monday of each month | - | retired |
| Q566 | J2 outer joins | Staff based at each station | - | retired |
| Q567 | C2 grain | Tickets and units per service | - | retired |
| Q568 | J2 outer joins | Units that have never run | - | retired |
| Q569 | E1 all-or-none | Services formed of two units | - | retired |
| Q570 | W1 window frames | Incidents accumulating, per line | - | retired |
| Q571 | W2 window ranking | Lines by revenue | - | retired |
| Q572 | W3 window vs GROUP BY | Share of the day's takings | - | retired |
| Q573 | W2 window ranking | Three best services per line | - | retired |
| Q574 | DML update & delete | Refurbish the old fleet | - | retired |
| Q575 | DML update & delete | Archive the cancellations | - | retired |
| Q576 | UPS upsert | Insert or update, in one statement | - | retired |
| Q577 | TXN savepoints | A raise, half of which is withdrawn | - | retired |
| Q578 | TRG triggers | A rule no CHECK can express | - | retired |
| Q579 | TRG triggers | An audit trail for pay changes | - | retired |
| Q580 | VIEW views | A view that does not lie | - | retired |
| Q581 | GEN generated columns | A column that computes itself | - | retired |
| Q582 | A2 COUNT and AVG | Seats by model | - | retired |
| Q583 | N1 integer division | Takings per operator, in pounds | - | retired |
| Q584 | A3 WHERE vs HAVING | Common, roomy models | - | retired |
| Q585 | W3 window vs GROUP BY | The shortest leg of each service | - | retired |
| Q586 | STR string functions | Surnames on the payroll | - | retired |
| Q587 | W3 window vs GROUP BY | Lateness, stop by stop | - | retired |
| Q588 | S1 set operations | Days with trouble but no cancellations | - | retired |
| Q589 | UNP unpivot | Station 5, quarter by quarter | - | retired |
| Q590 | J1 self-joins | Opened in the same year | - | retired |
| Q591 | S1 set operations | Formations both lines have used | - | retired |
| Q592 | D1 dates & times | Incidents by quarter | - | retired |
| Q593 | D1 dates & times | Journey time by line | - | retired |
| Q594 | D1 dates & times | How old each station is | - | retired |
| Q595 | D2 date modifiers | The last week of each month | - | retired |
| Q596 | J2 outer joins | Drivers based in each town | - | retired |
| Q597 | C2 grain | Takings and delay per operator | - | retired |
| Q598 | N1 NULLs and NOT IN | Staff who manage nobody | - | retired |
| Q599 | E1 all-or-none | Lost time at every stop | - | retired |
| Q600 | W1 window frames | The week's tickets, rolling | - | retired |
| Q601 | W2 window ranking | Pay rank within the role | - | retired |
| Q602 | W3 window vs GROUP BY | Each kind's share of the line's delay | - | retired |
| Q603 | W2 window ranking | The three latest incidents on each line | - | retired |
| Q604 | DML update & delete | Footfall for stations nobody calls at | - | retired |
| Q605 | DML update & delete | Fill in the unquantified delays | - | retired |
| Q606 | INS insert ... select | Next year's budget | - | retired |
| Q607 | TXN savepoints | Two savepoints, one raise | - | retired |
| Q608 | TRG triggers | A view you can insert through | - | retired |
| Q609 | TRG triggers | A recycle bin for incidents | - | retired |
| Q610 | VIEW views | A view of lateness | - | retired |
| Q611 | ALT ALTER TABLE | Reshape the fleet table | - | retired |
| Q612 | C7 CASE bands | The fleet by decade | - | retired |
| Q613 | A2 COUNT and AVG | Delay by line | - | retired |
| Q614 | A3 WHERE vs HAVING | Well-served towns | - | retired |
| Q615 | W2 window ranking | Where each service lost the most time | - | retired |
| Q616 | STR string functions | Counting the words in a name | - | retired |
| Q617 | W2 window ranking | Until the next departure | - | retired |
| Q618 | S1 set operations | Everyone with authority | - | retired |
| Q619 | UNP unpivot | Each quarter's share of its year | - | retired |
| Q620 | J1 self-joins | Pairs of stations in the same town | - | retired |
| Q621 | S1 set operations | On two lines, never on a third | - | retired |
| Q622 | D1 dates & times | Cancellation rate by month | - | retired |
| Q623 | D1 dates & times | Departures by time of day | - | retired |
| Q624 | D1 dates & times | Days since the previous opening | - | retired |
| Q625 | D2 date modifiers | The first full week of each month | - | retired |
| Q626 | J2 outer joins | Every unit's June 2025 | - | retired |
| Q627 | C2 grain | Seats offered and tickets sold, per line | - | retired |
| Q628 | J2 outer joins | Services that sold nothing | - | retired |
| Q629 | E1 all-or-none | Sold only one class | - | retired |
| Q630 | W1 window frames | A centred three-month average | - | retired |
| Q631 | W2 window ranking | The two hardest-working units of each model | - | retired |
| Q632 | W3 window vs GROUP BY | Each station's share of its town | - | retired |
| Q633 | W2 window ranking | Running order for the day | - | retired |
| Q634 | DML update & delete | Scrap a unit that has worked | - | retired |
| Q635 | DML update & delete | Borrow a delay from the timetable | - | retired |
| Q636 | INS insert ... select | A summary table, built from a CTE | - | retired |
| Q637 | TXN transactions | Commit one, roll back the other | - | retired |
| Q638 | TRG triggers | A count that keeps itself right | - | retired |
| Q639 | TRG triggers | No pay cuts | - | retired |
| Q640 | VIEW views | The footfall table, long | - | retired |
| Q641 | R1 recursive CTE | A calendar table for July | - | retired |
| Q642 | A2 COUNT and AVG | Incidents by kind | - | retired |
| Q643 | A1 conditional aggregation | Open returns by class | - | retired |
| Q644 | A3 WHERE vs HAVING | Big operators that cancel | - | retired |
| Q645 | W3 window vs GROUP BY | Legs that ran slow | - | retired |
| Q646 | STR string functions | A handle for every member of staff | - | retired |
| Q647 | W1 window frames | The second call | - | retired |
| Q648 | S1 set operations | One line or the other, not both | - | retired |
| Q649 | UNP unpivot | Station 9, quarter on quarter | - | retired |
| Q650 | J1 self-joins | Opened within a year of each other | - | retired |
| Q651 | S1 set operations | Lines that have run every model | - | retired |
| Q652 | C2 grain | Incident rate by day of the week | - | retired |
| Q653 | STR string functions | Journey time as hours and minutes | - | retired |
| Q654 | D1 dates & times | Tickets by week of 2025 | - | retired |
| Q655 | D2 date modifiers | Day of the year, across the boundary | - | retired |
| Q656 | J2 outer joins | Incidents while each unit was in the train | - | retired |
| Q657 | C2 grain | Three counts per service | - | retired |
| Q658 | J2 outer joins | Based where no train stops | - | retired |
| Q659 | E1 all-or-none | Clean days | - | retired |
| Q660 | W1 window frames | How far through the year's takings | - | retired |
| Q661 | W2 window ranking | Year on year, by month | - | retired |
| Q662 | W3 window vs GROUP BY | Each operator's share of each line | - | retired |
| Q663 | W1 window frames | Records set | - | retired |
| Q664 | UPS upsert | Correct a row without replacing it | - | retired |
| Q665 | DML update & delete | Prune the incident log | - | retired |
| Q666 | INS insert | Three extra services | - | retired |
| Q667 | TXN transactions | Insert if absent, and carry on | - | retired |
| Q668 | TRG triggers | Cascade by hand | - | retired |
| Q669 | TRG triggers | Fill in the blank on the way in | - | retired |
| Q670 | VIEW views | A view over a view | - | retired |
| Q671 | X3 composite index order | An index the lookup can use | - | retired |
| Q672 | A1 conditional aggregation | Stations per town, surveyed or not | - | retired |
| Q673 | A2 COUNT and AVG | Front and rear | - | retired |
| Q674 | C2 grain | Services and first-class sales, per line | - | retired |
| Q675 | JSN JSON functions | A unit as a JSON object | - | retired |
| Q676 | JSN JSON functions | A route as a JSON array | - | retired |
| Q677 | JSN JSON functions | A list handed in as JSON | - | retired |
| Q678 | JSN JSON functions | A nested document per line | - | retired |
| Q679 | R1 recursive CTE | How far down the tree | - | retired |
| Q680 | R1 recursive CTE | The chain, written out | - | retired |
| Q681 | R1 recursive CTE | Everyone above staff 37 | - | retired |
| Q682 | R1 recursive CTE | Headcount below each manager | - | retired |
| Q683 | C7 NULL | Not known to be long | - | retired |
| Q684 | C7 NULL | Never refurbished goes last | - | retired |
| Q685 | SUB subqueries | As many seats as every Class 170 | - | retired |
| Q686 | SUB subqueries | The average service's takings | - | retired |
| Q687 | DST distributions | The fleet in three tiers | - | retired |
| Q688 | DST distributions | Where a salary sits in its role | - | retired |
| Q689 | DST distributions | How spread out the prices are | - | retired |
| Q690 | DST distributions | Ticket prices in five-pound bands | - | retired |
| Q691 | W2 window ranking | Each line's worst service | - | retired |
| Q692 | J1 self-joins | Consecutive calls on line 1 | - | retired |
| Q693 | SPN date spine | Days with no incidents, per month | - | retired |
| Q694 | DML update & delete | A raise that depends on the role | - | retired |
| Q695 | UPS upsert | Update only if it is an improvement | - | retired |
| Q696 | DDL constraints | A table that defends itself | - | retired |
| Q697 | MIG table rebuild | Add a constraint by rebuilding the table | - | retired |
| Q698 | TRG triggers | Drop the bad row, keep the rest | - | retired |
| Q699 | VIEW views | A calendar that stores nothing | - | retired |
| Q700 | IDX unique index | One service per slot | - | retired |
| Q701 | SCT STRICT tables | A table that refuses the wrong type | - | retired |
| Q702 | A2 COUNT and AVG | Beds and admissions per ward | - | retired |
| Q703 | A2 COUNT and AVG | How patients arrive | - | retired |
| Q704 | A3 WHERE vs HAVING | Busy consultants with long stays | - | retired |
| Q705 | W3 window vs GROUP BY | One admission's moves | - | retired |
| Q706 | STR string functions | Initials | - | retired |
| Q707 | S1 set operations | Only ever an emergency | - | retired |
| Q708 | W1 window frames | First and last readings | - | retired |
| Q709 | D1 dates & times | Admissions by month | - | retired |
| Q710 | D1 dates & times | Admitted in the night | - | retired |
| Q711 | INT intervals | Length of stay so far | - | retired |
| Q712 | INT intervals | Who was where at eight o'clock | - | retired |
| Q713 | INT intervals | Admitted twice at once | - | retired |
| Q714 | INT intervals | Back within thirty days | - | retired |
| Q715 | INT intervals | Nightingale, day by day | - | retired |
| Q716 | C2 grain | Procedures and prescriptions, per ward | - | retired |
| Q717 | J2 outer joins | Never admitted | - | retired |
| Q718 | J2 outer joins | Never on the rota | - | retired |
| Q719 | INT intervals | Controlled drugs on Fleming | - | retired |
| Q720 | W1 window frames | Admissions accumulating, per ward | - | retired |
| Q721 | W2 window ranking | Consultants by caseload | - | retired |
| Q722 | W3 window vs GROUP BY | Each route's share of the ward | - | retired |
| Q723 | W2 window ranking | The three highest earners per category | - | retired |
| Q724 | R1 recursive CTE | Fill the division down the tree **(script)** | - | retired |
| Q725 | DDL constraints | An id that is never reused **(script)** | - | retired |
| Q726 | DDL constraints | Notes that go with the patient **(script)** | - | retired |
| Q727 | TXN transactions | The child before the parent **(script)** | - | retired |
| Q728 | TRG triggers | Fail the row, keep what came before **(script)** | - | retired |
| Q729 | VIEW views | Stop, do not delete **(script)** | - | retired |
| Q730 | IDX partial index | One open admission per patient **(script)** | - | retired |
| Q731 | TMP temp tables | Scratch space that leaves no trace **(script)** | - | retired |
| Q1417 | TOPTWO RANK per partition over a grouped query | The two busiest vets at each clinic | - | retired |
| Q1418 | IDLE LEFT JOIN with conditions in ON, IS NULL | Vets who saw nobody in September | - | retired |
| Q1419 | POWERCUT overlap of a range with two fixed timestamps | The power cut at Hillcrest | - | retired |
| Q1420 | INSURED COUNT(column) and a percentage with 100.0 | Chipped and insured, by species | - | retired |
| Q1421 | NAMES GROUP_CONCAT with an ORDER BY inside | Four pets on one line | - | retired |
| Q1422 | AGES CASE bands grouped, first true branch wins | Puppies, adults and seniors | - | retired |
| Q1423 | WEEK both ends of a timestamp range closed | One week at Riverside, day by day | - | retired |
| Q1424 | RUNNING running total, SUM(SUM()) OVER (ORDER BY) | Old Forge's billing as it mounts up | - | retired |
| Q1425 | BIGSPEND HAVING on a sum three joins from the group | The owners with the biggest bills this year | - | retired |
| Q1426 | SWAP UPDATE that swaps two values with CASE | Two insurers entered the wrong way round **(script)** | - | retired |
| Q1427 | UPSERT INSERT ON CONFLICT DO UPDATE on a UNIQUE column | A clinic moves, and a clinic opens **(script)** | - | retired |
| Q1428 | FOLLOWUP INSERT SELECT of seven columns with strftime modifiers | A check-up two weeks after surgery **(script)** | - | retired |
| Q1429 | REFUND AFTER UPDATE OF trigger with WHEN, OLD and NEW | Cancel in good time and the money goes back **(script)** | - | retired |
| Q1430 | SEEN ALTER TABLE, a fill, and an AFTER INSERT trigger | When was each pet last seen? **(script)** | - | retired |
| Q1431 | SICKDAY two UPDATEs whose order matters, in a transaction | A vet is off sick tomorrow **(script)** | - | retired |
| P686 | PY3 round to the nearest 50 | Prices end in 00 or 50 | - | retired |
| P687 | PY4 count the items past a limit | How many are overdue? | - | retired |
| P688 | PY4 add up only the negatives | How much was given back? | - | retired |
| P689 | PY4 add up the digits of a text | The digits of a chip number, added up | - | retired |
| P690 | PY4 a while loop that counts | How many weeks on the diet? | - | retired |
| P691 | PY3 empty, or nothing but spaces | Is the note blank? | - | retired |
| P692 | PY3 a line of dashes as long as a title | A title with a line under it | - | retired |
| P693 | PY4 keep only the digits | A phone number, digits only | - | retired |
| P694 | PY3 does the text start with a title | Is that one of the vets? | - | retired |
| P695 | PY3 rearrange the parts of a date | A date the way letters write it | - | retired |
| P696 | PY4 sort items into two lists | Seen this year, and not | - | retired |
| P697 | PY3 move one item to the front | An emergency goes to the front | - | retired |
| P698 | PY4 a total for each inner list | Each day's takings | - | retired |
| P699 | PY3 every other item, by a slice step | Every other Saturday | - | retired |
| P700 | PY4 the row with the smallest value | Which is the youngest? | - | retired |
| Q1402 | BOSS self-join to a parent row, kept by LEFT JOIN | Who answers to whom | - | retired |
| Q1403 | UNDER recursive CTE down a hierarchy | Everyone under Ruth Jessop | - | retired |
| Q1404 | CLASH self-join with a half-open overlap test | One vet, two animals, the same minutes | - | retired |
| Q1405 | UNSEEN NOT EXISTS with a join inside | Owners whose animals have never been in | - | retired |
| Q1406 | HOUSE WHERE on rows, two tests in HAVING | A house full of different animals | - | retired |
| Q1407 | GROWTH LAG over visit order, NULLs filtered first | A puppy on the scales | - | retired |
| Q1408 | BILLED SUM of qty times price down a four-table chain | What each clinic billed in 2026 | - | retired |
| Q1409 | OWING two CTE sums, LEFT JOIN and COALESCE | September's bills that are not settled | - | retired |
| Q1410 | MINUTES strftime seconds subtracted | How long a visit lasts | - | retired |
| Q1411 | CHIPFREE DELETE from a child table, chosen three tables away | Microchips are free on the plus plan **(script)** | - | retired |
| Q1412 | LATE UPDATE of two columns with an exact timestamp | Appointments for animals that have died **(script)** | - | retired |
| Q1413 | NOSHOW INSERT SELECT with CASE over a month of timestamps | A fee for not turning up **(script)** | - | retired |
| Q1414 | CLAIMS CREATE VIEW, then INSERT from it | A view of every bill, and Petsure settles up **(script)** | - | retired |
| Q1415 | DIARY BEFORE INSERT trigger with RAISE on an overlap | No vet in two places at once **(script)** | - | retired |
| Q1416 | FORGET five DELETEs in foreign-key order, one transaction | An owner asks to be forgotten **(script)** | - | retired |
| P671 | PY3 two decimal places, always | Grams on the scales, kilos on the card | - | retired |
| P672 | PY3 add minutes to a clock time | When does the appointment end? | - | retired |
| P673 | PY4 the last value that is not None | The last weight on record | - | retired |
| P674 | PY4 sum of quantity times price | Adding up the bill | - | retired |
| P675 | PY3 a percentage, guarding the division | What share turned up? | - | retired |
| P676 | PY3 right length and all digits | Is that a microchip number? | - | retired |
| P677 | PY3 the last word of a name | Filed under the surname | - | retired |
| P678 | PY3 capital first letter, rest untouched | A note that starts with a capital | - | retired |
| P679 | PY3 a or an, by the first letter | A dog, an iguana | - | retired |
| P680 | PY3 the text between two markers | The warning in square brackets | - | retired |
| P681 | PY3 max with a key | The longest name on the list | - | retired |
| P682 | PY4 unpack pairs and add the differences | Minutes booked in a morning | - | retired |
| P683 | PY3 enumerate from one | The waiting list, numbered | - | retired |
| P684 | PY3 going round a list with % | The vets take turns | - | retired |
| P685 | PY4 the latest match in a list of rows | When was that pet last in? | - | retired |
| Q1387 | PAIRS self-join listing each pair once | Rooms that can stand in for each other | - | retired |
| Q1388 | QUIET outer join with HAVING on COUNT(column) | Rooms February nearly forgot | - | retired |
| Q1389 | TOPRATE row value IN a two-column subquery | The best price each room ever fetched | - | retired |
| Q1390 | TWOHELD self-join with a status for each alias | Two bookings held, one let go | - | retired |
| Q1391 | FAITHFUL two tests in one HAVING | Guests who never try anywhere else | - | retired |
| Q1392 | BOTH INTERSECT and EXCEPT | Both Keswick hotels, never Spa Gardens | - | retired |
| Q1393 | DOUBLE HAVING on a sum, not WHERE on a row | Stays where the extras outran the room | - | retired |
| Q1394 | MOVING window frame, ROWS BETWEEN | A three-month moving average of room revenue | - | retired |
| Q1395 | YEARAGO CTE joined to itself | This year against last, month by month | - | retired |
| Q1396 | PARKING DELETE from a child table, chosen three tables away | Gold members park free at Spa Gardens **(script)** | - | retired |
| Q1397 | SEVEN UPDATE from GROUP BY HAVING, sparing some rows | Seven hotels makes you silver **(script)** | - | retired |
| Q1398 | CLOSURE UPDATE of two columns by an overlap test | Lakeside Lodge shuts for a fortnight **(script)** | - | retired |
| Q1399 | LASTSTAY ALTER TABLE ADD COLUMN, filled and used | A column for the last stay, and a shorter mailing list **(script)** | - | retired |
| Q1400 | STARS CREATE VIEW, then two UPDATEs that read it | Stars that follow the reviews **(script)** | - | retired |
| Q1401 | UNIQUE unique index, and a partial one | Two rules the database keeps by itself **(script)** | - | retired |
| P656 | PY3 clock text to minutes | Half past two, in minutes | - | retired |
| P657 | PY3 a percentage off, in whole cents | Fifteen per cent off | - | retired |
| P658 | PY3 range counting down | Three nights left, two, one | - | retired |
| P659 | PY4 the first item that passes, or None | The first charge over the limit | - | retired |
| P660 | PY4 differences between neighbours | What the meter says each morning | - | retired |
| P661 | PY3 split and join to tidy spaces | One space between words, none at the ends | - | retired |
| P662 | PY3 cut to a width, dots included | A name that fits on the label | - | retired |
| P663 | PY4 any character passes a test | Is there a number in it? | - | retired |
| P664 | PY3 a range written as text | Rooms 101 to 105 | - | retired |
| P665 | PY3 commas, then 'and' before the last | Ada, Hugo and Mei | - | retired |
| P666 | PY3 position counted from one, or zero | Where am I in the queue? | - | retired |
| P667 | PY3 sorted, reversed, and sliced | The three best scores | - | retired |
| P668 | PY4 is each item at least the one before | Is the list in order? | - | retired |
| P669 | PY4 one column from a list of rows | Just the names from the register | - | retired |
| P670 | PY4 longest run, carrying two counts | The longest run of nights let | - | retired |
| Q1372 | ABOVE window AVG per partition, no ORDER BY | Rooms priced well above their own hotel | - | retired |
| Q1373 | FIRST ROW_NUMBER partitioned by two columns | How each hotel's guests first found it | - | retired |
| Q1374 | CALENDAR recursive CTE of dates, outer-joined | Abbey Steps, night by night, to the end | - | retired |
| Q1375 | DOMAIN instr and substr on text | Where the guests' email lives | - | retired |
| Q1376 | EXTEND self-join under two aliases | A stay extended by booking again | - | retired |
| Q1377 | EVERY COUNT(DISTINCT) against a counted subquery | Guests who have tried every hotel | - | retired |
| Q1378 | WDAY strftime to group by weekday | Which day of the week guests arrive | - | retired |
| Q1379 | PCT share of a total by SUM(SUM()) OVER () | Each channel's share of the room revenue | - | retired |
| Q1380 | BILL UNION ALL of three tables | The bill for booking 15410, line by line | - | retired |
| Q1381 | UPLIFT UPDATE with CASE in the SET | Fellfoot Inn puts its prices up, by kind of room **(script)** | - | retired |
| Q1382 | CAP UPDATE FROM a joined table | Nobody pays over the list price at Station House **(script)** | - | retired |
| Q1383 | ZERO DELETE of groups chosen by HAVING | Deposits paid and refunded in full **(script)** | - | retired |
| Q1384 | BILLS CREATE VIEW, then INSERT from it | A view of every bill, and a night audit that reads it **(script)** | - | retired |
| Q1385 | ARCHIVE CREATE TABLE AS SELECT, then delete in order | Abbey Steps' dead bookings leave the live tables **(script)** | - | retired |
| Q1386 | TOTALS totals table kept by an AFTER INSERT trigger | A total of extras that keeps itself up to date **(script)** | - | retired |
| P641 | PY3 one night, two nights | One night or two nights | - | retired |
| P642 | PY3 cents to money text, padded | Cents as a number, money as text | - | retired |
| P643 | PY3 bands with if, elif, else | What a late check-out costs | - | retired |
| P644 | PY4 position of the largest | Which stay was the longest? | - | retired |
| P645 | PY4 every item passes a test | Has everyone settled up? | - | retired |
| P646 | PY3 split in two and swap | Surname first, turned round | - | retired |
| P647 | PY4 first letter of each word | Initials for the luggage tag | - | retired |
| P648 | PY3 slice, upper and zero padding | The code on a key card | - | retired |
| P649 | PY3 membership after tidying text | Did the guest say yes? | - | retired |
| P650 | PY4 count whole words, not substrings | How often does the note say it? | - | retired |
| P651 | PY3 the last n of a list, and none | The last few lines of the log | - | retired |
| P652 | PY4 keep what is not in another list | The rooms nobody has taken | - | retired |
| P653 | PY4 drop repeats, keep the order | A guest list with nobody on it twice | - | retired |
| P654 | PY3 zip two lists into lines | Who is in which room? | - | retired |
| P655 | PY4 split a list into groups of n | A party seated at tables | - | retired |
| Q1357 | DEAREST RANK per partition, filtered outside | The two dearest rooms in each hotel | - | retired |
| Q1358 | FREE NOT EXISTS over an overlap | Rooms free for four nights in July | - | retired |
| Q1359 | WEEK outer join with its conditions in ON | Every room at Fellfoot Inn, busy or not | - | retired |
| Q1360 | GAP LAG over an ordered window | How long between one stay and the next | - | retired |
| Q1361 | BANDS CTE grouped, then grouped again | Once, a few times, or a regular | - | retired |
| Q1362 | LAPSED EXISTS beside NOT EXISTS | Came in 2025 and have not been back | - | retired |
| Q1363 | DISCOUNT SUM of a product worked out per row | What each channel gives away | - | retired |
| Q1364 | TWOSUMS two child tables summed before joining | Extras and payments, side by side | - | retired |
| Q1365 | RUNNING window SUM over a grouped query | The year's takings as they mounted up | - | retired |
| Q1366 | REPOST upsert with ON CONFLICT DO UPDATE | A review posted, or posted again **(script)** | - | retired |
| Q1367 | REPRICE UPDATE SET from a correlated subquery | List prices reset to what guests paid **(script)** | - | retired |
| Q1368 | LATEST DELETE by ROW_NUMBER per group | One review per guest per hotel **(script)** | - | retired |
| Q1369 | MERGE three steps in foreign-key order | One guest, entered twice **(script)** | - | retired |
| Q1370 | EARLY change first, then insert from it | Leaving early, and settling up **(script)** | - | retired |
| Q1371 | RATELOG log table and AFTER UPDATE trigger with WHEN | Who changed that price? **(script)** | - | retired |
| P626 | PY4 running total as a list | The bill as it mounts up | - | retired |
| P627 | PY3 divmod into a pair | Weeks and odd nights | - | retired |
| P628 | PY3 round up with floor division | How many rooms does the party need? | - | retired |
| P629 | PY3 every nth free by floor division | Every seventh night is free | - | retired |
| P630 | PY4 count while a running total fits | How many nights can they afford? | - | retired |
| P631 | PY3 partition at the first separator | A request and its detail | - | retired |
| P632 | PY3 or as a fallback for an empty value | Dear whoever you are | - | retired |
| P633 | PY3 capitalise each word of a name | A name typed in a hurry | - | retired |
| P634 | PY3 money text to whole cents | Money as text, cents as a number | - | retired |
| P635 | PY3 join numbers after str | The rooms on one line | - | retired |
| P636 | PY4 every position of a value | Which rooms are free? | - | retired |
| P637 | PY3 rotate a list, wrapping round | The rota moves on | - | retired |
| P638 | PY4 nested loops building labels | Every door in the building | - | retired |
| P639 | PY3 reverse into a new list | Starting from the far end | - | retired |
| P640 | PY4 sum from pairs with a filter | One guest's nights, added up | - | retired |
| Q1342 | ROOMS join with GROUP BY and MIN, MAX | What each hotel has to sell | - | retired |
| Q1343 | NEVER LEFT JOIN counting the unmatched | Guests on the books who have never booked | - | retired |
| Q1344 | NIGHTS julianday difference summed | Room-nights sold in 2025 | - | retired |
| Q1345 | INHOUSE half-open range on a night | Who was in the house on New Year's Eve | - | retired |
| Q1346 | LEAD date() of a timestamp before subtracting | How far ahead each channel books | - | retired |
| Q1347 | OVERLAP two ranges inside EXISTS | Cancelled nights that were sold again | - | retired |
| Q1348 | SIGNS conditional sums by sign | Money taken and money given back | - | retired |
| Q1349 | EXTRAS LEFT JOIN to an aggregate with COALESCE | What a stay spends on extras | - | retired |
| Q1350 | REVIEWED COUNT(column) beside COUNT(*) | How many stays are reviewed, and how well | - | retired |
| Q1351 | GALA INSERT SELECT with a computed amount | The gala dinner goes on every bill **(script)** | - | retired |
| Q1352 | PROMOTE UPDATE from GROUP BY HAVING | A hundred nights makes you gold **(script)** | - | retired |
| Q1353 | PURGE DELETE with NOT EXISTS and a date | Old names that never became guests **(script)** | - | retired |
| Q1354 | CANCEL two tables in one transaction | A cancellation, and the deposit back **(script)** | - | retired |
| Q1355 | MOVE split a row, copy before changing | A guest who changed rooms mid-stay **(script)** | - | retired |
| Q1356 | GUARD BEFORE INSERT trigger with RAISE | No room is sold twice **(script)** | - | retired |
| P611 | PY3 days between two dates | How many nights is the stay? | - | retired |
| P612 | PY3 add days to a date | The morning they leave | - | retired |
| P613 | PY3 weekday of a date | What day of the week is that? | - | retired |
| P614 | PY3 list of dates from a range | Every night of the stay | - | retired |
| P615 | PY3 overlap of two ranges | Do the two stays collide? | - | retired |
| P616 | PY3 split an amount exactly | A bill split so that it adds up | - | retired |
| P617 | PY3 two counts returned together | Adults and children in the party | - | retired |
| P618 | PY4 first name plus a count | A booking's guests on one line | - | retired |
| P619 | PY4 shape of an email address | Does that look like an email address? | - | retired |
| P620 | PY3 truncate a list with a count | A long guest list, cut short | - | retired |
| P621 | PY3 slice from the end | Which floor is the room on? | - | retired |
| P622 | PY3 next in a list, stopping at the top | An upgrade, if there is one | - | retired |
| P623 | PY3 filter by odd or even | The rooms that face the sea | - | retired |
| P624 | PY3 flatten a list of lists | Every room on every floor | - | retired |
| P625 | PY3 swap two positions on a copy | Two guests swap rooms | - | retired |
| Q1327 | LIKE1 one-character wildcard | First names of exactly four letters | - | retired |
| Q1328 | GLOB character class | Postcode areas that end in two digits | - | retired |
| Q1329 | PAD printf zero-padding, joined by concatenation | A reference number for the reminder letters | - | retired |
| Q1330 | RECORD window MAX to 1 PRECEDING | The months that set a record | - | retired |
| Q1331 | YOY LAG with an offset of 12 | This month against the same month last year | - | retired |
| Q1332 | NAMESAKE COUNT OVER a partition | Customers who share their name with another | - | retired |
| Q1333 | OFFSET LIMIT with OFFSET | Fourth, fifth and sixth place | - | retired |
| Q1334 | YEARS completed years by anniversary | Completed years of service | - | retired |
| Q1335 | ATLEAST join on >= to an inline table | How many customers reach each level | - | retired |
| Q1336 | LOOKUP multi-row VALUES with a scalar subquery | Two new starters at Hillcrest **(script)** | - | retired |
| Q1337 | SETSUB correlated subquery in SET | Bays to match the people **(script)** | - | retired |
| Q1338 | NEITHER DELETE with NOT IN | Old trails, thinned to their two ends **(script)** | - | retired |
| Q1339 | REBUILD create, copy, drop, rename | A new rule for a table that already exists **(script)** | - | retired |
| Q1340 | LASTID last_insert_rowid across steps | Riverside opens, with staff and customers **(script)** | - | retired |
| Q1341 | CASCADE BEFORE DELETE trigger | A parcel that takes its trail with it **(script)** | - | retired |
| P596 | PY3 compare after tidying | The same code, typed two ways | - | retired |
| P597 | PY3 leading number or None | The house number at the start of an address | - | retired |
| P598 | PY3 remove a known ending | A company name without its ending | - | retired |
| P599 | PY3 mask all but the last four | An account number with its last four showing | - | retired |
| P600 | PY3 count a letter in either case | How many times a letter appears | - | retired |
| P601 | PY3 safe int with a fallback | A quantity typed into a form | - | retired |
| P602 | PY3 clamp to a range | A bay number kept within the depot | - | retired |
| P603 | PY3 thousands separator | A parcel count with commas | - | retired |
| P604 | PY3 labels from a range | Delivery slots, on the hour | - | retired |
| P605 | PY3 membership after normalising | Is it the weekend? | - | retired |
| P606 | PY3 chunks of n | Parcels shelved so many to a shelf | - | retired |
| P607 | PY3 split a list in half | One load between two vans | - | retired |
| P608 | PY3 insert after a value | An extra stop, straight after another | - | retired |
| P609 | PY3 all against an allowed list | Is every status one we know? | - | retired |
| P610 | PY3 right-align to the widest | Numbers lined up on the right | - | retired |
| Q1312 | FULL OUTER JOIN of two aggregates | Hires and leavers, depot by depot | - | retired |
| Q1313 | FANOUT aggregate before joining | Postage and invoices, side by side | - | retired |
| Q1314 | LATEST correlated ORDER BY LIMIT 1 | Each depot's newest courier | - | retired |
| Q1315 | QTR quarter by integer division | Parcels and postage by quarter | - | retired |
| Q1316 | WEEK weekday modifier to a Monday | June, week by week | - | retired |
| Q1317 | COHORT month of first parcel | The month each sender first sent | - | retired |
| Q1318 | WAVG row against a window AVG | Parcels that cost twice their service's average | - | retired |
| Q1319 | CNTCOL COUNT(*) vs COUNT(column) in HAVING | Customers with nothing outstanding | - | retired |
| Q1320 | MINMAX HAVING MIN = MAX | Customers who always pay the same way | - | retired |
| Q1321 | CLONE INSERT SELECT copying a row | A second depot, copied from the first **(script)** | - | retired |
| Q1322 | UPWIN UPDATE chosen by a window function | The longest-serving bike courier gets a van **(script)** | - | retired |
| Q1323 | DELROW DELETE by row-value IN | Invoices not worth chasing **(script)** | - | retired |
| Q1324 | SWAP exchange with a TEMP table | Two depots swap their couriers **(script)** | - | retired |
| Q1325 | MERGE two records in FK order | One customer, registered twice **(script)** | - | retired |
| Q1326 | TALLY summary table kept by a trigger | A running tally the database keeps itself **(script)** | - | retired |
| P581 | PY3 collapse runs of spaces | A label with its spacing put right | - | retired |
| P582 | PY3 capitalise the first letter only | A first letter capitalised, the rest left alone | - | retired |
| P583 | PY3 keep only the digits | Just the digits of a phone number | - | retired |
| P584 | PY3 text between two markers | The note in brackets | - | retired |
| P585 | PY3 repeat a character to a length | A heading, underlined | - | retired |
| P586 | PY3 startswith a tuple | Does the code belong to one of our depots? | - | retired |
| P587 | PY3 search ignoring case | Names that contain the search term | - | retired |
| P588 | PY4 validate a clock time | Is that really a time? | - | retired |
| P589 | PY4 last position of a value | The last time the parcel was on a van | - | retired |
| P590 | PY3 any with strip | Is any field on the form blank? | - | retired |
| P591 | PY3 expand a text range | Bay numbers from a range on the rota | - | retired |
| P592 | PY3 pairs into two lists | Codes in one list, postage in another | - | retired |
| P593 | PY4 merge two lists without repeats | Two manifests, merged | - | retired |
| P594 | PY3 remove every occurrence | A status struck from the trail, everywhere | - | retired |
| P595 | PY3 every nth item by a stepped slice | Every third parcel is spot-checked | - | retired |
| Q1297 | LIKE ends-with pattern | Businesses whose name ends in Supplies | - | retired |
| Q1298 | INSTR with SUBSTR | The surnames with the most customers | - | retired |
| Q1299 | RTRIM with a character list | Customers by postcode town | - | retired |
| Q1300 | FIRSTV FIRST_VALUE per partition | How long after the depot's first hire | - | retired |
| Q1301 | SHARE window over grouped rows | Each region's share of the postage | - | retired |
| Q1302 | RANK top of group with ties | June's biggest sender at each depot, ties included | - | retired |
| Q1303 | VALUES inline table in a CTE | How much of the postage is the weight surcharge | - | retired |
| Q1304 | ROWVAL row-value comparison | Every parcel on parcel 1's route | - | retired |
| Q1305 | UNION distinct stack | How many depots a customer's post has touched | - | retired |
| Q1306 | SETROW multi-column SET | Old Foundry's debts, settled **(script)** | - | retired |
| Q1307 | IGNORE INSERT OR IGNORE | A minimum charge for the quiet accounts **(script)** | - | retired |
| Q1308 | DEDUPE DELETE keeping one per group | One failed attempt per parcel is enough **(script)** | - | retired |
| Q1309 | TXN transaction of three UPDATEs | Closing Southfield, all or nothing **(script)** | - | retired |
| Q1310 | ORDER archive then delete in order | Lost parcels, archived and then removed **(script)** | - | retired |
| Q1311 | INSTEAD OF trigger on a view | A delivery procedure you call with INSERT **(script)** | - | retired |
| P566 | PY3 max with a key | The longest word on the label | - | retired |
| P567 | PY3 count changes with zip | How often the status changed | - | retired |
| P568 | PY3 most common by count | The code scanned most often | - | retired |
| P569 | PY3 first number not in a list | The lowest free loading bay | - | retired |
| P570 | PY3 count matching positions | How much of the manifest matches the van | - | retired |
| P571 | PY3 truncate with an ellipsis | A line cut to fit the label | - | retired |
| P572 | PY4 ordinal suffix | 1st, 2nd, 3rd, 4th | - | retired |
| P573 | PY3 enumerate from one | The steps of a delivery, numbered | - | retired |
| P574 | PY3 initials of words | A depot's initials | - | retired |
| P575 | PY3 strip characters from the right | The letters of a postcode area | - | retired |
| P576 | PY4 interleave two lists | Two loads, taken turn about | - | retired |
| P577 | PY3 replace a value throughout | A relabelled parcel, corrected everywhere | - | retired |
| P578 | PY3 next item, wrapping round | Who is next on the rota | - | retired |
| P579 | PY3 sort ignoring case | Names in order, whatever their capitals | - | retired |
| P580 | PY3 same items in any order | Do the two vans carry the same load? | - | retired |
| Q1282 | INTERSECT set intersection | Customers who have used both ends of the price list | - | retired |
| Q1283 | EXCEPT set difference | Couriers who delivered last year and not this | - | retired |
| Q1284 | DRK DENSE_RANK against RANK | Depots ranked by staff, ties sharing a place | - | retired |
| Q1285 | BTW half-open date range | June's deliveries, and the day BETWEEN loses | - | retired |
| Q1286 | EOM last day of month by modifiers | Handed in on the last day of the month | - | retired |
| Q1287 | CLAMP scalar MAX and MIN | Days on the payroll inside the data | - | retired |
| Q1288 | WRD LENGTH and REPLACE | How many words in a customer's name | - | retired |
| Q1289 | TYP typeof | What the postcode area column actually holds | - | retired |
| Q1290 | JSE json_each | Parcels bound for the depots on a list | - | retired |
| Q1291 | HAV HAVING vs nested aggregate | Depots busier than the average depot | - | retired |
| Q1292 | EXS EXISTS as a column | Which depots can take a lorry load | - | retired |
| Q1293 | TTL TOTAL vs SUM | June's postage at every depot, zero included | - | retired |
| Q1294 | UNQ partial unique index | One delivery scan per parcel, enforced **(script)** | - | retired |
| Q1295 | UPC UPDATE with CASE | More loading bays, more in the centre **(script)** | - | retired |
| Q1296 | AUD AFTER DELETE audit trigger | A record of every invoice written off **(script)** | - | retired |
| P551 | PY3 count in a half-open window | Scans inside a time window | - | retired |
| P552 | PY3 next with a default | The code with a given number | - | retired |
| P553 | PY3 strict majority | Was most of the batch delivered? | - | retired |
| P554 | PY3 size of an intersection | How many codes two vans share | - | retired |
| P555 | PY3 sum of converted parts | The numbers in a batch, added up | - | retired |
| P556 | PY3 signed percentage | A change with its sign showing | - | retired |
| P557 | PY3 minutes between clock times | Minutes from one scan to the next | - | retired |
| P558 | PY3 range or single value | A weight band as a label | - | retired |
| P559 | PY3 dotted leader | A line of the price list | - | retired |
| P560 | PY3 reorder a date | A date the British way round | - | retired |
| P561 | PY4 dedupe ignoring case | Repeats dropped, whatever their case | - | retired |
| P562 | PY3 pair up a flat list | A flat list of scans, paired up | - | retired |
| P563 | PY3 move to the front | An urgent parcel moved to the front | - | retired |
| P564 | PY3 strictly increasing | Are the weights strictly rising? | - | retired |
| P565 | PY3 pad a list | A trail padded to a fixed length | - | retired |
| Q1267 | STREAK gaps and islands | Each bike courier's longest unbroken run of days | - | retired |
| Q1268 | MA7 ROWS frame before the filter | A week's collections, rolling | - | retired |
| Q1269 | GC GROUP_CONCAT with ORDER BY | A troubled trail in one line | - | retired |
| Q1270 | DIV relational division | Customers who have sent to every region | - | retired |
| Q1271 | SELF self-join on region | Neighbours in the same region | - | retired |
| Q1272 | SPINE recursive date spine | Old Foundry, month by month, to the end | - | retired |
| Q1273 | ANTI LEFT JOIN anti-join | Businesses that have never been billed | - | retired |
| Q1274 | DST CUME_DIST with a FILTERed MIN | What it takes to be a top-ten-per-cent sender | - | retired |
| Q1275 | FMT printf with a thousands separator | Invoiced money, printed as money | - | retired |
| Q1276 | MED median by ROW_NUMBER against COUNT | The middle parcel of each service | - | retired |
| Q1277 | WKND AVG of a comparison on strftime | Weekend deliveries, by vehicle | - | retired |
| Q1278 | RATE ratio with a tiebreak, top five | The couriers whose attempts most often succeed | - | retired |
| Q1279 | UPDFROM UPDATE ... FROM | A closed depot's customers move to the hub **(script)** | - | retired |
| Q1280 | UPDTRG AFTER UPDATE OF trigger with WHEN | Marking a parcel delivered writes its last scan **(script)** | - | retired |
| Q1281 | INSSEL INSERT ... SELECT with GROUP BY | Billing June **(script)** | - | retired |
| P536 | PY3 rank by counting heavier | Where a parcel ranks by weight | - | retired |
| P537 | PY4 first mismatch with zip | Where the manifest and the scans first disagree | - | retired |
| P538 | PY3 capacity minus a sum | Room left in the van | - | retired |
| P539 | PY4 membership over nested lists | How many trails had a failure anywhere | - | retired |
| P540 | PY3 all share a derived value | Is the whole batch from one depot? | - | retired |
| P541 | PY3 bucket to a slot label | The delivery slot for an hour | - | retired |
| P542 | PY3 slice of a timestamp | Just the time of a scan | - | retired |
| P543 | PY3 ratio in lowest terms | Parcels per courier, as a ratio | - | retired |
| P544 | PY3 multi-line f-string | A three-line address label | - | retired |
| P545 | PY3 signed difference in words | Early, late, or on time | - | retired |
| P546 | PY4 filter nested lists by last item | The trails that were not lost | - | retired |
| P547 | PY3 sort by a tuple key | Codes in depot order, then by number | - | retired |
| P548 | PY3 duplicates ignoring case | The same code typed two ways | - | retired |
| P549 | PY3 split into tuples | Codes taken apart | - | retired |
| P550 | PY3 sorted check on a derived key | Are the codes in numeric order? | - | retired |
| Q1252 | LEADT LEAD within a partition | What happens after the van leaves | - | retired |
| Q1253 | LASTV LAST_VALUE with the frame opened | Where the moving parcels are | - | retired |
| Q1254 | PIVOT conditional-sum pivot | Attempts, failures and deliveries, vehicle by vehicle | - | retired |
| Q1255 | JSON json_group_object at the right grain | Where each region's parcels go, as one JSON object | - | retired |
| Q1256 | UNIONALL UNION ALL stacking two ends | Parcels leaving each region, and arriving | - | retired |
| Q1257 | MULTI COUNT DISTINCT in HAVING | Customers who use more than one depot | - | retired |
| Q1258 | NTILE NTILE(4) | Parcels in four weight bands of equal size | - | retired |
| Q1259 | CPK ratio of sums | What a kilogram costs to send | - | retired |
| Q1260 | FILTER FILTER clause | Paid and unpaid, side by side, by home depot | - | retired |
| Q1261 | IDLE span minus distinct days | Days without a delivery | - | retired |
| Q1262 | RUN running SUM | Parcels to date, month by month | - | retired |
| Q1263 | BANDS CASE with ranges | Couriers by how long they have been here | - | retired |
| Q1264 | RAISE BEFORE INSERT trigger with RAISE | A parcel cannot be delivered twice **(script)** | - | retired |
| Q1265 | GEN VIRTUAL generated column | Kilograms, computed on the fly **(script)** | - | retired |
| Q1266 | TMP TEMP table feeding INSERT SELECT | Refunds for the lost parcels **(script)** | - | retired |
| P521 | PY3 index with a start | The next attempt after a point in the trail | - | retired |
| P522 | PY3 nth largest | The second-heaviest parcel | - | retired |
| P523 | PY3 filter by a converted part | Codes numbered above a line | - | retired |
| P524 | PY3 count by text date | Deliveries before the cut-off | - | retired |
| P525 | PY4 any over last items | Is anything in the batch lost? | - | retired |
| P526 | PY3 padded id in a label | An invoice number from its parts | - | retired |
| P527 | PY3 plural and money together | A one-line summary of the month | - | retired |
| P528 | PY3 text bar | A percentage as a bar of hashes | - | retired |
| P529 | PY3 join with conditional quoting | An address as a CSV line | - | retired |
| P530 | PY3 mask each word | A name reduced to initials and stars | - | retired |
| P531 | PY3 filter by a format test | Only the codes that are well formed | - | retired |
| P532 | PY3 sort by a custom order | Services in priority order | - | retired |
| P533 | PY3 split a list at a value | The trail before and after arrival | - | retired |
| P534 | PY3 removeprefix over a list | Codes with the depot stripped off | - | retired |
| P535 | PY3 max over a filtered zip | The latest delivery in the batch | - | retired |
| Q1237 | LASTFAIL correlated MAX for the latest row | The parcels that were never heard of again | - | retired |
| Q1238 | HIST aggregate of an aggregate | How long a trail is | - | retired |
| Q1239 | QUIET LAG partitioned | The longest quiet spell at each depot | - | retired |
| Q1240 | GRID CROSS JOIN grid with zeros | Every depot, every month of 2026, zeros included | - | retired |
| Q1241 | PART window SUM partitioned | Each depot's share of its region | - | retired |
| Q1242 | TOP1 ROW_NUMBER = 1 per group | The busiest hour at each depot's counter | - | retired |
| Q1243 | HAV two aggregates in HAVING | Big senders who pay well | - | retired |
| Q1244 | PAYLAG filtered before grouping | How quickly invoices get paid, by method | - | retired |
| Q1245 | NOTBILLED NOT EXISTS on two columns | June's postage, not yet on a bill | - | retired |
| Q1246 | COAL COALESCE inside julianday | How long couriers stay | - | retired |
| Q1247 | FIRST30 LEFT JOIN condition in ON with a date modifier | A new courier's first month | - | retired |
| Q1248 | BARE SQLite bare column beside MAX | The top courier at each depot | - | retired |
| Q1249 | VIEW CREATE VIEW | A view of the lost parcels **(script)** | - | retired |
| Q1250 | UPSERT ON CONFLICT DO UPDATE | One invoice corrected, one created, in one statement **(script)** | - | retired |
| Q1251 | ADDCOL ADD COLUMN then UPDATE | A flag column, added and filled **(script)** | - | retired |
| P506 | PY4 adjacent pair exists | Did a failure come straight after an attempt? | - | retired |
| P507 | PY3 argmax via zip | The code of the heaviest parcel | - | retired |
| P508 | PY3 int of a split part | The number inside a parcel code | - | retired |
| P509 | PY4 count by last item | How many trails end in a delivery | - | retired |
| P510 | PY3 max of lengths with default | The longest trail in the batch | - | retired |
| P511 | PY3 list lookup by index | A billing period as words | - | retired |
| P512 | PY3 check digit | A check digit on the end | - | retired |
| P513 | PY3 f-string with units | A box's size on the label | - | retired |
| P514 | PY3 replace upper wrap | A status as a badge | - | retired |
| P515 | PY3 sentence from parts | A tracking message | - | retired |
| P516 | PY3 filter one list by another | The codes of the parcels over the limit | - | retired |
| P517 | PY4 shape check with guards | Is the trail well formed? | - | retired |
| P518 | PY4 after the last occurrence | The trail since the last failure | - | retired |
| P519 | PY3 sort by a numeric key | Codes in numeric order, not text order | - | retired |
| P520 | PY4 flag repeats with a set | Which scans are repeats | - | retired |
| Q1222 | SEQ ROW_NUMBER per parent | Each parcel's trail, step by step | - | retired |
| Q1223 | TRANSIT julianday hours and AVG of a comparison | How long each service really takes | - | retired |
| Q1224 | FAILED EXISTS counted | Parcels that came back to the depot | - | retired |
| Q1225 | ROUTES two aliases, top ten with tiebreak | The ten busiest routes between depots | - | retired |
| Q1226 | FLOW two scalar subqueries | Parcels in against parcels out, at every depot | - | retired |
| Q1227 | RER conditional sums across a closure | Where Old Foundry's customers went | - | retired |
| Q1228 | WALKIN NULL as a category | Walk-ins at the counter | - | retired |
| Q1229 | UNPAID filtered aggregate top ten | The ten customers who owe the most | - | retired |
| Q1230 | KG ceiling by integer arithmetic | The postage table, recovered from the parcels | - | retired |
| Q1231 | COURIER COUNT DISTINCT date | How many drops a bike courier makes in a day | - | retired |
| Q1232 | WEEKDAY CASE on strftime text | Which day of the week people post things | - | retired |
| Q1233 | MOM LAG with NULL first row | Month on month | - | retired |
| Q1234 | TRG trigger with WHEN | A delivery scan completes the parcel **(script)** | - | retired |
| Q1235 | UPD UPDATE with two conditions | A surcharge on June's heavy parcels **(script)** | - | retired |
| Q1236 | DEL DELETE with NOT EXISTS vs NOT IN | Clearing out the customers who never sent anything **(script)** | - | retired |
| P491 | PY4 item before a value | What happened just before the delivery | - | retired |
| P492 | PY4 count before a value | How many attempts it took | - | retired |
| P493 | PY4 zip and compare | Parcels that never left their depot | - | retired |
| P494 | PY3 nth from the end | The second-last scan | - | retired |
| P495 | PY3 sum of word counts | Words across every line of a label | - | retired |
| P496 | PY3 unit label by threshold | Grams or kilograms, whichever reads better | - | retired |
| P497 | PY3 conditional f-string | A route label that knows when nothing moved | - | retired |
| P498 | PY3 snake case to words | A status code as words | - | retired |
| P499 | PY3 join the non-empty | An address on one line, blanks skipped | - | retired |
| P500 | PY3 max of several values | Will the box fit through the hatch? | - | retired |
| P501 | PY3 filter by prefix | The parcels from one depot | - | retired |
| P502 | PY3 sort one list by another | Parcel codes, lightest first | - | retired |
| P503 | PY3 list of booleans | Which parcels are over the limit | - | retired |
| P504 | PY3 min and max of dates | The first and last collection | - | retired |
| P505 | PY3 derived set sorted | Which depots a batch of codes mentions | - | retired |
| Q1207 | EXS EXISTS as a column | Has this station ever seen a battery job? | - | retired |
| Q1208 | FOJ FULL OUTER JOIN | Paid, rode, or both | - | retired |
| Q1209 | ISNOT IS NOT null-safe | Rides that went somewhere else, open ones included | - | retired |
| Q1210 | PRK PERCENT_RANK | Where each bike stands among its model | - | retired |
| Q1211 | TWOWIN two windows, two partitions | Each station's share of its zone, and of everything | - | retired |
| Q1212 | MOD modulo sample | A one-in-a-hundred sample | - | retired |
| Q1213 | WK strftime %W | Rides by week of the year, 2026 | - | retired |
| Q1214 | MIN00 strftime %M | Rides that began on the hour | - | retired |
| Q1215 | AGEX exact age with birthday adjustment | Members who were 65 or over when the data ends | - | retired |
| Q1216 | UTIL rate per active day | How hard each dock works | - | retired |
| Q1217 | ABS ABS in WHERE | Stations out of balance | - | retired |
| Q1218 | MINC MIN of a CASE | The first casual ride and the first member ride | - | retired |
| Q1219 | RPL REPLACE INTO | A payment re-recorded **(script)** | - | retired |
| Q1220 | RNT RENAME TO with a compatibility view | A table renamed, without breaking the old name **(script)** | - | retired |
| Q1221 | GEN2 STORED generated column | A total that is computed and kept **(script)** | - | retired |
| P476 | PY3 slice after a value | Everywhere the bike went after Harbour | - | retired |
| P477 | PY4 run at the end | How long the bike sat at its last stop | - | retired |
| P478 | PY3 middle item with guard | The halfway stop | - | retired |
| P479 | PY3 difference of two counts | More visits today than yesterday? | - | retired |
| P480 | PY4 count by first letter | How many names start with a vowel | - | retired |
| P481 | PY3 whole percentage with guard | A percentage, rounded, as a label | - | retired |
| P482 | PY3 cents to dollars text | Cents as dollars on a receipt | - | retired |
| P483 | PY3 surname first | A name the way the register writes it | - | retired |
| P484 | PY3 minutes to clock text | Minutes since midnight as a clock time | - | retired |
| P485 | PY3 join with prefix | A bulleted list of names | - | retired |
| P486 | PY3 slice between two values | The stops between Harbour and Stadium | - | retired |
| P487 | PY3 zip with an offset | The legs of a day, from one list | - | retired |
| P488 | PY3 fill blanks | Blanks in the log filled in | - | retired |
| P489 | PY3 split on comma and strip | Names from a comma-separated line | - | retired |
| P490 | PY3 remove by position on a copy | A stop struck out | - | retired |
| Q1192 | ROWEQ row value = subquery | The busiest route, month by month | - | retired |
| Q1193 | JSE json_each | Rides at the stations on a list | - | retired |
| Q1194 | BTW half-open date range | June's rides, and the day BETWEEN loses | - | retired |
| Q1195 | LIK_ LIKE underscore | Four-letter first names | - | retired |
| Q1196 | DOM strftime %d | Which day of the month subscriptions are paid | - | retired |
| Q1197 | SOY start of year modifier | Joined in the first week of the year | - | retired |
| Q1198 | UNX unixepoch | The longest ride of each month, in minutes | - | retired |
| Q1199 | RMAX running MAX | The record ride, month by month | - | retired |
| Q1200 | LAG2 LAG offset and default | Where bike 7 was two rides ago | - | retired |
| Q1201 | CASEORD CASE order of WHENs | Fares in four bands | - | retired |
| Q1202 | CDC COUNT DISTINCT CASE | June's riders against all riders, per station | - | retired |
| Q1203 | EXC2 EXCEPT on two columns | The routes that Old Mill's closure took away | - | retired |
| Q1204 | AUD AFTER DELETE audit trigger | A log of every deleted job **(script)** | - | retired |
| Q1205 | STRICT STRICT table | A table that insists on its types **(script)** | - | retired |
| Q1206 | WOR composite key WITHOUT ROWID | One row per bike per day, keyed by both **(script)** | - | retired |
| P461 | PY4 item after a value | Where the bike went after Harbour | - | retired |
| P462 | PY4 items appearing once | The stations visited only once | - | retired |
| P463 | PY3 count in a slice | Visits before midday | - | retired |
| P464 | PY4 common items in order | Stations both bikes reached, in the first bike's order | - | retired |
| P465 | PY4 first change | When the bike first moved on | - | retired |
| P466 | PY3 twelve-hour clock | The hour on a 12-hour clock | - | retired |
| P467 | PY3 slice and upper | A three-letter station code | - | retired |
| P468 | PY4 if/elif by hour | Good morning, good afternoon, good evening | - | retired |
| P469 | PY4 if/elif countdown words | Today, tomorrow, in 3 days | - | retired |
| P470 | PY3 f-string summary | A ride in one line | - | retired |
| P471 | PY3 all the same | Did the bike stay put all day? | - | retired |
| P472 | PY3 slice up to a value | The stops before the bike reached Harbour | - | retired |
| P473 | PY4 swap first and last | The first and last stops swapped | - | retired |
| P474 | PY3 last n with zero | The last few stops | - | retired |
| P475 | PY3 zip into strings | Each leg of the day, start to end | - | retired |
| Q1177 | NTH NTH_VALUE | The runner-up station in each zone | - | retired |
| Q1178 | EXC EXCLUDE CURRENT ROW | Each bike against its model-mates | - | retired |
| Q1179 | GNG correlated MAX per group | Each member's latest ride | - | retired |
| Q1180 | TXTAGG MIN and MAX on text | First and last in the register, by plan | - | retired |
| Q1181 | COL COLLATE NOCASE | The Uddins, however the name was typed | - | retired |
| Q1182 | TYP typeof | What the rides table actually holds | - | retired |
| Q1183 | CLIM correlated ORDER BY LIMIT | The three latest jobs at each station | - | retired |
| Q1184 | NEWR first per member then running sum | New riders by month, and the running total | - | retired |
| Q1185 | SLF2 self-join on two columns | Family at the same station | - | retired |
| Q1186 | RSUM ratio of sums | What a kilometre costs, by plan | - | retired |
| Q1187 | GRPB GROUP BY a boolean | Members and casuals, model by model | - | retired |
| Q1188 | QTR quarters by integer arithmetic | Rides and fares by quarter | - | retired |
| Q1189 | IOT INSTEAD OF trigger | Deleting from the open-jobs view closes the job **(script)** | - | retired |
| Q1190 | CTAS CREATE TABLE AS SELECT | A snapshot table of every bike's record **(script)** | - | retired |
| Q1191 | DEF DEFAULT values | A table that fills in what you leave out **(script)** | - | retired |
| P446 | PY4 all positions of a value | Every time the bike stopped at Harbour | - | retired |
| P447 | PY4 nth occurrence | The second visit | - | retired |
| P448 | PY4 missing with order kept | The bikes that did not come back | - | retired |
| P449 | PY4 order of two values | Did it reach Harbour before Stadium? | - | retired |
| P450 | PY3 count words | How many words in the name | - | retired |
| P451 | PY3 initial and surname | A name shortened for a badge | - | retired |
| P452 | PY3 join with and | A list of names, with an 'and' | - | retired |
| P453 | PY3 first character test | Does the name start with a vowel? | - | retired |
| P454 | PY3 conditional upper | Shout it if it is urgent | - | retired |
| P455 | PY3 minutes label | Minutes as hours and minutes | - | retired |
| P456 | PY4 split into two lists | Short rides and long rides, sorted into two piles | - | retired |
| P457 | PY4 first and last with guard | Where the day began and ended | - | retired |
| P458 | PY4 round trip check | Was it a round trip? | - | retired |
| P459 | PY4 strip and upper each | Bike codes typed by hand, tidied | - | retired |
| P460 | PY4 keep within a range | Only the ids the fleet actually has | - | retired |
| Q1162 | DRK DENSE_RANK with ties | The busiest bikes, ties and all | - | retired |
| Q1163 | ROWV row-value keyset page | The next page of rides, keyset style | - | retired |
| Q1164 | SEMI EXISTS semi-join | Members who have tried a cargo bike | - | retired |
| Q1165 | CDV COUNT DISTINCT | Riders against rides at each station | - | retired |
| Q1166 | CTE2 one CTE used twice | Each month against the average month | - | retired |
| Q1167 | TTL TOTAL vs SUM | June's fares at every station, zero included | - | retired |
| Q1168 | JGO json_group_object | Each station's jobs, as one JSON object | - | retired |
| Q1169 | CONC printf and UPPER | Fleet labels for the cargo bikes | - | retired |
| Q1170 | GCD GROUP_CONCAT DISTINCT | What has gone wrong with each bike | - | retired |
| Q1171 | SOM start of month modifier | Joined in the last three days of a month | - | retired |
| Q1172 | RSH HH:MM text compare | The morning rush, zone by zone | - | retired |
| Q1173 | SPN MAX minus MIN per group | How long each rider has been riding | - | retired |
| Q1174 | WDEL WITH before DELETE | Refund the rides that never really happened **(script)** | - | retired |
| Q1175 | IGN INSERT OR IGNORE | New stations from a list, skipping the ones we have **(script)** | - | retired |
| Q1176 | ALT2 RENAME and DROP COLUMN | A column renamed and a column dropped **(script)** | - | retired |
| P431 | PY3 ceiling by floor division | Billed to the next half hour | - | retired |
| P432 | PY3 if/elif tiers | A fare in three tiers | - | retired |
| P433 | PY3 two-pass std dev | How much ride lengths vary | - | retired |
| P434 | PY3 fair split with remainder | A group fare split fairly | - | retired |
| P435 | PY3 unbroken run check | Are the ride ids unbroken? | - | retired |
| P436 | PY3 ordinal suffix | 1st, 2nd, 3rd, 11th | - | retired |
| P437 | PY3 slug | A station name as a web address | - | retired |
| P438 | PY3 validate a clock time | Is it a time of day? | - | retired |
| P439 | PY3 replace with computed string | A word blanked out | - | retired |
| P440 | PY3 common prefix by loop | Where two names stop agreeing | - | retired |
| P441 | PY3 nested comprehension flatten | Every stop on every route, in one list | - | retired |
| P442 | PY3 rotate by slices | The rota, rotated | - | retired |
| P443 | PY3 weighted average over zip | An average that counts the busy stations more | - | retired |
| P444 | PY3 moving average by windows | A smoothed line of daily rides | - | retired |
| P445 | PY3 set difference against range | The ride ids missing from the log | - | retired |
| Q1147 | TOT grand total by OVER () | Each zone's share of the rides | - | retired |
| Q1148 | BKT bucketing by integer division | Rides in kilometre bands | - | retired |
| Q1149 | NUL NULLIF in an aggregate | What a ride costs when it costs anything | - | retired |
| Q1150 | NEQ non-equi join | Rides taken while the bike was in the shop | - | retired |
| Q1151 | PAG LIMIT and OFFSET | The second page of members | - | retired |
| Q1152 | HAV HAVING vs nested aggregate | Stations busier than the average station | - | retired |
| Q1153 | SCL scalar MAX and MIN | Days each bike was there to be ridden | - | retired |
| Q1154 | WRD LENGTH and REPLACE | Words and letters in a station's name | - | retired |
| Q1155 | GLB GLOB character class | First names that start with a vowel | - | retired |
| Q1156 | YOY conditional sums by year | This year against last, month by month | - | retired |
| Q1157 | HOP LAG of another column | How often a bike is moved between rides | - | retired |
| Q1158 | DOW strftime %w | Members who joined at the weekend | - | retired |
| Q1159 | UNQ partial unique index | One fare per ride, enforced **(script)** | - | retired |
| Q1160 | UPC UPDATE with CASE | More docks, more in the centre **(script)** | - | retired |
| Q1161 | SAV savepoints | An undo for one statement **(script)** | - | retired |
| P416 | PY3 transform with round | Metres into kilometres | - | retired |
| P417 | PY3 trimmed mean | The average with the extremes left out | - | retired |
| P418 | PY3 sorted slice sum | The three biggest fares added up | - | retired |
| P419 | PY3 max key count | The usual length of a ride | - | retired |
| P420 | PY3 median by hand | The middle ride | - | retired |
| P421 | PY3 mask with slice | A card number, hidden | - | retired |
| P422 | PY3 validate format | Is it a bike code? | - | retired |
| P423 | PY3 slice with marker | A name cut to fit | - | retired |
| P424 | PY3 conditional plural | One ride, two rides | - | retired |
| P425 | PY3 split and reorder | Surname first, turned round | - | retired |
| P426 | PY3 share of total list | Each zone's share, as percentages | - | retired |
| P427 | PY3 chunk and sum | Weekly totals from daily counts | - | retired |
| P428 | PY3 sorted key last word | Members in surname order | - | retired |
| P429 | PY3 max minus min guard | How far apart the fares are | - | retired |
| P430 | PY3 percentage change | Up or down on last year | - | retired |
| Q1132 | DIV relational division | Riders who know their whole zone | - | retired |
| Q1133 | CRS cross join grid | Every kind, every month, zeros included | - | retired |
| Q1134 | UNA UNION ALL | Each station's traffic, both ends counted | - | retired |
| Q1135 | MED median | The middle ride of each model | - | retired |
| Q1136 | CST integer division | Kilometres per ride, by zone | - | retired |
| Q1137 | VAL VALUES CTE | What distance pricing would have raised | - | retired |
| Q1138 | RNG RANGE frames | A week's worth of rides, by the clock | - | retired |
| Q1139 | SUB correlated subquery | How soon a mended bike goes out again | - | retired |
| Q1140 | LEAD LEAD | Days until the bike is back in the shop | - | retired |
| Q1141 | STR SUBSTR and INSTR | The first names the scheme is full of | - | retired |
| Q1142 | SLF self-join | Stations that opened together | - | retired |
| Q1143 | FST LEFT JOIN ON vs WHERE | The first month of membership | - | retired |
| Q1144 | UPF UPDATE FROM | Short rides go free for annual members **(script)** | - | retired |
| Q1145 | INS INSERT SELECT | A brake check for every cargo bike without a job **(script)** | - | retired |
| Q1146 | DDP DELETE through ROW_NUMBER | One open job per bike **(script)** | - | retired |
| P401 | PY5 filter by argument | The bikes of one model | - | retired |
| P402 | PY5 sum of a field | How far the fleet has gone | - | retired |
| P403 | PY5 None guard in a condition | How many bikes were in the fleet that day | - | retired |
| P404 | PY5 guarded division | Kilometres per ride | - | retired |
| P405 | PY5 all() | Has every bike been there? | - | retired |
| P406 | PY4 for set union | Every station anyone has reached | - | retired |
| P407 | PY4 for set intersection | The stations every bike has reached | - | retired |
| P408 | PY4 for count then min of max | The station most bikes have reached | - | retired |
| P409 | PY4 for date span with fallback | The bike that has served longest | - | retired |
| P410 | PY4 for count by derived key | How many bikes arrived each year | - | retired |
| P411 | PY5 accumulate two values | Bikes and kilometres per model | - | retired |
| P412 | PY5 sort by two keys and slice | The most-ridden bikes | - | retired |
| P413 | PY5 count and count-if per key | What share of each model has retired | - | retired |
| P414 | PY5 bucket then count | Rides in bands of a hundred | - | retired |
| P415 | PY5 aggregate then argmax | The model that goes furthest per bike | - | retired |
| Q1117 | GAP gaps and islands | Each bike's longest run of days in use | - | retired |
| Q1118 | W1 window frames | A week's average, rolling | - | retired |
| Q1119 | W1 window frames | The first and last ride of every month | - | retired |
| Q1120 | G1 GROUP_CONCAT | The stations of each zone, in one cell | - | retired |
| Q1121 | N1 NULLs | Where the members live, with a fallback | - | retired |
| Q1122 | FMT formatting | Fares by plan, in dollars | - | retired |
| Q1123 | FIL FILTER clause | How casual each station is | - | retired |
| Q1124 | N1 NULLs and NOT IN | Members never named on a payment | - | retired |
| Q1125 | DST distributions | What it takes to be a top-ten-per-cent rider | - | retired |
| Q1126 | WIN named windows | The cargo bikes, in order of arrival | - | retired |
| Q1127 | D2 date modifiers | Weeks that start on Monday | - | retired |
| Q1128 | D2 dates & NULL | How old the fleet is | - | retired |
| Q1129 | GEN generated columns | A minutes column that computes itself **(script)** | - | retired |
| Q1130 | DDL constraints | A table that turns bad rows away **(script)** | - | retired |
| Q1131 | TMP temp tables | Close the books on the retired bikes **(script)** | - | retired |
| P386 | PY3 translate | str.translate(): strip the punctuation | - | retired |
| P387 | PY3 deque maxlen | deque(maxlen=3): only the last three | - | retired |
| P388 | PY3 timedelta | timedelta(): the next payment date | - | retired |
| P389 | PY3 sorted tuple key | sorted() with two keys: dearest first, then by id | - | retired |
| P390 | PY3 isdigit | str.isdigit(): is it a bike number? | - | retired |
| P391 | PY4 for vowels | How many vowels in a station name | - | retired |
| P392 | PY4 for interleave | Starts and ends, interleaved | - | retired |
| P393 | PY4 for running total | The balance after each payment | - | retired |
| P394 | PY4 for ties at top | How many share the longest ride | - | retired |
| P395 | PY4 program bar chart | A bar chart of the week | - | retired |
| P396 | PY5 sum by key | What came in by card and by app | - | retired |
| P397 | PY5 count None | How many were subscriptions | - | retired |
| P398 | PY5 argmax | The biggest payment | - | retired |
| P399 | PY5 distinct sorted | The members who have been billed | - | retired |
| P400 | PY5 share | What share of payments came by app | - | retired |
| Q1102 | D1 dates & times | How fast each model goes | - | retired |
| Q1103 | W1 window frames | The longest ride out of each station | - | retired |
| Q1104 | S1 set operations | Electric bikes that have never needed a battery | - | retired |
| Q1105 | SPN date spine | Old Mill, month by month, to the end | - | retired |
| Q1106 | D1 dates & times | Month on month | - | retired |
| Q1107 | C7 CASE | The week, day by day | - | retired |
| Q1108 | E1 EXISTS | Riders who never start from home | - | retired |
| Q1109 | C7 CASE | Members by age, and how much they ride | - | retired |
| Q1110 | JSN JSON functions | Each member's last three rides, as JSON | - | retired |
| Q1111 | A3 WHERE vs HAVING | Pay-as-you-go months that cost more than a subscription | - | retired |
| Q1112 | C3 PARTITION BY | Card or app, zone by zone | - | retired |
| Q1113 | X7 anti-join shape | Paying for nothing | - | retired |
| Q1114 | TRG triggers | A bike out on a ride cannot be retired **(script)** | - | retired |
| Q1115 | ALT ALTER TABLE | A ride count on every bike **(script)** | - | retired |
| Q1116 | UPS upsert | Retire one bike and add another, in one statement **(script)** | - | retired |
| P371 | PY3 divmod | divmod(): minutes into hours and minutes | - | retired |
| P372 | PY3 defaultdict | defaultdict(list): rides grouped by station | - | retired |
| P373 | PY3 date weekday | date.fromisoformat(): is it a weekend? | - | retired |
| P374 | PY3 product | itertools.product(): every route | - | retired |
| P375 | PY3 zip_longest | zip_longest(): two columns of unequal length | - | retired |
| P376 | PY4 for running max | The record so far | - | retired |
| P377 | PY4 for adjacent dedupe | Collapse the repeated stops | - | retired |
| P378 | PY4 for count changes | How many times the bike changed station | - | retired |
| P379 | PY4 for second largest | The second-longest ride | - | retired |
| P380 | PY4 while halving | How many charges until the battery is below the limit | - | retired |
| P381 | PY5 sum by key | What each kind of repair has cost | - | retired |
| P382 | PY5 filter False sorted | The jobs still open | - | retired |
| P383 | PY5 count by key filter | Bikes that have been in more than once | - | retired |
| P384 | PY5 argmax dict | The dearest kind of repair | - | retired |
| P385 | PY5 share | What share of jobs are fixed | - | retired |
| Q1087 | BARE SQLite bare columns | The biggest station in each zone | - | retired |
| Q1088 | W2 window ranking | Rides per dock, ranked | - | retired |
| Q1089 | S1 set operations | Bikes casual riders have used that also need fixing | - | retired |
| Q1090 | W2 window ranking | Riders in quartiles, and what they pay | - | retired |
| Q1091 | C7 CASE | Plans by home zone, as a pivot | - | retired |
| Q1092 | STR string aggregation | Surnames shared within a plan | - | retired |
| Q1093 | X5 covering indexes | Bike 7's rides, through the index | - | retired |
| Q1094 | D1 dates & times | The bikes that have sat longest | - | retired |
| Q1095 | W2 window ranking | Each bike's busiest month | - | retired |
| Q1096 | W1 window frames | Rides by hour, and the share of the day so far | - | retired |
| Q1097 | C7 CASE | Weekday or weekend, member or casual | - | retired |
| Q1098 | W3 window vs GROUP BY | The longest quiet spell at each station | - | retired |
| Q1099 | TRG triggers | Price the ride when it ends **(script)** | - | retired |
| Q1100 | DML update & delete | Clear the stale repair reports **(script)** | - | retired |
| Q1101 | DDL constraints | A league table of stations **(script)** | - | retired |
| P356 | PY3 combinations | itertools.combinations(): every pair of stations | - | retired |
| P357 | PY3 zip star | zip(*rows): rows into columns | - | retired |
| P358 | PY3 bisect | bisect.bisect_left(): how many are below | - | retired |
| P359 | PY3 sum start | sum(values, start): a total with an opening balance | - | retired |
| P360 | PY3 sort reverse | sort(reverse=True): biggest first, in place | - | retired |
| P361 | PY4 for count in tuple | How many rides were at the weekend | - | retired |
| P362 | PY4 for first repeat | The first station reached twice | - | retired |
| P363 | PY4 for transform int | Fares after a discount | - | retired |
| P364 | PY4 for rising run | The longest run of ever-longer rides | - | retired |
| P365 | PY4 while digits product | The digits of a bike number, multiplied | - | retired |
| P366 | PY5 count None | How many rides were casual | - | retired |
| P367 | PY5 sum by key | What each member paid in all | - | retired |
| P368 | PY5 argmax | The longest ride's id | - | retired |
| P369 | PY5 filter distinct sorted | The members who have ridden for free | - | retired |
| P370 | PY5 average filtered | How long members ride, on average | - | retired |
| Q1072 | W2 window ranking | The ten busiest routes | - | retired |
| Q1073 | C2 grain | Where the bikes pile up | - | retired |
| Q1074 | JSN JSON functions | Zone to zone, as JSON | - | retired |
| Q1075 | N1 NULLs | How much of each month is casual | - | retired |
| Q1076 | C7 CASE | What a casual ride costs, by length | - | retired |
| Q1077 | A3 WHERE vs HAVING | The members who ride for free | - | retired |
| Q1078 | J2 outer joins | Rides per bike, by model | - | retired |
| Q1079 | E1 EXISTS | Jobs still open, and bikes that went out anyway | - | retired |
| Q1080 | C2 grain | Maintenance cost per thousand rides | - | retired |
| Q1081 | R1 recursive CTE | Monthly members who have missed a payment | - | retired |
| Q1082 | W1 window frames | Revenue by month, fares against subscriptions | - | retired |
| Q1083 | J2 outer joins | Who pays by app | - | retired |
| Q1084 | TRG triggers | One rider per bike **(script)** | - | retired |
| Q1085 | DML update & delete | Close the rides still out at the end of the data **(script)** | - | retired |
| Q1086 | VIEW views | Minutes per ride, then minutes per member **(script)** | - | retired |
| P341 | PY4 for count over | Rides longer than the free half hour | - | retired |
| P342 | PY4 for sum | The fares added up | - | retired |
| P343 | PY4 for seen count | How many different stations were visited | - | retired |
| P344 | PY4 for neighbours same | Rides that ended where the last one did | - | retired |
| P345 | PY4 for first index | The first free ride | - | retired |
| P346 | PY4 for max by hand | The longest ride, by hand | - | retired |
| P347 | PY4 for any match | Did any ride end where it started? | - | retired |
| P348 | PY4 for last match | The last station a bike reached | - | retired |
| P349 | PY4 for cap values | Fares capped at a maximum | - | retired |
| P350 | PY4 for format strings | Ride lengths as labels | - | retired |
| P351 | PY4 for if else build | Short or long, ride by ride | - | retired |
| P352 | PY4 for digits only | Just the digits of a station code | - | retired |
| P353 | PY4 for longest run | The longest run of free rides | - | retired |
| P354 | PY4 for min gap | The shortest wait between rides | - | retired |
| P355 | PY4 for budget break | How many rides a balance pays for | - | retired |
| Q1057 | W2 window ranking | Which genres get renewed | - | retired |
| Q1058 | N1 NULLs | Does renewing help? | - | retired |
| Q1059 | A3 WHERE vs HAVING | The keenest renewers | - | retired |
| Q1060 | BARE SQLite bare columns | The longest book in each genre | - | retired |
| Q1061 | W1 window frames | The catalogue by decade of publication | - | retired |
| Q1062 | JSN JSON functions | Authors with more than one cookbook | - | retired |
| Q1063 | W2 window ranking | Where each person stands in their role | - | retired |
| Q1064 | C7 CASE | Pay by length of service | - | retired |
| Q1065 | C2 grain | Wage bill per copy, where it runs high | - | retired |
| Q1066 | S1 set operations | Monday 2 March 2026, in four numbers | - | retired |
| Q1067 | D1 dates & times | When members place holds | - | retired |
| Q1068 | J2 outer joins | Monday's returns, and what they cost | - | retired |
| Q1069 | TRG triggers | A renewal moves the due date by exactly a fortnight **(script)** | - | retired |
| Q1070 | DML update & delete | Bring the underpaid librarians up to their branch's average **(script)** | - | retired |
| Q1071 | DDL tables & columns | A table of late returns, indexed **(script)** | - | retired |
| P326 | PY4 for count isupper | How many capital letters | - | retired |
| P327 | PY4 for range odd sum | The sum of the odd numbers below n | - | retired |
| P328 | PY4 for count true | How many are True | - | retired |
| P329 | PY4 for contains count | Words that contain a letter | - | retired |
| P330 | PY4 for index of max | Where the largest value is | - | retired |
| P331 | PY4 for any check | Is any of them negative? | - | retired |
| P332 | PY4 for last match | The last word longer than n | - | retired |
| P333 | PY4 for closest | The value nearest a target | - | retired |
| P334 | PY4 for squares list | The first n squares | - | retired |
| P335 | PY4 for build initials | Initials, built up by loop | - | retired |
| P336 | PY4 for repeat each | Each item twice | - | retired |
| P337 | PY4 while step down | Counting down in steps | - | retired |
| P338 | PY4 for max gap | The biggest jump between neighbours | - | retired |
| P339 | PY4 for digits in text | The digits in a string, added up | - | retired |
| P340 | PY4 for running check | Does the balance ever go below zero? | - | retired |
| Q1042 | W3 window vs GROUP BY | The late rate, month by month | - | retired |
| Q1043 | W2 window ranking | The ten worst offenders | - | retired |
| Q1044 | C7 CASE | What a late return costs, by how late | - | retired |
| Q1045 | C2 grain | Loans per copy, and who works their stock hardest | - | retired |
| Q1046 | E1 EXISTS | Readers two branches share | - | retired |
| Q1047 | C7 CASE | Each branch's staff, wage bill and manager | - | retired |
| Q1048 | A2 COUNT and AVG | The longest writing careers | - | retired |
| Q1049 | R1 recursive CTE | The commonest words in the titles | - | retired |
| Q1050 | STR string functions | An author who starts titles the same way | - | retired |
| Q1051 | W1 window frames | Each year's cohort, and how many of them borrow | - | retired |
| Q1052 | J2 outer joins | Northgate's members: active, cooling or dormant | - | retired |
| Q1053 | W1 window frames | Membership growth, branch by branch | - | retired |
| Q1054 | TRG triggers | No fine on a loan that is still out **(script)** | - | retired |
| Q1055 | DML update & delete | No queue longer than three **(script)** | - | retired |
| Q1056 | VIEW views | A quick way to sign someone up **(script)** | - | retired |
| P311 | PY4 for count char | How many spaces | - | retired |
| P312 | PY4 for sum if positive | The sum of the positive values | - | retired |
| P313 | PY4 for count range | Values inside a range | - | retired |
| P314 | PY4 for endswith count | Words that end a certain way | - | retired |
| P315 | PY4 for max len | The length of the longest word | - | retired |
| P316 | PY4 for first index over | Where the first value over the limit is | - | retired |
| P317 | PY4 for sorted check | Is the list in order? | - | retired |
| P318 | PY4 for min by hand | The smallest value, by hand | - | retired |
| P319 | PY4 for reverse string | A string reversed, by loop | - | retired |
| P320 | PY4 for even positions | The items at even positions | - | retired |
| P321 | PY4 for triangle numbers | The first n triangle numbers | - | retired |
| P322 | PY4 for strip digits | A string without its digits | - | retired |
| P323 | PY4 for distinct count | How many different values, by loop | - | retired |
| P324 | PY4 for sum within limit | Add up while it still fits | - | retired |
| P325 | PY4 for power by loop | A power, by repeated multiplication | - | retired |
| Q1027 | W2 window ranking | The queue for book 587, with the wait so far | - | retired |
| Q1028 | E1 EXISTS | Long queues, and whether a copy is free | - | retired |
| Q1029 | D1 dates & times | How long holds took, by the month they were placed | - | retired |
| Q1030 | W1 window frames | The five biggest debtors and their share of the debt | - | retired |
| Q1031 | C7 CASE | How quickly fines get paid | - | retired |
| Q1032 | A3 WHERE vs HAVING | Members who owe more than they have ever paid | - | retired |
| Q1033 | INT intervals | Children's books available at each branch | - | retired |
| Q1034 | BARE SQLite bare columns | Books held at one branch only | - | retired |
| Q1035 | JSN JSON functions | Each branch's condition mix, as JSON percentages | - | retired |
| Q1036 | W2 window ranking | Each Old Town regular's favourite genre | - | retired |
| Q1037 | A3 WHERE vs HAVING | Readers of every genre | - | retired |
| Q1038 | J2 outer joins | Loans per member, by age band | - | retired |
| Q1039 | TRG triggers | A returned copy goes to the front of the queue **(script)** | - | retired |
| Q1040 | DML update & delete | A cap on old members' unpaid fines **(script)** | - | retired |
| Q1041 | DML update & delete | Order a copy for every hopeless queue **(script)** | - | retired |
| P296 | PY4 for count if | How many are negative | - | retired |
| P297 | PY4 for sum if | The sum of the even numbers | - | retired |
| P298 | PY4 for count until | How many come before the stop value | - | retired |
| P299 | PY4 for startswith count | Words that start with a letter | - | retired |
| P300 | PY4 for max no builtin | The largest value, by hand | - | retired |
| P301 | PY4 for all check | Are they all positive? | - | retired |
| P302 | PY4 for first match len | The first long word | - | retired |
| P303 | PY4 for last index | Where a value LAST appears | - | retired |
| P304 | PY4 for build doubled | Every value doubled | - | retired |
| P305 | PY4 for build lengths | The length of each word | - | retired |
| P306 | PY4 for running product | A running product | - | retired |
| P307 | PY4 for build if | The squares of the odd values | - | retired |
| P308 | PY4 while halving | How many times it halves | - | retired |
| P309 | PY4 for alternating sum | Add, subtract, add, subtract | - | retired |
| P310 | PY4 fizzbuzz program | FizzBuzz, 1 to 30 | - | retired |
| Q1012 | INT intervals | Open loans: overdue or not yet due, per branch | - | retired |
| Q1013 | C7 CASE | How long loans last | - | retired |
| Q1014 | BARE SQLite bare columns | Each branch's newest copy, and the month it came | - | retired |
| Q1015 | BARE SQLite bare columns | The last copy each branch withdrew, and the weekday | - | retired |
| Q1016 | W1 window frames | Each year's running total, as a JSON array | - | retired |
| Q1017 | W3 window vs GROUP BY | Two members' loan timelines, as JSON | - | retired |
| Q1018 | X5 query plans | Titles beginning 'The', through the index | - | retired |
| Q1019 | W2 window ranking | Badges for the ten keenest readers | - | retired |
| Q1020 | A3 WHERE vs HAVING | How many members clear each threshold | - | retired |
| Q1021 | A3 WHERE vs HAVING | Branches later than the service as a whole | - | retired |
| Q1022 | S1 set operations | The top decile with a clean slate | - | retired |
| Q1023 | W2 window ranking | The three most and the three least borrowed | - | retired |
| Q1024 | TRG triggers | Members need a surname **(script)** | - | retired |
| Q1025 | DDL tables & columns | Reader tiers **(script)** | - | retired |
| Q1026 | DML update & delete | Cancel the queues for two withdrawn titles **(script)** | - | retired |
| P281 | PY4 for count if | Words longer than a limit | - | retired |
| P282 | PY4 for neighbours differ | How often the value changes | - | retired |
| P283 | PY4 for divisors | How many numbers divide n | - | retired |
| P284 | PY4 for above mean | Values above the average | - | retired |
| P285 | PY4 for mirror compare | Is it a palindrome? By loop | - | retired |
| P286 | PY4 for first repeat | The first value that repeats | - | retired |
| P287 | PY4 for find index | Where a value first appears | - | retired |
| P288 | PY4 for running target | How many items until the total reaches a target | - | retired |
| P289 | PY4 while multiples | The multiples below a limit | - | retired |
| P290 | PY4 for build lines | A bar chart in stars | - | retired |
| P291 | PY4 for transform | Each word with a capital | - | retired |
| P292 | PY4 for running total list | A balance after each change | - | retired |
| P293 | PY4 for filter chars | A word without its vowels | - | retired |
| P294 | PY4 for longest run | The longest run of equal values | - | retired |
| P295 | PY4 for digits to number | Digits back into a number | - | retired |
| Q997 | W3 window vs GROUP BY | Each weekday's share of the loans | - | retired |
| Q998 | D1 dates & times | Quarter on quarter | - | retired |
| Q999 | C2 grain | Prolific authors: their titles and their copies | - | retired |
| Q1000 | JSN JSON functions | Each branch's stock as a JSON object | - | retired |
| Q1001 | E1 EXISTS | 'The' titles that Central does not hold | - | retired |
| Q1002 | STR string functions | Members who share a surname with their branch's staff | - | retired |
| Q1003 | X5 query plans | The first hundred loans, by their primary key | - | retired |
| Q1004 | R1 recursive CTE | Fines in bands of a hundred pence | - | retired |
| Q1005 | N1 NULLs | Members who have never paid a fine | - | retired |
| Q1006 | N1 NULLs | How long a hold takes, counting the ones still waiting | - | retired |
| Q1007 | S1 set operations | Sundays with loans but no holds | - | retired |
| Q1008 | S1 set operations | Days with both a fine and a fulfilment | - | retired |
| Q1009 | TRG triggers | Every new hold, logged as JSON **(script)** | - | retired |
| Q1010 | DML update & delete | Grace by how often a loan was renewed **(script)** | - | retired |
| Q1011 | VIEW views | A leaderboard as a view **(script)** | - | retired |
| P266 | PY4 for count if | Count the vowels | - | retired |
| P267 | PY4 for range sum | The sum of the squares up to n | - | retired |
| P268 | PY4 for pairs count | Neighbours that match | - | retired |
| P269 | PY4 for seen set | Is anything repeated? | - | retired |
| P270 | PY4 for first match | The first value over the limit | - | retired |
| P271 | PY4 for track index | Where the smallest value is | - | retired |
| P272 | PY4 for break sum | Add up until the first negative | - | retired |
| P273 | PY4 for running max | The highest so far, at every step | - | retired |
| P274 | PY4 while countdown | Counting down to one | - | retired |
| P275 | PY4 for build strings | A staircase of stars | - | retired |
| P276 | PY4 for if elif | Fizz and buzz, as a list | - | retired |
| P277 | PY4 for reverse build | The words in reverse order | - | retired |
| P278 | PY4 while digits | The digits of a number, added up | - | retired |
| P279 | PY4 for sum count guard | An average that copes with nothing | - | retired |
| P280 | PY4 while steps | Steps to reach one | - | retired |
| Q982 | X5 query plans | Due in May, found by the index | - | retired |
| Q983 | X5 query plans | Copy 1's loans, weekday or weekend, from the index alone | - | retired |
| Q984 | JSN JSON functions | The years each branch withdrew stock, as JSON | - | retired |
| Q985 | JSN JSON functions | Three dates to check, from a JSON list | - | retired |
| Q986 | BARE SQLite bare columns | The newest copy nobody has borrowed, per branch | - | retired |
| Q987 | BARE SQLite bare columns | Each member's oldest open hold at Northgate | - | retired |
| Q988 | S1 set operations | First words that fiction and poetry share | - | retired |
| Q989 | S1 set operations | Member surnames no staff member has | - | retired |
| Q990 | W1 window frames | Unpaid fines mounting up, month by month | - | retired |
| Q991 | W3 window vs GROUP BY | The gaps between one member's loans | - | retired |
| Q992 | R1 recursive CTE | A comma list turned into rows | - | retired |
| Q993 | R1 recursive CTE | Six quarters, labelled | - | retired |
| Q994 | TRG triggers | No renewal once a loan is overdue **(script)** | - | retired |
| Q995 | DML update & delete | Opening hours, with one branch different **(script)** | - | retired |
| Q996 | DML update & delete | One closed hold per member, the latest kept **(script)** | - | retired |
| P251 | PY3 startswith tuple | startswith(tuple): a Leeds or Bradford postcode? | - | retired |
| P252 | PY3 islower | islower(): no capitals anywhere | - | retired |
| P253 | PY3 chr | chr(): the character with a given code | - | retired |
| P254 | PY3 find start | find(sub, start): the second space | - | retired |
| P255 | PY3 math factorial | math.factorial(): n times everything below it | - | retired |
| P256 | PY3 math lcm | math.lcm(): the smallest shared multiple | - | retired |
| P257 | PY3 statistics fmean | statistics.fmean(): the mean, always a float | - | retired |
| P258 | PY3 math trunc | math.trunc(): drop the fraction, towards zero | - | retired |
| P259 | PY3 oct | oct(): a number in base eight | - | retired |
| P260 | PY3 pairwise | itertools.pairwise(): each item with the next | - | retired |
| P261 | PY3 heapq nsmallest | heapq.nsmallest(): the three lowest | - | retired |
| P262 | PY3 max default | max(default=): the largest, or None | - | retired |
| P263 | PY3 itertools chain | itertools.chain(): several lists as one | - | retired |
| P264 | PY3 dict popitem | popitem(): the last pair, taken out | - | retired |
| P265 | PY3 set superset | >= on sets: does the stock cover the order? | - | retired |
| Q967 | W2 window ranking | Each month's rank within its year | - | retired |
| Q968 | W2 window ranking | Borrowers in quartiles | - | retired |
| Q969 | W3 window vs GROUP BY | The biggest jump in a day | - | retired |
| Q970 | E1 EXISTS | Copies that have never gone out | - | retired |
| Q971 | C7 CASE | Debtor, borrower or lapsed | - | retired |
| Q972 | A3 WHERE vs HAVING | Spread out, but not at Central | - | retired |
| Q973 | INT intervals | Loans open at each month's end | - | retired |
| Q974 | R1 recursive CTE | Old Town's copies out, day by day | - | retired |
| Q975 | JSN JSON functions | Each genre's stock by condition, as JSON | - | retired |
| Q976 | JSN JSON functions | The three most borrowed titles per genre, as a list | - | retired |
| Q977 | STR string aggregation | The surnames at each branch, once each | - | retired |
| Q978 | STR string aggregation | Authors who share a surname | - | retired |
| Q979 | TRG triggers | One loan at a time per copy **(script)** | - | retired |
| Q980 | DML update & delete | Grace for the five most overdue **(script)** | - | retired |
| Q981 | VIEW views | A view you can write to **(script)** | - | retired |
| P236 | PY6 split join title | A name tidied up | - | retired |
| P237 | PY6 split comprehension join | Initials from a full name | - | retired |
| P238 | PY6 Counter most_common | The two commonest words | - | retired |
| P239 | PY6 format specs | A line of a price list | - | retired |
| P240 | PY6 lstrip float round | Pounds in text to pence | - | retired |
| P241 | PY6 sum len round | An average to one decimal | - | retired |
| P242 | PY6 fromisoformat strftime | What day of the week a date falls on | - | retired |
| P243 | PY6 date subtraction abs | Days between two dates, either way round | - | retired |
| P244 | PY6 min max key len | The shortest and the longest | - | retired |
| P245 | PY6 strip int set sorted | Ids typed by hand, cleaned up | - | retired |
| P246 | PY6 sorted lambda tuple key | Shortest first, then alphabetical | - | retired |
| P247 | PY6 fromkeys list | Duplicates dropped, order kept | - | retired |
| P248 | PY6 range step slice | A list cut into chunks | - | retired |
| P249 | PY6 keys union get comprehension | Two tallies added together | - | retired |
| P250 | PY6 set values comprehension sorted | Grouped by value | - | retired |
| Q952 | A3 WHERE vs HAVING | Big branches with a damage problem | - | retired |
| Q953 | A3 WHERE vs HAVING | Regulars who are never late | - | retired |
| Q954 | A3 WHERE vs HAVING | Long books from a long way back | - | retired |
| Q955 | S1 set operations | Copies per branch, with a total row | - | retired |
| Q956 | A2 COUNT and AVG | Readers of a title, not loans of it | - | retired |
| Q957 | STR string functions | A column of titles, padded to the right | - | retired |
| Q958 | STR string functions | Slugs for the poetry titles | - | retired |
| Q959 | STR string functions | After 'Poems for a' | - | retired |
| Q960 | C7 CASE | Loans per genre, one column a year | - | retired |
| Q961 | S1 set operations | Branch 4's holds, one row a status | - | retired |
| Q962 | BARE SQLite bare columns | Each Old Town member's latest loan | - | retired |
| Q963 | BARE SQLite bare columns | The longest-serving person at each branch | - | retired |
| Q964 | TRG triggers | A log of condition changes **(script)** | - | retired |
| Q965 | DML update & delete | Holds that can never be met where they stand **(script)** | - | retired |
| Q966 | DML update & delete | A copy for every title, and no more than that **(script)** | - | retired |
| P221 | PY3 sign spec | f'{n:+}': always show the sign | - | retired |
| P222 | PY3 lstrip chars | lstrip(chars): leading zeros off | - | retired |
| P223 | PY3 textwrap shorten | textwrap.shorten(): cut at a word, with a marker | - | retired |
| P224 | PY3 repr spec | f'{s!r}': the value as Python would write it | - | retired |
| P225 | PY3 math isqrt | math.isqrt(): the whole-number square root | - | retired |
| P226 | PY3 bit_length | bit_length(): how many binary digits | - | retired |
| P227 | PY3 math dist | math.dist(): distance between two points | - | retired |
| P228 | PY3 pow mod | pow(b, e, m): a power, reduced as it goes | - | retired |
| P229 | PY3 accumulate | itertools.accumulate(): running totals | - | retired |
| P230 | PY3 heapq nlargest | heapq.nlargest(): the top three | - | retired |
| P231 | PY3 itemgetter | itemgetter(): sort pairs by their second item | - | retired |
| P232 | PY3 Counter | Counter(): how many of each | - | retired |
| P233 | PY3 sorted key get | sorted(d, key=d.get): keys in order of their values | - | retired |
| P234 | PY3 next iter | next(iter(d)): the first key | - | retired |
| P235 | PY3 sum values | sum(d.values()): the total of a tally | - | retired |
| Q937 | CTE common table expressions | Above the average for their own branch | - | retired |
| Q938 | CTE common table expressions | The busiest day of each month | - | retired |
| Q939 | CTE common table expressions | Each month's share of its year | - | retired |
| Q940 | X1 subqueries/EXISTS | Members who have ever been fined | - | retired |
| Q941 | N1 NULLs | Days with loans but no hold fulfilled | - | retired |
| Q942 | E1 EXISTS | A hold at their own branch | - | retired |
| Q943 | FMT formatting | Membership codes | - | retired |
| Q944 | FMT formatting | What the biggest debtors owe, in pounds | - | retired |
| Q945 | FMT formatting | Opening dates, written the British way | - | retired |
| Q946 | NUM numeric functions | Average pages per genre, to the nearest page | - | retired |
| Q947 | NUM numeric functions | How far each branch is from the average stock | - | retired |
| Q948 | NUM numeric functions | Pounds and pence, split | - | retired |
| Q949 | TRG triggers | Open holds cannot be deleted **(script)** | - | retired |
| Q950 | VIEW views | A view on a view **(script)** | - | retired |
| Q951 | DML update & delete | Old Town gets a manager **(script)** | - | retired |
| P206 | PY3 rpartition | rpartition(): split at the LAST dot | - | retired |
| P207 | PY3 rjust | rjust(): numbers lined up on the right | - | retired |
| P208 | PY3 rsplit | rsplit(maxsplit=1): everything but the last word | - | retired |
| P209 | PY3 isascii | isascii(): plain characters only | - | retired |
| P210 | PY3 math hypot | math.hypot(): straight-line distance | - | retired |
| P211 | PY3 math comb | math.comb(): ways to choose | - | retired |
| P212 | PY3 statistics mode | statistics.mode(): the commonest value | - | retired |
| P213 | PY3 hex | hex(): a number in base sixteen | - | retired |
| P214 | PY3 del | del: remove the item at a position | - | retired |
| P215 | PY3 list repeat | [x] * n: a list of n copies | - | retired |
| P216 | PY3 filter None | filter(None, ...): drop everything falsy | - | retired |
| P217 | PY3 tuple | tuple(): a list made unchangeable | - | retired |
| P218 | PY3 set add | add(): one more member of a set | - | retired |
| P219 | PY3 isdisjoint | isdisjoint(): nothing in common? | - | retired |
| P220 | PY3 dict pairs | dict(pairs): a dictionary from (key, value) tuples | - | retired |
| Q922 | JSN JSON functions | Each branch's staff, as a JSON list | - | retired |
| Q923 | JSN JSON functions | A list of books, from JSON to rows | - | retired |
| Q924 | JSN JSON functions | A card for each manager | - | retired |
| Q925 | LIK LIKE and GLOB | Titles that begin with a vowel | - | retired |
| Q926 | LIK LIKE and GLOB | The LS1x districts | - | retired |
| Q927 | D2 date modifiers | Fines from the last ninety days | - | retired |
| Q928 | D2 date modifiers | Weeks ending on a Sunday | - | retired |
| Q929 | D2 date modifiers | Members by decade of age | - | retired |
| Q930 | X5 query plans | Let the index find the member | - | retired |
| Q931 | X5 query plans | A title lookup that ignores case, through the index | - | retired |
| Q932 | W3 window vs GROUP BY | Genres busier than the average genre | - | retired |
| Q933 | W3 window vs GROUP BY | A genre that is a fifth of its branch | - | retired |
| Q934 | DML update & delete | A week's grace at Old Town **(script)** | - | retired |
| Q935 | DML update & delete | One hold per member per book, the earliest kept **(script)** | - | retired |
| Q936 | DDL tables & columns | A column that computes itself **(script)** | - | retired |
| P191 | PY3 center fill | center(width, '*'): a label in the middle | - | retired |
| P192 | PY3 isupper | isupper(): is it all capitals? | - | retired |
| P193 | PY3 str format | format(): slots filled in order | - | retired |
| P194 | PY3 ord | ord(): a character's code | - | retired |
| P195 | PY3 is None | is None: missing, not merely empty | - | retired |
| P196 | PY3 math isclose | math.isclose(): equal enough | - | retired |
| P197 | PY3 is_integer | is_integer(): a float with nothing after the point | - | retired |
| P198 | PY3 math prod | math.prod(): multiply them all | - | retired |
| P199 | PY3 min key abs | min(key=abs): nearest to zero | - | retired |
| P200 | PY3 list sort | sort(): in place, returning None | - | retired |
| P201 | PY3 extend | extend(): one list onto the end of another | - | retired |
| P202 | PY3 map | map(): the same function over every item | - | retired |
| P203 | PY3 set discard | discard(): remove if present | - | retired |
| P204 | PY3 set symmetric | ^ on sets: in one but not both | - | retired |
| P205 | PY3 dict union | | on dicts: merged, the right one winning | - | retired |
| Q907 | W2 window ranking | Each branch's three keenest borrowers | - | retired |
| Q908 | STR string functions | Titles by their first word | - | retired |
| Q909 | INT intervals | Holds fulfilled within the week | - | retired |
| Q910 | C7 CASE | Renewed once, twice, or not at all | - | retired |
| Q911 | R1 recursive CTE | Branches opened, decade by decade | - | retired |
| Q912 | S1 set operations | At Central but not at Old Town | - | retired |
| Q913 | X1 subqueries/EXISTS | Late starters | - | retired |
| Q914 | D1 dates & times | Loans by quarter | - | retired |
| Q915 | X1 subqueries/EXISTS | Paid against the role's average | - | retired |
| Q916 | E1 EXISTS | Waiting while a copy sits on a shelf | - | retired |
| Q917 | C2 grain | Books and copies, per author | - | retired |
| Q918 | TRG triggers | Three open holds at most **(script)** | - | retired |
| Q919 | DML update & delete | A pay rise by role **(script)** | - | retired |
| Q920 | DDL tables & columns | Archive the closed holds **(script)** | - | retired |
| Q921 | VIEW views | The queue, as a view **(script)** | - | retired |
| P176 | PY3 strip chars | strip(chars): quotes off both ends | - | retired |
| P177 | PY3 istitle | istitle(): is every word capitalised? | - | retired |
| P178 | PY3 replace count | replace(old, new, 1): only the first one | - | retired |
| P179 | PY3 removesuffix | removesuffix(): the extension off the end | - | retired |
| P180 | PY3 isspace | isspace(): nothing but whitespace | - | retired |
| P181 | PY3 int base | int(s, 2): a binary string to a number | - | retired |
| P182 | PY3 format binary | format(n, 'b'): a number as binary digits | - | retired |
| P183 | PY3 math gcd | math.gcd(): the greatest common divisor | - | retired |
| P184 | PY3 percent spec | f'{x:.1%}': a fraction as a percentage | - | retired |
| P185 | PY3 sorted key lower | sorted(key=str.lower): alphabetical, not ASCII | - | retired |
| P186 | PY3 list count | list.count(): how many times | - | retired |
| P187 | PY3 range step | range(start, stop, step): the even numbers | - | retired |
| P188 | PY3 set subset | <= on sets: is everything wanted available? | - | retired |
| P189 | PY3 dict setdefault | setdefault(): a list for each key, made on demand | - | retired |
| P190 | PY3 in dict | in on a dict: is the key there? | - | retired |
| Q892 | D1 dates & times | Loans by day of the week | - | retired |
| Q893 | S1 set operations | Fined and waiting | - | retired |
| Q894 | C2 grain | Staff and copies, per branch | - | retired |
| Q895 | C7 CASE | Fines in bands | - | retired |
| Q896 | W2 window ranking | The runner-up in each genre | - | retired |
| Q897 | W3 window vs GROUP BY | How long copy 1 sat on the shelf | - | retired |
| Q898 | R1 recursive CTE | Twelve weeks of loans | - | retired |
| Q899 | E1 EXISTS | Stocked at every branch | - | retired |
| Q900 | STR string functions | Words per title | - | retired |
| Q901 | STR string functions | Staff initials | - | retired |
| Q902 | INT intervals | Two books out at once | - | retired |
| Q903 | N1 NULLs | Holds, three ways, per branch | - | retired |
| Q904 | TRG triggers | A fine the moment a book comes back late **(script)** | - | retired |
| Q905 | DML update & delete | Well-thumbed copies **(script)** | - | retired |
| Q906 | VIEW views | What each member owes **(script)** | - | retired |
| P161 | PY3 endswith tuple | endswith(tuple): is it an image file? | - | retired |
| P162 | PY3 round negative | round(n, -2): to the nearest hundred | - | retired |
| P163 | PY3 split maxsplit | split(maxsplit=1): the first word and the rest | - | retired |
| P164 | PY3 enumerate start | enumerate(start=1): numbering from one | - | retired |
| P165 | PY3 ljust fill | ljust(width, '.'): a dotted leader | - | retired |
| P166 | PY4 loop max | The longest word, by a loop | - | retired |
| P167 | PY4 if cap | A late fee with a cap | - | retired |
| P168 | PY4 loop count if | Overdue dates, counted | - | retired |
| P169 | PY4 loop find index | Where the first negative is | - | retired |
| P170 | PY4 while | Squares below a limit | - | retired |
| P171 | PY5 filter None | Loans still out | - | retired |
| P172 | PY5 sum by key | Unpaid fines, per member | - | retired |
| P173 | PY5 argmax count | The branch with the most copies | - | retired |
| P174 | PY5 count with None | Late returns, counted | - | retired |
| P175 | PY5 having | Members with enough holds | - | retired |
| Q877 | X1 subqueries/EXISTS | Each branch's share of the stock | - | retired |
| Q878 | X1 subqueries/EXISTS | Above the average borrower | - | retired |
| Q879 | STR string aggregation | An author's titles on one line | - | retired |
| Q880 | A2 COUNT and AVG | Loans and readers, per genre | - | retired |
| Q881 | J2 outer joins | Every member of Old Town, borrowing or not | - | retired |
| Q882 | J2 outer joins | Authors with nothing in the catalogue | - | retired |
| Q883 | N1 NULLs | Everyone outside LS1 | - | retired |
| Q884 | W1 window frames | Fines issued in 2026, running total | - | retired |
| Q885 | W1 window frames | Loans month on month | - | retired |
| Q886 | W1 window frames | A three-month moving average | - | retired |
| Q887 | O1 ordering & limits | The third page of members | - | retired |
| Q888 | O1 ordering & limits | The ten most overdue loans | - | retired |
| Q889 | DDL constraints | A room-booking table that checks itself **(script)** | - | retired |
| Q890 | DDL constraints | One open hold per member per book **(script)** | - | retired |
| Q891 | DML upsert | Add or update a branch in one statement **(script)** | - | retired |
| P146 | PY3 rstrip chars | rstrip(chars): trailing punctuation off | - | retired |
| P147 | PY3 swapcase | swapcase(): upper for lower and back | - | retired |
| P148 | PY3 removeprefix | removeprefix(): a title off the front | - | retired |
| P149 | PY3 rfind | rfind(): the last space | - | retired |
| P150 | PY3 casefold | casefold(): the same name, whatever the case | - | retired |
| P151 | PY3 math sqrt | math.sqrt(): the diagonal of a rectangle | - | retired |
| P152 | PY3 math floor | math.floor(): rounding down, below zero too | - | retired |
| P153 | PY3 format comma | f'{n:,}': thousands separators | - | retired |
| P154 | PY3 statistics median | statistics.median(): the middle value | - | retired |
| P155 | PY3 set intersection | &: what two lists have in common | - | retired |
| P156 | PY3 set difference | -: what is wanted but not held | - | retired |
| P157 | PY3 reversed | reversed(): a reversed copy | - | retired |
| P158 | PY3 sorted set | sorted(set()): the distinct values, in order | - | retired |
| P159 | PY3 dict pop default | dict.pop(key, default): take a value out | - | retired |
| P160 | PY3 dict fromkeys | dict.fromkeys(): every key starting at zero | - | retired |
| Q862 | S1 set operations | Borrowers who never queue | - | retired |
| Q863 | S1 set operations | One member's history, in one list | - | retired |
| Q864 | C7 CASE | Condition of the stock, one row a branch | - | retired |
| Q865 | C7 CASE | How loans ended | - | retired |
| Q866 | J1 self-joins | Colleagues in the same role | - | retired |
| Q867 | E1 EXISTS | Stocked but never borrowed | - | retired |
| Q868 | E1 EXISTS | In debt and still holding a book | - | retired |
| Q869 | R1 recursive CTE | Every day of March, holds or not | - | retired |
| Q870 | R1 recursive CTE | Paying it off in instalments | - | retired |
| Q871 | STR string functions | Surnames of the staff | - | retired |
| Q872 | N1 NULLs | Where branch 4's members live | - | retired |
| Q873 | N1 NULLs | Days late on average, on time counting as zero | - | retired |
| Q874 | DDL tables & columns | A stock table from a query **(script)** | - | retired |
| Q875 | DML update & delete | Clear out the old paid fines **(script)** | - | retired |
| Q876 | DDL tables & columns | A status column for members **(script)** | - | retired |
| P131 | PY3 capitalize | capitalize(): one capital at the front | - | retired |
| P132 | PY3 zfill | zfill(): padding a number with zeros | - | retired |
| P133 | PY3 isalpha | isalpha(): letters and nothing else | - | retired |
| P134 | PY3 partition | partition(): split at the first sign | - | retired |
| P135 | PY3 splitlines | splitlines(): how many lines | - | retired |
| P136 | PY3 power | **: raising to a power | - | retired |
| P137 | PY3 min default | min(default=): the smallest, or None | - | retired |
| P138 | PY3 isinstance | isinstance(): is it a number? | - | retired |
| P139 | PY3 math ceil | math.ceil(): rounding up | - | retired |
| P140 | PY3 any | any(): is at least one true? | - | retired |
| P141 | PY3 all | all(): are they all true? | - | retired |
| P142 | PY3 len set | len(set()): how many different values | - | retired |
| P143 | PY3 slice step | [::2]: every other item | - | retired |
| P144 | PY3 dict update | dict.update(): one dictionary over another | - | retired |
| P145 | PY3 dict comprehension | {k: v for ...}: a dictionary turned inside out | - | retired |
| Q847 | A2 COUNT and AVG | Copies per title, by genre | - | retired |
| Q848 | A3 WHERE vs HAVING | Heavy borrowers, often late | - | retired |
| Q849 | STR string functions | Titles that begin with The | - | retired |
| Q850 | SEQ sequences | The queue for book 587 | - | retired |
| Q851 | D1 dates & times | Late returns by month | - | retired |
| Q852 | D2 date modifiers | Overdue at the end of the data | - | retired |
| Q853 | INT intervals | On the shelf in mid-June | - | retired |
| Q854 | INT intervals | How long a hold waits | - | retired |
| Q855 | C2 grain | Copies and holds, per genre | - | retired |
| Q856 | J2 outer joins | Borrowed away from home | - | retired |
| Q857 | W2 window ranking | The most borrowed title in each genre | - | retired |
| Q858 | W3 window vs GROUP BY | Each branch's genre mix | - | retired |
| Q859 | TRG triggers | No new loans while fines are owed **(script)** | - | retired |
| Q860 | DML update & delete | Write off the small change **(script)** | - | retired |
| Q861 | VIEW views | What is actually on the shelf **(script)** | - | retired |
| P116 | PY3 round | round(): to the nearest whole number | - | retired |
| P117 | PY3 abs | abs(): how far apart | - | retired |
| P118 | PY3 percent | round(x, 1): a percentage to one decimal | - | retired |
| P119 | PY3 min max | min() and max(): keep a value in range | - | retired |
| P120 | PY3 startswith | startswith(): does it begin with | - | retired |
| P121 | PY3 title | title(): a capital on each word | - | retired |
| P122 | PY3 count | count(): how many of one letter | - | retired |
| P123 | PY3 split last | split()[-1]: the last word | - | retired |
| P124 | PY3 min key | min(key=len): the shortest | - | retired |
| P125 | PY3 sorted key | sorted(key=len): shortest to longest | - | retired |
| P126 | PY3 index | index(): where in the list | - | retired |
| P127 | PY3 filter comprehension | [x for x in ... if ...]: everything but one value | - | retired |
| P128 | PY3 reverse slice | [::-1]: back to front | - | retired |
| P129 | PY3 in | in: is it there | - | retired |
| P130 | PY3 dict zip | dict(zip()): two lists into a dictionary | - | retired |
| Q832 | A2 COUNT and AVG | Temperatures taken | - | retired |
| Q833 | A3 WHERE vs HAVING | Well-typed postcodes | - | retired |
| Q834 | STR string functions | Short names | - | retired |
| Q835 | SEQ sequences | Longer the second time | - | retired |
| Q836 | D1 dates & times | Admissions by quarter | - | retired |
| Q837 | D2 date modifiers | Birthdays in the first week of July | - | retired |
| Q838 | INT intervals | Nights in hospital | - | retired |
| Q839 | INT intervals | Peak demand for each drug | - | retired |
| Q840 | C2 grain | Prescribed by their own consultant | - | retired |
| Q841 | E1 all-or-none | Only ever one ward | - | retired |
| Q842 | W2 window ranking | Each ward's busiest consultants | - | retired |
| Q843 | W3 window vs GROUP BY | Patient 86, ward by ward | - | retired |
| Q844 | DDL constraints | A column that must be a real date **(script)** | - | retired |
| Q845 | DML update & delete | Add only what is missing **(script)** | - | retired |
| Q846 | IDX expression index | Unique regardless of case **(script)** | - | retired |
| P101 | PY5 count by key | Admissions per ward | - | retired |
| P102 | PY5 filter None | Still in: the open admissions | - | retired |
| P103 | PY5 sum with filter | Total days on one ward | - | retired |
| P104 | PY5 max by field | The longest completed stay | - | retired |
| P105 | PY5 average | Average stay, rounded | - | retired |
| P106 | PY5 having | Patients admitted more than n times | - | retired |
| P107 | PY5 group to lists | Ids grouped by priority | - | retired |
| P108 | PY5 argmax | The busiest ward | - | retired |
| P109 | PY5 top n | The n longest stays | - | retired |
| P110 | PY5 ordered sequence | The route through the wards | - | retired |
| P111 | PY5 dict join | Admissions with the patient's name | - | retired |
| P112 | PY5 interval count | Who was on the ward on day d | - | retired |
| P113 | PY5 readmission | Readmitted within a window | - | retired |
| P114 | PY5 generic filter | WHERE column = value, for any column | - | retired |
| P115 | PY5 validation | Problems with a row | - | retired |
| Q817 | A2 COUNT and AVG | Pence per minute in theatre | - | retired |
| Q818 | A3 WHERE vs HAVING | Wards above the hospital's pulse | - | retired |
| Q819 | STR string functions | The commonest forenames | - | retired |
| Q820 | SEQ sequences | Readings on the rise | - | retired |
| Q821 | D2 date modifiers | Arrived at the weekend | - | retired |
| Q822 | D1 dates & times | Days and hours, separately | - | retired |
| Q823 | INT intervals | Theatre 3 standing empty | - | retired |
| Q824 | INT intervals | Two in the morning and two in the afternoon | - | retired |
| Q825 | J1 self-joins | Two theatres in one day | - | retired |
| Q826 | J2 outer joins | Theatre 6's tally, every type | - | retired |
| Q827 | W1 window frames | The reading before and the reading after | - | retired |
| Q828 | DST distributions | Where a stay sits on its ward | - | retired |
| Q829 | VIEW views | A ranking you can query **(script)** | - | retired |
| Q830 | DDL constraints | A code with a shape **(script)** | - | retired |
| Q831 | JSN JSON functions | Rows out of a JSON list **(script)** | - | retired |
| P086 | PY4 for+if count | for + if: count the ones over a limit | - | retired |
| P087 | PY4 for+return | for + return: the first one over | - | retired |
| P088 | PY4 filter list | for + append: keep the evens | - | retired |
| P089 | PY4 filter strings | for + if: drop the blank strings | - | retired |
| P090 | PY4 running total | for + accumulator: running totals | - | retired |
| P091 | PY4 if/elif in loop | for + if/elif: clamp every value | - | retired |
| P092 | PY4 while | while: count down to one | - | retired |
| P093 | PY4 while digits | while + // and %: add up the digits | - | retired |
| P094 | PY4 if/elif bands | if/elif/else: an age band | - | retired |
| P095 | PY4 two maxima | for + two variables: the second largest | - | retired |
| P096 | PY4 seen set | for + set: is anything repeated | - | retired |
| P097 | PY4 streak | for + reset: the longest streak | - | retired |
| P098 | PY4 dict filter | for + items(): keys whose value passes | - | retired |
| P099 | PY4 dict build | for + d[k] = v: invert a dictionary | - | retired |
| P100 | PY4 dict merge | for + get(): add two tallies together | - | retired |
| Q802 | A1 conditional aggregation | Days and nights, side by side | - | retired |
| Q803 | A3 WHERE vs HAVING | Heavy on the controlled drugs | - | retired |
| Q804 | STR string functions | Reference numbers, zero-padded | - | retired |
| Q805 | SEQ sequences | Which of three stays was the longest | - | retired |
| Q806 | D2 date modifiers | First and last day of the month | - | retired |
| Q807 | D1 dates & times | Readings round the clock | - | retired |
| Q808 | INT intervals | Two on the table at once | - | retired |
| Q809 | INT intervals | Forty days in hospital | - | retired |
| Q810 | C2 grain | Consultant and surgeon, a regular pair | - | retired |
| Q811 | E1 EXISTS | Neither cut nor dosed | - | retired |
| Q812 | W1 window frames | Behind the leader | - | retired |
| Q813 | W3 window vs GROUP BY | Running share of admissions | - | retired |
| Q814 | FK foreign keys | Load first, check afterwards **(script)** | - | retired |
| Q815 | JSN JSON functions | A route stored as JSON **(script)** | - | retired |
| Q816 | TRG triggers | Discharge closes the stay **(script)** | - | retired |
| P071 | PY3 return | return: sum() handed back | - | retired |
| P072 | PY3 modulo | %: is it even | - | retired |
| P073 | PY3 division | /: an average to two decimals | - | retired |
| P074 | PY3 upper | upper(): shouting | - | retired |
| P075 | PY3 strip | strip(): tidy input | - | retired |
| P076 | PY3 split | split(): text into words | - | retired |
| P077 | PY3 join | join(): words into text | - | retired |
| P078 | PY3 slice | [start:stop]: the first three | - | retired |
| P079 | PY3 max key | max(key=len): the longest | - | retired |
| P080 | PY3 count | count(): how many of one value | - | retired |
| P081 | PY3 negative index | [-1]: the last item | - | retired |
| P082 | PY3 comprehension | [... for ...]: a list from a list | - | retired |
| P083 | PY3 set | set(): the distinct values, sorted | - | retired |
| P084 | PY3 dict get | get(): a lookup with a fallback | - | retired |
| P085 | PY3 max key dict | max(key=d.get): the key with the biggest value | - | retired |
| Q787 | A2 COUNT and AVG | Milligrams a day, by form | - | retired |
| Q788 | A3 WHERE vs HAVING | Mostly emergencies | - | retired |
| Q789 | STR string functions | Surnames on the payroll | - | retired |
| Q790 | SEQ sequences | Back where they started | - | retired |
| Q791 | D1 dates & times | Crossing the month end | - | retired |
| Q792 | D2 date modifiers | Weeks that start on Monday | - | retired |
| Q793 | INT intervals | Each ward's peak in June | - | retired |
| Q794 | INT intervals | Twice at once | - | retired |
| Q795 | E2 correlated subqueries | Longer than the ward's usual | - | retired |
| Q796 | C2 grain | Three children of one admission | - | retired |
| Q797 | W1 window frames | A week's worth, smoothed | - | retired |
| Q798 | W2 window ranking | Second-longest stay on each ward | - | retired |
| Q799 | DDL constraints | Rename the key and the children follow **(script)** | - | retired |
| Q800 | JSN JSON functions | A column that must hold JSON **(script)** | - | retired |
| Q801 | VIEW views | Editing through a view **(script)** | - | retired |
| P056 | PY3 dict lookup | dict: a value by its key | - | retired |
| P057 | PY3 dict get | get(): a lookup that may miss | - | retired |
| P058 | PY3 dict assign | dict[key] = value: adding an entry | - | retired |
| P059 | PY3 dict keys | keys(): the keys as a list | - | retired |
| P060 | PY3 dict values | values(): adding them up | - | retired |
| P061 | PY3 dict items | items(): key and value together | - | retired |
| P062 | PY3 len dict | len(): how many entries | - | retired |
| P063 | PY3 tuple | tuple: a pair that cannot change | - | retired |
| P064 | PY1 slicing | [start:stop]: a piece of a string | - | retired |
| P065 | PY1 string multiply | '-' * n: repeating a string | - | retired |
| P066 | PY1 endswith | endswith(): the end of a string | - | retired |
| P067 | PY1 isdigit | isdigit(): is it all digits | - | retired |
| P068 | PY2 if/else | if/else: one of two lines | - | retired |
| P069 | PY2 zip | zip(): walking two lists together | - | retired |
| P070 | PY3 max key | max(key=): the biggest by a rule | - | retired |
| Q772 | A2 COUNT and AVG | The price list | - | retired |
| Q773 | A3 WHERE vs HAVING | The most prescribed | - | retired |
| Q774 | STR string functions | Three-letter ward codes | - | retired |
| Q775 | SEQ sequences | Where the second stay was | - | retired |
| Q776 | D1 dates & times | Admissions by year | - | retired |
| Q777 | D1 dates & times | How long admissions 1 to 5 lasted | - | retired |
| Q778 | INT intervals | Running on the last Sunday | - | retired |
| Q779 | INT intervals | Touching the last weekend | - | retired |
| Q780 | C7 NULL | Blood group unknown | - | retired |
| Q781 | J2 outer joins | Who each person reports to | - | retired |
| Q782 | W2 window ranking | Patient 1500's admissions, numbered | - | retired |
| Q783 | W3 window vs GROUP BY | Each ward's share of the beds | - | retired |
| Q784 | DML update & delete | A rise for the porters **(script)** | - | retired |
| Q785 | ALT ALTER TABLE | A column nobody needs **(script)** | - | retired |
| Q786 | IDX index maintenance | Swap one index for another **(script)** | - | retired |
| P041 | PY1 title | title(): a capital on every word | - | retired |
| P042 | PY1 startswith | startswith(): does it begin with | - | retired |
| P043 | PY1 find | find(): where a character is | - | retired |
| P044 | PY2 in | in: is it in the list | - | retired |
| P045 | PY2 index | index(): where in the list | - | retired |
| P046 | PY2 pop | pop(): take the last one off | - | retired |
| P047 | PY2 insert | insert(): put it at a position | - | retired |
| P048 | PY2 remove | remove(): take out by value | - | retired |
| P049 | PY2 sorted reverse | sorted(reverse=True): largest first | - | retired |
| P050 | PY2 len list | len(): how many in the list | - | retired |
| P051 | PY1 format spec | f'{x:.2f}': two decimal places | - | retired |
| P052 | PY1 divmod | divmod(): quotient and remainder at once | - | retired |
| P053 | PY1 type | type(): what kind of value | - | retired |
| P054 | PY2 enumerate | enumerate(): numbering as you loop | - | retired |
| P055 | PY2 while | while: repeat until a condition fails | - | retired |
| Q752 | A1 conditional aggregation | Priorities, side by side | - | retired |
| Q753 | A3 WHERE vs HAVING | Long operations | - | retired |
| Q754 | D1 dates & times | Hours to the first procedure | - | retired |
| Q755 | STR string functions | Usernames that collide | - | retired |
| Q756 | STR string functions | Leeds districts as numbers | - | retired |
| Q757 | D1 dates & times | In and out the same day | - | retired |
| Q758 | W3 window vs GROUP BY | The next admission | - | retired |
| Q759 | INT intervals | Already on the ward | - | retired |
| Q760 | INT intervals | The longest time away | - | retired |
| Q761 | INT intervals | Days on a drug | - | retired |
| Q762 | J2 outer joins | Operating off the rota | - | retired |
| Q763 | E1 all-or-none | Always routine | - | retired |
| Q764 | C2 grain | How many hands on each ward | - | retired |
| Q765 | DST distributions | Length of stay in quarters | - | retired |
| Q766 | W2 window ranking | Each ward's busiest month | - | retired |
| Q767 | DDL constraints | Fill in what was left out **(script)** | - | retired |
| Q768 | DDL constraints | Unique whatever the case **(script)** | - | retired |
| Q769 | DDL constraints | The booking outlives the theatre **(script)** | - | retired |
| Q770 | DDL constraints | One row per bed, no rowid **(script)** | - | retired |
| Q771 | DDL constraints | Renamed, and still referenced **(script)** | - | retired |
| P021 | PY0 print | print(): two things in one call | - | retired |
| P022 | PY0 print sep | print(): choosing the separator | - | retired |
| P023 | PY0 str | str(): a number inside text | - | retired |
| P024 | PY0 input | input(): reading a number | - | retired |
| P025 | PY1 len | len(): how long a string is | - | retired |
| P026 | PY1 upper/lower | upper() and lower(): changing case | - | retired |
| P027 | PY1 replace | replace(): swapping part of a string | - | retired |
| P028 | PY1 strip | strip(): trimming spaces | - | retired |
| P029 | PY1 count | count(): occurrences of a letter | - | retired |
| P030 | PY1 round | round(): a set number of decimals | - | retired |
| P031 | PY1 abs | abs(): distance from zero | - | retired |
| P032 | PY1 max/min | max() and min(): the largest of several | - | retired |
| P033 | PY1 int/float | int() and float(): text into numbers | - | retired |
| P034 | PY1 divmod | // and %: whole hours and the minutes left | - | retired |
| P035 | PY2 append | append(): adding to a list | - | retired |
| P036 | PY2 sorted | sorted(): a list in order | - | retired |
| P037 | PY2 sum/len | sum() and len(): an average | - | retired |
| P038 | PY2 split/join | split() and join(): text to list and back | - | retired |
| P039 | PY2 range | range(): the numbers 1 to 5 | - | retired |
| P040 | PY2 for | for: one line per item | - | retired |
| Q732 | A2 COUNT and AVG | Procedures by category | - | retired |
| Q733 | C5 COUNT(*) vs COUNT(col) | Controlled, by form | - | retired |
| Q734 | A3 WHERE vs HAVING | Night owls | - | retired |
| Q735 | STR string functions | Surname first | - | retired |
| Q736 | J1 self-joins | Where transfers go | - | retired |
| Q737 | D1 dates & times | Admissions by weekday | - | retired |
| Q738 | D1 dates & times | Age at admission | - | retired |
| Q739 | INT intervals | Beds in use, March 2026 | - | retired |
| Q740 | INT intervals | Where the patient was | - | retired |
| Q741 | INT intervals | Fleming at eight, all week | - | retired |
| Q742 | C2 grain | Well travelled | - | retired |
| Q743 | E1 EXISTS | Never in theatre six | - | retired |
| Q744 | C7 NULL | Away from home | - | retired |
| Q745 | W2 window ranking | The peak reading | - | retired |
| Q746 | C3 PARTITION BY | Gaps in the readings | - | retired |
| Q747 | DDL constraints | A summary with a key **(script)** | - | retired |
| Q748 | DDL constraints | A note on one stay **(script)** | - | retired |
| Q749 | IDX expression index | An index on an expression **(script)** | - | retired |
| Q750 | TRG triggers | No prescribing after discharge **(script)** | - | retired |
| Q751 | TXN transactions | Undo everything, not just this row **(script)** | - | retired |
| P001 | PY0 print | Say hello | - | retired |
| P002 | PY0 arithmetic | Three sums | - | retired |
| P003 | PY0 f-strings | Variables in a sentence | - | retired |
| P004 | PY0 input | Reading a line | - | retired |
| P005 | PY1 strings | Initials | - | retired |
| P006 | PY1 strings | Counting vowels | - | retired |
| P007 | PY1 slicing | Every other one | - | retired |
| P008 | PY1 lists | The longest word | - | retired |
| P009 | PY2 if/elif | Triage by heart rate | - | retired |
| P010 | PY2 for/range | The seven times table | - | retired |
| P011 | PY2 while | Steps to one | - | retired |
| P012 | PY2 enumerate/break | The first negative | - | retired |
| P013 | PY3 functions | Body mass index | - | retired |
| P014 | PY3 default arguments | Arguments you can leave out | - | retired |
| P015 | PY3 tuples | Three answers at once | - | retired |
| P016 | PY3 booleans | Reads the same backwards | - | retired |
| P017 | PY4 dicts | Counting words | - | retired |
| P018 | PY4 dicts | The most common item | - | retired |
| P019 | PY4 sets | Prescribed on both wards | - | retired |
| P020 | PY4 try/except | Readings that are not numbers | - | retired |
| Q042 | C2 grain | Revenue per category | - | retired |
| Q162 | R1 recursive CTE | The whole chain, written out | - | retired |
| Q163 | R1 recursive CTE | Everyone above Nadia Kaur | - | retired |
| Q164 | R1 recursive CTE | Every manager, everyone under them | - | retired |
| Q165 | R1 recursive CTE | How many people are under you | - | retired |
| Q166 | R2 recursive series | Score bands, including the empty ones | - | retired |
| Q167 | R2 recursive series | Critical months, including the quiet ones | - | retired |
| Q168 | S1 set operations | Stocked in Leeds, not in Coventry | - | retired |
| Q169 | S1 set operations | Both kinds of contract | - | retired |
| Q170 | X1 subqueries/EXISTS | Machines nobody has touched | - | retired |
| Q171 | X1 subqueries/EXISTS | Never failed an inspection | - | retired |
| Q172 | X2 correlated subquery | Costlier than its category average | - | retired |
| Q173 | A1 conditional aggregation | Counted and uncounted stock | - | retired |
| Q174 | C9 integer division | Close rate by priority | - | retired |
| Q175 | A1 conditional aggregation | Every status in one row | - | retired |
| Q176 | D1 dates & gaps | The jobs that dragged | - | retired |
| Q177 | D2 dates & NULL | Out of warranty when it broke | - | retired |
| Q178 | D1 dates & gaps | How long invoices take to pay | - | retired |
| Q179 | W1 window frames | Invoiced so far this year | - | retired |
| Q180 | C3 PARTITION BY | Ranked inside your own depot | - | retired |
| Q181 | C3 PARTITION BY | Share of the category | - | retired |
| Q182 | W1 window frames | Against the best in the depot | - | retired |
| Q183 | B1 silent sampling | What the labour cost each depot | - | retired |
| Q184 | B1 silent sampling | Spend by category, after discount | - | retired |
| Q185 | J1 self-joins | Same region, same tier | - | retired |
| Q186 | J1 self-joins | Same depot, same certification | - | retired |
| Q187 | C2 grain | Parts and labour on one job | - | retired |
| Q188 | C2 grain | Contracts and sites per customer | - | retired |
| Q189 | C7 NULL | Still running, or merely undated | - | retired |
| Q190 | C7 NULL | Certified, uncertified, unknown | - | retired |
| Q191 | general | Money still owed, by region | - | retired |
| Q043 | C2 grain | Headcount and payroll by department | - | retired |
| Q044 | C2 grain | Settled money per customer | - | retired |
| Q045 | C2 grain | Monthly orders and distinct buyers | - | retired |
| Q046 | C7 NULL | Two averages over a nullable column | - | retired |
| Q047 | C7 NULL | Keeping the outer join | - | retired |
| Q048 | C7 NULL | Employees who manage nobody | - | retired |
| Q049 | C7 NULL | Total compensation | - | retired |
| Q050 | C1 aggregates in WHERE | Above-average payments | - | retired |
| Q051 | C1 aggregates in WHERE | Busiest sales rep | - | retired |
| Q052 | C1 aggregates in WHERE | Categories rated above the overall mean | - | retired |
| Q053 | C3 PARTITION BY | Line detail beside the order total | - | retired |
| Q054 | C3 PARTITION BY | Running total per customer | - | retired |
| Q055 | C3 PARTITION BY | Previous review for the same product | - | retired |
| Q056 | C5 COUNT(*) vs COUNT(col) | Orders per customer, including none | - | retired |
| Q057 | C5 COUNT(*) vs COUNT(col) | Paid payments per method | - | retired |
| Q058 | C5 COUNT(*) vs COUNT(col) | How complete is each product's feedback | - | retired |
| Q059 | C6 alias vs formula | Gross, discount, and net | - | retired |
| Q060 | C6 alias vs formula | Conversion rate by country | - | retired |
| Q061 | C6 alias vs formula | Change in paid volume | - | retired |
| Q062 | C9 integer division | Percentage of orders shipped | - | retired |
| Q063 | C9 integer division | Mean weight per weighed product | - | retired |
| Q064 | C4 CTE is a wall | Each customer's second-biggest order | - | retired |
| Q065 | general | Settled money by method | - | retired |
| Q066 | general | Heavy items | - | retired |
| Q067 | general | Paid on the day of order | - | retired |
| Q068 | general | Most reviewed products | - | retired |
| Q069 | general | Customers with a refund | - | retired |
| Q070 | general | Hired before their manager | - | retired |
| Q071 | general | Well-reviewed categories | - | retired |
| Q001 | - | Products above a price threshold | - | retired |
| Q002 | - | Customers in a set of countries | - | retired |
| Q003 | - | Discontinued or out-of-stock products | - | retired |
| Q004 | - | Most recently hired employees | - | retired |
| Q005 | - | Product name substring search | - | retired |
| Q006 | - | Product with its category and supplier | - | retired |
| Q007 | - | Orders in a date window, with customer and rep | - | retired |
| Q008 | - | Employee with manager, CEO included | - | retired |
| Q009 | - | Customers who never ordered | - | retired |
| Q010 | - | Products never ordered | - | retired |
| Q011 | - | Product count per category | - | retired |
| Q012 | - | Salary avg/min/max per department | - | retired |
| Q013 | - | Top 10 customers by shipped revenue | - | retired |
| Q014 | - | Customers above an order-count threshold | - | retired |
| Q015 | - | Categories above an average-price threshold | - | retired |
| Q016 | - | Per-supplier product and discontinued counts | - | retired |
| Q017 | - | Orders with no ship date | - | retired |
| Q018 | - | Average rating from commented reviews only | - | retired |
| Q019 | - | `COUNT(*)` vs `COUNT(column)` | - | retired |
| Q020 | - | Manager name with NULL substituted | - | retired |
| Q021 | - | Products above their own category average | - | retired |
| Q022 | - | Single highest-value shipped order | - | retired |
| Q023 | - | Customers above average lifetime spend | - | retired |
| Q024 | - | Most expensive product per category | - | retired |
| Q025 | - | Orders containing a given category | - | retired |
| Q026 | - | Products ranked by revenue | - | retired |
| Q027 | - | Running cumulative monthly revenue | - | retired |
| Q028 | - | Order value vs that customer's average | - | retired |
| Q029 | - | Top N products per category | - | retired |
| Q030 | - | Month-over-month revenue change | - | retired |
| Q031 | - | Days between a customer's consecutive orders | - | retired |
| Q032 | - | Orders per month for a year | - | retired |
| Q033 | - | Average days from order to shipment, per rep | - | retired |
| Q034 | - | Employees past a tenure threshold | - | retired |
| Q035 | - | Customers ordering soon after signup | - | retired |
| Q036 | - | Customer countries absent from supplier countries | - | retired |
| Q037 | - | Low-rated products that still sell well | - | retired |
| Q038 | - | Top rep by revenue in each quarter | - | retired |
| Q039 | - | Per-customer first/last order, count, spend | - | retired |
| Q040 | - | 5-star reviewers who never bought elsewhere in that category | - | retired |
| Q041 | - | Bottom 3 products per supplier by revenue | - | retired |
| Q072 | - | Freight per order | - | retired |
| Q073 | - | Stock per product across warehouses | - | retired |
| Q074 | - | Revenue and freight side by side | - | retired |
| Q075 | - | Units sold against units returned | - | retired |
| Q076 | - | Delivered or still in transit | - | retired |
| Q077 | - | Average days in transit | - | retired |
| Q078 | - | Value of counted stock | - | retired |
| Q079 | - | Quantities matching no reorder level | - | retired |
| Q080 | - | Pricey shipments for their carrier | - | retired |
| Q081 | - | Busier than the average warehouse | - | retired |
| Q082 | - | Categories with above-average margin | - | retired |
| Q083 | - | Shipment beside its order's freight | - | retired |
| Q084 | - | Share of a product's stock | - | retired |
| Q085 | - | First shipment of each order | - | retired |
| Q086 | - | Warehouses stocking each product | - | retired |
| Q087 | - | Dispatched versus delivered | - | retired |
| Q088 | - | Warehouse activity | - | retired |
| Q089 | - | Margin percentage | - | retired |
| Q090 | - | Freight as a share of revenue | - | retired |
| Q091 | - | Return rate by product | - | retired |
| Q092 | - | Delivery rate by carrier | - | retired |
| Q093 | - | Capacity used | - | retired |
| Q094 | - | Orders where freight bites | - | retired |
| Q095 | - | Large established warehouses | - | retired |
| Q096 | - | Carriers by freight spend | - | retired |
| Q097 | - | Why things come back | - | retired |
| Q098 | - | Loyalty programme uptake | - | retired |
| Q099 | - | Below the reorder line | - | retired |
| Q100 | - | Split orders | - | retired |
| Q101 | - | Longest outstanding deliveries | - | retired |
| Q102 | - | What a job actually cost | - | retired |
| Q103 | - | Labour's share of the bill | - | retired |
| Q104 | - | Parts count and hours together | - | retired |
| Q105 | - | Hours, and who signed the job off | - | retired |
| Q106 | - | The missing SUM | - | retired |
| Q107 | - | Do not go back to the well | - | retired |
| Q108 | - | Three children, one job | - | retired |
| Q109 | - | Contracts and callouts | - | retired |
| Q110 | - | Counting down a chain | - | retired |
| Q111 | - | Stock on hand per part | - | retired |
| Q112 | - | Invoice against actual cost | - | retired |
| Q113 | - | Technician workload | - | retired |
| Q114 | - | Depot stock and staff | - | retired |
| Q115 | - | Cost per hour on the job | - | retired |
| Q116 | - | Busiest machines | - | retired |
| Q117 | - | Each visit against the job total | - | retired |
| Q118 | - | First visit to each job | - | retired |
| Q119 | - | Running spend per depot | - | retired |
| Q120 | - | Jobs that ran long | - | retired |
| Q121 | - | Customers worth chasing | - | retired |
| Q122 | - | Carry it through the wall | - | retired |
| Q123 | - | Inspected, or not | - | retired |
| Q124 | - | Scored and unscored | - | retired |
| Q125 | - | Slow to answer | - | retired |
| Q126 | - | Never certified | - | retired |
| Q127 | - | Parts nobody has fitted | - | retired |
| Q128 | - | Average parts per job | - | retired |
| Q129 | - | Stock cover against reorder level | - | retired |
| Q130 | - | Who reports to whom | - | retired |
| Q131 | - | How long jobs stay open | - | retired |
| Q132 | S1 set operations | Parts only the urgent jobs need | - | retired |
| Q133 | S1 set operations | Two kinds of orphan | - | retired |
| Q134 | S1 set operations | Everything that happened, by month | - | retired |
| Q135 | R1 recursive CTE | How deep in the chain | - | retired |
| Q136 | R1 recursive CTE | Who is at the top of your chain | - | retired |
| Q137 | X1 subqueries/EXISTS | Nobody reports to them | - | retired |
| Q138 | X1 subqueries/EXISTS | Above your own priority's average | - | retired |
| Q139 | X1 subqueries/EXISTS | Customers with something overdue | - | retired |
| Q140 | A1 conditional aggregation | Stock policy at a glance | - | retired |
| Q141 | A1 conditional aggregation | Job status by priority, side by side | - | retired |
| Q142 | A1 conditional aggregation | Critical hours versus the rest | - | retired |
| Q143 | D1 dates & gaps | Work opened by month | - | retired |
| Q144 | D1 dates & gaps | Days between callouts | - | retired |
| Q145 | D1 dates & gaps | Slow payers | - | retired |
| Q146 | D1 dates & gaps | Month on month | - | retired |
| Q147 | W1 window frames | Quartiles of workload | - | retired |
| Q148 | W1 window frames | Three-month rolling average | - | retired |
| Q149 | W1 window frames | The latest job on each machine | - | retired |
| Q150 | W1 window frames | Top two parts in each category | - | retired |
| Q151 | B1 silent sampling | High scores per verdict | - | retired |
| Q152 | B1 silent sampling | The newest site of each customer | - | retired |
| Q153 | B1 silent sampling | Longest-serving technician per depot | - | retired |
| Q154 | J1 self-joins | Depot colleagues | - | retired |
| Q155 | J1 self-joins | Rival sites in one city | - | retired |
| Q156 | C2 grain | Parts and inspections on one job | - | retired |
| Q157 | C2 grain | Regions, customers and depots | - | retired |
| Q158 | C7 NULL | Expired, not merely unknown | - | retired |
| Q159 | C7 NULL | Response times by account tier | - | retired |
| Q160 | general | Stock value by region | - | retired |
| Q161 | general | Oldest jobs still open | - | retired |
| Q192 | R1 recursive CTE | Which branch of the company | - | retired |
| Q193 | R1 recursive CTE | How deep does your tree go | - | retired |
| Q194 | R1 recursive CTE | What the people above you cost | - | retired |
| Q195 | R2 recursive series | Jobs and invoices, month by month | - | retired |
| Q196 | R2 recursive series | One row per month a contract ran | - | retired |
| Q197 | R2 recursive series | Every depot, every month | - | retired |
| Q198 | C2 grain | Machines and contracts per customer | - | retired |
| Q199 | C2 grain | Average hours a job takes, by priority | - | retired |
| Q200 | C2 grain | How many customers has each technician served | - | retired |
| Q201 | A1 conditional aggregation | Billed against collected, by region | - | retired |
| Q202 | A1 conditional aggregation | What the discount cost, by category | - | retired |
| Q203 | C7 NULL | Parts below reorder level, all parts listed | - | retired |
| Q204 | C7 NULL | Average response time by tier | - | retired |
| Q205 | X1 subqueries/EXISTS | Customers who have paid everything | - | retired |
| Q206 | X2 correlated subquery | Longer than that technician usually takes | - | retired |
| Q207 | C3 PARTITION BY | The first invoice each customer got | - | retired |
| Q208 | W1 window frames | Smoothed either side | - | retired |
| Q209 | C3 PARTITION BY | How long until the machine came back | - | retired |
| Q210 | W1 window frames | The most-fitted part in each category | - | retired |
| Q211 | D1 dates & gaps | How long before anyone turned up | - | retired |
| Q212 | D1 dates & gaps | The longest quiet spell | - | retired |
| Q213 | D1 dates & gaps | By quarter, not by month | - | retired |
| Q214 | S1 set operations | Under contract, never called out | - | retired |
| Q215 | S1 set operations | Running low on the expensive ones | - | retired |
| Q216 | S1 set operations | Everything that happened to machine 38 | - | retired |
| Q217 | B1 silent sampling | Average line value by category | - | retired |
| Q218 | B1 silent sampling | What the stock on hand is worth | - | retired |
| Q219 | J1 self-joins | Parts fitted on the same job | - | retired |
| Q220 | J1 self-joins | Hired around the same time | - | retired |
| Q221 | general | Depot scorecard | - | retired |
| Q222 | W1 window frames | Invoicing, month by month and so far | - | retired |
| Q223 | W1 window frames | Month on month | - | retired |
| Q224 | W2 window ranking | The latest job on each machine | - | retired |
| Q225 | W2 window ranking | Busiest at each depot, ties and all | - | retired |
| Q226 | W1 window frames | Three-month rolling average | - | retired |
| Q227 | W2 window ranking | Quartiles of workload | - | retired |
| Q228 | W3 window vs GROUP BY | Share of the invoiced total | - | retired |
| Q229 | W3 window vs GROUP BY | How long until the machine is seen again | - | retired |
| Q230 | W3 window vs GROUP BY | Each entry against its technician's average | - | retired |
| Q231 | A2 COUNT and AVG | Certified and not | - | retired |
| Q232 | A3 WHERE vs HAVING | Which priorities were busy in 2026 | - | retired |
| Q233 | A1 conditional aggregation | Invoice status by priority | - | retired |
| Q234 | A2 COUNT and AVG | Average score, where there is one | - | retired |
| Q235 | J2 outer joins | Every part, used or not | - | retired |
| Q236 | J2 outer joins | Critical jobs per technician | - | retired |
| Q237 | J1 self-joins | Hired the same year, same depot | - | retired |
| Q238 | J2 outer joins | Machines nobody has touched | - | retired |
| Q239 | E1 EXISTS | Customers still under warranty somewhere | - | retired |
| Q240 | E1 EXISTS | Never on a critical job | - | retired |
| Q241 | E2 correlated subqueries | Dear for its own category | - | retired |
| Q242 | C7 NULL | Ended, running, or open-ended | - | retired |
| Q243 | C7 NULL | Everyone who is not level 5 | - | retired |
| Q244 | D1 dates & gaps | The five slowest jobs to close | - | retired |
| Q245 | D1 dates & gaps | Which day of the week is busiest | - | retired |
| Q246 | D1 dates & gaps | Inspections by month, across two years | - | retired |
| Q247 | S1 set operations | Invoiced in a month nothing opened | - | retired |
| Q248 | S1 set operations | Low on stock and needed for critical work | - | retired |
| Q249 | C2 grain | Parts and labour on the critical jobs | - | retired |
| Q250 | C2 grain | Spend by part category | - | retired |
| Q251 | general | Machines by age band | - | retired |
| Q252 | R1 recursive CTE | Everything Machine Learning depends on | - | retired |
| Q253 | R1 recursive CTE | How deep does the chain go | - | retired |
| Q254 | R2 recursive series | Every month, including the quiet ones | - | retired |
| Q255 | R1 recursive CTE | How far below the top | - | retired |
| Q256 | W2 window ranking | Top of each programme, ties and all | - | retired |
| Q257 | W3 window vs GROUP BY | Term on term | - | retired |
| Q258 | W1 window frames | Billed so far | - | retired |
| Q259 | W3 window vs GROUP BY | Share of the enrolments by faculty | - | retired |
| Q260 | J2 outer joins | Every course, scheduled or not | - | retired |
| Q261 | J2 outer joins | Withdrawals per section | - | retired |
| Q262 | J1 self-joins | Classmates on the same programme | - | retired |
| Q263 | J2 outer joins | Textbooks nobody assigns | - | retired |
| Q264 | A2 COUNT and AVG | Graded and not | - | retired |
| Q265 | A3 WHERE vs HAVING | Which programmes were busy in 2026 | - | retired |
| Q266 | A1 conditional aggregation | Enrolment status by delivery mode | - | retired |
| Q267 | A2 COUNT and AVG | Average mark, where there is one | - | retired |
| Q268 | E1 EXISTS | Students who have reached level 4 | - | retired |
| Q269 | E1 EXISTS | Never taught online | - | retired |
| Q270 | E2 correlated subqueries | Dear for its own publisher | - | retired |
| Q271 | D1 dates & gaps | The five slowest payments to settle | - | retired |
| Q272 | D1 dates & gaps | Enrolled before the term began | - | retired |
| Q273 | D1 dates & gaps | Assessment deadlines by month | - | retired |
| Q274 | C7 NULL | Settled, outstanding, or waived | - | retired |
| Q275 | C7 NULL | Everyone not funding themselves | - | retired |
| Q276 | S1 set operations | Billed in a month nobody enrolled | - | retired |
| Q277 | S1 set operations | Required reading on a first-year course | - | retired |
| Q278 | C2 grain | Students and assessments on each section | - | retired |
| Q279 | C2 grain | What the library spent by publisher | - | retired |
| Q280 | general | Courses by credit band | - | retired |
| Q281 | C2 grain | How many departments does each campus actually run | - | retired |
| Q282 | A2 COUNT and AVG | Funding recorded, and not | - | retired |
| Q283 | A3 WHERE vs HAVING | Which payment statuses were common in 2025 | - | retired |
| Q284 | general | Textbooks by price band | - | retired |
| Q285 | C7 NULL | Settled, waived, or still owing | - | retired |
| Q286 | C7 NULL | Everyone not funding themselves | - | retired |
| Q287 | A2 COUNT and AVG | Average page count, where it is known | - | retired |
| Q288 | J2 outer joins | Every course, scheduled or not | - | retired |
| Q289 | J2 outer joins | Online teaching per instructor | - | retired |
| Q290 | J1 self-joins | Courses that sit alongside each other | - | retired |
| Q291 | J2 outer joins | Textbooks nobody assigns | - | retired |
| Q292 | E1 EXISTS | Students who have reached level 4 | - | retired |
| Q293 | E1 EXISTS | Never taught online | - | retired |
| Q294 | R1 recursive CTE | Anil Chaudhary's line of mentors | - | retired |
| Q295 | R1 recursive CTE | What Interaction Design needs, all the way down | - | retired |
| Q296 | R1 recursive CTE | What is blocked by Visual Communication | - | retired |
| Q297 | R1 recursive CTE | What Machine Learning needs, all the way down | - | retired |
| Q298 | D1 dates & gaps | The five slowest payments to settle | - | retired |
| Q299 | D1 dates & gaps | Assessment deadlines by month | - | retired |
| Q300 | D1 dates & gaps | Enrolled before the term began | - | retired |
| Q301 | S1 set operations | Billed in a month nobody enrolled | - | retired |
| Q302 | S1 set operations | Required reading on a first-year course | - | retired |
| Q303 | A1 conditional aggregation | Enrolment status by term | - | retired |
| Q304 | W3 window vs GROUP BY | Term on term | - | retired |
| Q305 | W1 window frames | Billed so far | - | retired |
| Q306 | W3 window vs GROUP BY | Share of the enrolments by faculty | - | retired |
| Q307 | W2 window ranking | The most recent run of each course | - | retired |
| Q308 | W2 window ranking | Top of each programme, ties and all | - | retired |
| Q309 | E2 correlated subqueries | Bigger than its own department's average | - | retired |
| Q310 | C2 grain | Students and assessments on each section | - | retired |
| Q311 | C2 grain | What the library holds, by faculty | - | retired |
| Q312 | A2 COUNT and AVG | Staffed and unstaffed | - | retired |
| Q313 | A3 WHERE vs HAVING | Which assessment kinds cluster in 2026 | - | retired |
| Q314 | general | Instructors by pay band | - | retired |
| Q315 | C7 NULL | Graded, dropped, or still going | - | retired |
| Q316 | C7 NULL | Everyone not on the top pay grade | - | retired |
| Q317 | A2 COUNT and AVG | Average copies held, where it is known | - | retired |
| Q318 | J2 outer joins | Every student, enrolled or not | - | retired |
| Q319 | J2 outer joins | Level-4 courses per department | - | retired |
| Q320 | J1 self-joins | Room clashes | - | retired |
| Q321 | J2 outer joins | Students who never enrolled | - | retired |
| Q322 | E1 EXISTS | Courses with an unstaffed section | - | retired |
| Q323 | E1 EXISTS | Instructors who mentor nobody | - | retired |
| Q324 | R1 recursive CTE | Everyone under Margaret Ashworth | - | retired |
| Q325 | R1 recursive CTE | What Audit and Assurance needs | - | retired |
| Q326 | R1 recursive CTE | What is blocked by Computer Systems | - | retired |
| Q327 | R1 recursive CTE | A full study plan for Machine Learning | - | retired |
| Q328 | D1 dates & gaps | How long each term runs | - | retired |
| Q329 | D1 dates & gaps | Enrolments by month | - | retired |
| Q330 | D1 dates & gaps | Deadlines after the term ends | - | retired |
| Q331 | S1 set operations | First-year reading that never reappears | - | retired |
| Q332 | S1 set operations | Students who have both finished and dropped | - | retired |
| Q333 | A1 conditional aggregation | Assessment kinds by term | - | retired |
| Q334 | W3 window vs GROUP BY | Month on month | - | retired |
| Q335 | W1 window frames | Enrolments so far | - | retired |
| Q336 | W3 window vs GROUP BY | Share of the billing by status | - | retired |
| Q337 | W2 window ranking | Each student's first enrolment | - | retired |
| Q338 | W2 window ranking | Top of each campus, ties and all | - | retired |
| Q339 | E2 correlated subqueries | Paid above their own department's average | - | retired |
| Q340 | C2 grain | Enrolments and payments per student | - | retired |
| Q341 | C2 grain | Sections whose marking does not add up | - | retired |
| Q342 | A2 COUNT and AVG | Funding recorded, and not | - | retired |
| Q343 | A3 WHERE vs HAVING | Which enrolment statuses were common in 2026 | - | retired |
| Q344 | general | Sections by size | - | retired |
| Q345 | A2 COUNT and AVG | Average mark, where there is one | - | retired |
| Q346 | J2 outer joins | Every course, scheduled or not | - | retired |
| Q347 | J2 outer joins | Unstaffed sections per term | - | retired |
| Q348 | J1 self-joins | Courses that sit alongside each other | - | retired |
| Q349 | J2 outer joins | Courses nobody has scheduled | - | retired |
| Q350 | E1 EXISTS | Instructors who mentor nobody | - | retired |
| Q351 | R1 recursive CTE | Everyone under Margaret Ashworth | - | retired |
| Q352 | R1 recursive CTE | What Audit and Assurance needs | - | retired |
| Q353 | R1 recursive CTE | What is blocked by Programming Foundations | - | retired |
| Q354 | R1 recursive CTE | A full study plan for Machine Learning | - | retired |
| Q355 | D1 dates & gaps | How long each term runs | - | retired |
| Q356 | D1 dates & gaps | Enrolments by month | - | retired |
| Q357 | S1 set operations | Billed in a month nobody enrolled | - | retired |
| Q358 | S1 set operations | Required reading on a first-year course | - | retired |
| Q359 | A1 conditional aggregation | Enrolment status by term | - | retired |
| Q360 | W3 window vs GROUP BY | Term on term | - | retired |
| Q361 | W1 window frames | Enrolments so far | - | retired |
| Q362 | W3 window vs GROUP BY | Share of the enrolments by faculty | - | retired |
| Q363 | W2 window ranking | The two biggest courses in each faculty | - | retired |
| Q364 | E2 correlated subqueries | Paid above their own department's average | - | retired |
| Q365 | C2 grain | Enrolments and assessments per term | - | retired |
| Q366 | X1 index vs expression | A year of enrolments, without scanning the table | - | retired |
| Q367 | X1 index vs expression | Names beginning with Sofia | - | retired |
| Q368 | X2 sorts and temp b-trees | Ten earliest enrolments, without sorting 67,000 rows | - | retired |
| Q369 | X3 composite index order | Withdrawals, using the composite index | - | retired |
| Q370 | X2 sorts and temp b-trees | Enrolments per day, without a temporary sort | - | retired |
| Q371 | X4 join strategy | What blocking an index does to a join | - | retired |
| Q372 | A1 conditional aggregation | Funding mix by campus | - | retired |
| Q373 | A3 WHERE vs HAVING | Busy days that were not all withdrawals | - | retired |
| Q374 | general | Grade bands, including the ungraded | - | retired |
| Q375 | A2 COUNT and AVG | Marks by band, and how many carry one | - | retired |
| Q376 | J2 outer joins | Online teaching per course | - | retired |
| Q377 | E1 EXISTS | Students who only ever withdrew | - | retired |
| Q378 | J1 self-joins | Courses that sit alongside each other | - | retired |
| Q379 | J2 outer joins | Courses nobody has scheduled | - | retired |
| Q380 | E1 EXISTS | Instructors who mentor nobody | - | retired |
| Q381 | R1 recursive CTE | Everyone under Margaret Ashworth, with their depth | - | retired |
| Q382 | R1 recursive CTE | What Machine Learning needs, and how far back | - | retired |
| Q383 | R1 recursive CTE | What is blocked by Programming Foundations | - | retired |
| Q384 | R1 recursive CTE | Courses that depend on nothing | - | retired |
| Q385 | D1 dates & gaps | How much of each term had passed | - | retired |
| Q386 | D1 dates & gaps | The busiest month of each academic year | - | retired |
| Q387 | S1 set operations | Billed in a month nobody enrolled | - | retired |
| Q388 | S1 set operations | Books that changed their status between levels | - | retired |
| Q389 | A1 conditional aggregation | Status mix by term, as percentages | - | retired |
| Q390 | W3 window vs GROUP BY | Term on term, in percentage terms | - | retired |
| Q391 | W1 window frames | Cumulative share of enrolments | - | retired |
| Q392 | W2 window ranking | The two biggest courses in each faculty | - | retired |
| Q393 | W1 window frames | Three-term rolling average | - | retired |
| Q394 | E2 correlated subqueries | Courses busier than their department's average | - | retired |
| Q395 | C2 grain | Three measures per term | - | retired |
| Q396 | X3 composite index order | Make the query longer to make it faster | - | retired |
| Q397 | X5 covering indexes | Keep the index covering | - | retired |
| Q398 | X2 sorts and temp b-trees | Sort in the order the index is already in | - | retired |
| Q399 | X6 aggregate phrasing | Count distinct without the sort | - | retired |
| Q400 | X7 anti-join shape | The anti-join that should not be a join | - | retired |
| Q401 | X2 sorts and temp b-trees | Order by the table you are driving | - | retired |
| Q402 | N1 integer division | Revenue in pounds | - | retired |
| Q403 | N2 CASE in ORDER BY | Classes in price order | - | retired |
| Q404 | C7 NULL | Step-free access, surveyed and not | - | retired |
| Q405 | N3 string functions | Stations named after their town | - | retired |
| Q406 | G1 GROUP_CONCAT | The whole route on one line | - | retired |
| Q407 | W2 window ranking | Where each line starts and ends | - | retired |
| Q408 | W3 window vs GROUP BY | Minutes between stops | - | retired |
| Q409 | W3 window vs GROUP BY | The next station on the journey | - | retired |
| Q410 | W1 window frames | How much of the journey is still to come | - | retired |
| Q411 | W2 window ranking | Every station's place in the line | - | retired |
| Q412 | U1 unpivot | Four columns into four rows | - | retired |
| Q413 | S1 set operations | Stations that grew two years running | - | retired |
| Q414 | S1 set operations | Bought from there, never bought to there | - | retired |
| Q415 | A1 conditional aggregation | And back to wide again | - | retired |
| Q416 | D2 date modifiers | Services by calendar month | - | retired |
| Q417 | D2 date modifiers | Weekends versus weekdays | - | retired |
| Q418 | D2 date modifiers | How late did it actually arrive | - | retired |
| Q419 | D2 date modifiers | The last service of each month | - | retired |
| Q420 | J2 outer joins | Every station, called at or not | - | retired |
| Q421 | J2 outer joins | Units that have never run | - | retired |
| Q422 | E1 EXISTS | Stations a journey begins at | - | retired |
| Q423 | C2 grain | Three measures per line | - | retired |
| Q424 | W1 window frames | Revenue accumulating through the year | - | retired |
| Q425 | R1 recursive CTE | Everyone under the top manager | - | retired |
| Q426 | X6 grouping and indexes | Group the way the index already is | - | retired |
| Q427 | X1 index vs expression | A year of services, without scanning | - | retired |
| Q428 | X2 sorts and temp b-trees | Sort the way the index already is | - | retired |
| Q429 | X5 covering indexes | Keep the index covering | - | retired |
| Q430 | X1 index vs expression | Names beginning with Alan | - | retired |
| Q431 | X7 anti-join shape | The anti-join that should not be a join | - | retired |

## History

- **Q001-Q041** the original breadth-first set (2026-08-24). Retired same day.
- **Q042-Q071** first pass against `sql-concepts-review.html`, on the ordering and
  payments tables. Retired when the schema gained the fulfilment side.
- **Q072-Q101** second pass against the review, on warehouses, inventory,
  shipments and returns. Retired when the schema moved to the repair depot.
- **Q102-Q131** grain-focused set on the repair-depot schema; all 30 solved,
  then retired. Fifteen of them drilled fan-out in five disguises.
- **Q132-Q161** breadth set, same schema re-seeded (SEED 41 -> 77) so no answer
  value carries over. Deliberately broad rather than deep: 3 set operations,
  2 recursive CTEs, 3 subquery/EXISTS, 3 conditional aggregation, 4 dates and
  gaps, 4 window frames, 3 silent sampling, 2 self-joins, 2 grain, 2 NULLs,
  2 general.
  C8 (alias scope) still has no question: SQLite accepts a SELECT alias even in
  `WHERE`, so the engine cannot enforce the rule. It is covered as prose in
  PRACTICE.md instead.
- **Q162-Q191** breadth set on the repair-depot schema re-seeded (SEED 77 ->
  113). Retired after all 30 were solved.
- **Q192-Q221** set built from observed mistakes, re-seeded again (SEED 113 ->
  149). Six recursion questions varying the anchor. Retired after all 30 were
  solved.
- **Q222-Q251** current set, re-seeded (SEED 149 -> 185). Deliberately easier
  and recursion-free, weighted toward window functions: 9 window, 4
  aggregation, 4 joins, 3 subqueries/EXISTS, 3 dates, 2 set operations, 2
  NULLs, 2 grain, 1 general.
- **Q252-Q281** current set, on a NEW schema: the repair depot is replaced by a
  further-education college (13 tables, SEED 221). Same difficulty as the last
  set, even coverage: 4 recursion, 4 window, 4 joins, 4 aggregation, 3
  subqueries/EXISTS, 3 dates, 2 set operations, 2 NULLs, 2 grain, 2 general.
  Recursion runs over a course-prerequisite GRAPH rather than an org chart.
- **Q282-Q311** current set, college schema re-seeded (SEED 221 -> 257).
  Graded easy to hard rather than grouped by concept, with the four recursion
  questions placed mid-set and kept to the simplest possible shape. Stages: 6
  warm-up, 6 first joins, 4 recursion, 6 dates/sets/pivots, 5 window, 3 grain
  and correlation.
- **Q312-Q341** current set, college schema re-seeded (SEED 257 -> 293). Same
  easy-to-hard ramp and difficulty as Q282-Q311; every question reaches its
  concept through a different table or relationship, and the four recursion
  questions are four different shapes rather than one shape from four starting
  points.
- **Q342-Q371** current set, college schema re-seeded and scaled (SEED 293 ->
  329; enrolments 550 -> 67,000). Adds a seventh stage on query efficiency,
  graded on EXPLAIN QUERY PLAN rather than on rows, plus an F6 "Explain plan"
  button in the GUI and two new indexes the questions hit or miss.
- **Q372-Q401** current set, college schema re-seeded (SEED 329 -> 365; 83,000
  enrolments). Same ramp, harder SQL, and an efficiency stage where the fast
  form is deliberately NOT the obvious one -- adding a redundant predicate,
  changing the select list, matching an index's column order, and one case
  where a correlated subquery beats the join. Five more indexes added to make
  those reachable.
- **Q402-Q431** current set, on a NEW schema: a regional railway (11 tables,
  SEED 401). Chosen for its shape -- an ordered sequence inside a parent, a wide
  table to unpivot, integer money, a non-alphabetical category. Reaches concepts
  no earlier set covered: GROUP_CONCAT, CASE in ORDER BY, FIRST_VALUE/LAST_VALUE,
  forward-looking frames, UNION ALL unpivot, multi-column set operations, date
  modifiers, HH:MM arithmetic. The efficiency questions now open with a
  correct-but-slow query already in the editor.
- **Q432-Q461** railway schema re-seeded (SEED 401 -> 437).
  Efficiency stage cut from six questions to four, the slots returning to the
  other tiers. Q460 deliberately inverts Q431's lesson about correlated
  subqueries versus joins.
- **Q462-Q491** railway schema re-seeded (SEED 437 -> 473). Same
  difficulty, with the efficiency stage made harder: every one of the four is a
  join or aggregate across two or three tables, so the plan runs to four or five
  lines and the question is which line to read. Two of them punish advice that
  is usually good -- reformatting an already-formatted date, and lifting an
  aggregate into a CTE. Two `seed.py` changes: the staff hierarchy was deepened
  from two levels to five so the recursion question needs recursion, and the
  timetable stopped running a flat 24 services a day, which had made Q477
  ungradeable.
- **Q492-Q521** railway schema re-seeded (SEED 473 -> 509). Window
  functions raised from six questions to ten, each a distinct mechanism --
  LEAD, LAST_VALUE's frame, a trailing frame, a forward frame, RANK against
  DENSE_RANK, PARTITION BY, CUME_DIST, a nested aggregate, and ROW_NUMBER in a
  subquery. The efficiency stage keeps four multi-table puzzles on four new
  mechanisms, two of which (28 and 29) argue opposite sides of the same
  correlated-subquery question on purpose.
- **Q522-Q551** railway schema re-seeded (SEED 509 -> 545). Twenty
  familiar shapes and ten mechanisms no earlier set used: pivot and FILTER,
  recursive date spines in one and two dimensions, gaps and islands plain and
  partitioned, RANGE frames, frame EXCLUDE, named WINDOW clauses, and a median
  computed by hand. The efficiency stage takes four more new mechanisms, with
  Q548 reversing Q491's lesson about lifting an aggregate into a CTE.
- **Q552-Q581** railway schema re-seeded (SEED 545 -> 581). The
  efficiency stage is replaced by a WRITABLE stage of eight: UPDATE, archive
  and DELETE, upsert, SAVEPOINT, two triggers, a view and a generated column,
  each graded on the database state its probe query reads after the script
  runs in a sandbox copy. The tool gained the sandbox, statement splitting
  that respects trigger bodies, driver statements, and a checker path for
  script questions.
- **Q582-Q611** railway schema re-seeded (SEED 581 -> 611). Same
  shape and level as the previous set: twenty-two SELECT questions over the
  same six tiers, and a writable stage of eight that takes a different
  construct in every slot -- DELETE and correlated UPDATE by subquery, INSERT
  ... SELECT and type affinity, nested savepoints with RELEASE, an INSTEAD OF
  trigger on a view, an AFTER DELETE trigger, a filtered computed view, and
  ALTER TABLE.
- **Q612-Q641** railway schema re-seeded (SEED 611 -> 641). Same
  shape and level again: twenty-two SELECT questions over the six tiers, and
  a writable stage whose eight constructs repeat neither earlier set --
  DELETE in foreign-key order with RETURNING, UPDATE ... FROM, WITH ...
  INSERT into a constrained table, two transactions, a summary-maintaining
  trigger, a BEFORE UPDATE policy trigger, an unpivot view, and a recursive
  CTE feeding an INSERT.
- **Q642-Q671** railway schema re-seeded (SEED 641 -> 671). Same
  shape and level: twenty-two SELECT questions over the six tiers, and a
  writable stage whose eight constructs repeat none of the three earlier
  ones -- UPDATE against INSERT OR REPLACE, a windowed DELETE, a multi-row
  INSERT, conflict clauses inside a transaction, a cascading BEFORE DELETE
  trigger, an AFTER INSERT trigger that fills in the new row, a view over a
  view, and an index checked through the schema pragmas.
- **Q672-Q701** railway schema re-seeded (SEED 671 -> 701). The
  buckets change: after three warm-ups, four areas no earlier set covered --
  JSON (json_object, json_group_array, json_each, nesting), hierarchies (one
  recursive CTE pointed four ways), NULL logic and subquery forms
  (three-valued NOT, NULLS LAST, ALL/ANY as MAX/MIN, an average of sums),
  and distributions (NTILE, PERCENT_RANK, stddev by hand, a histogram) --
  then three familiar shapes. The writable eight are new again: CASE in an
  UPDATE, a conditional upsert, a fully constrained table, the rebuild
  migration, RAISE(IGNORE), a recursive view, a UNIQUE index, a STRICT table.
- **Q702-Q731** current set, on a NEW schema: a district hospital (11 tables,
  SEED 731). Chosen for intervals -- admissions, ward stays and prescriptions
  with a start and an end, observations as a time series -- which the
  railway could not ask about. Sixteen familiar shapes on the new tables,
  six on intervals: an open interval measured to a snapshot, occupancy at
  an instant, overlapping admissions, readmission within thirty days, a
  running occupancy from +1/-1 events, and a join on two intervals. The
  writable eight: a recursive UPDATE, AUTOINCREMENT, ON DELETE CASCADE, a
  deferred foreign key, RAISE(FAIL), a soft delete through a view, a
  partial UNIQUE index, and a TEMP table.
- **Q732-Q751 and P001-P020** current set. The hospital data unchanged (SEED
  731); twenty SQL questions instead of thirty, alongside the first twenty
  PYTHON questions. SQL: fifteen SELECT shapes not yet asked on this schema
  -- a NULL-aware AVG, COUNT(col) against SUM, two aggregates in HAVING,
  instr/substr, consecutive stays self-joined, weekdays, ages, occupancy as
  a share of bed-days, a point in an interval, an interval on a calendar of
  instants, COUNT(DISTINCT) over two hops, an anti-join, NULL in a
  comparison, top-1 per group, LAG with a partition -- and five writable: a
  keyed summary table against CTAS, a composite foreign key, an expression
  index, a cross-table BEFORE INSERT trigger, and RAISE(ROLLBACK). Python:
  print, arithmetic, f-strings, input(); strings, slicing, lists; if/elif,
  for/range, while, enumerate; functions, defaults, tuples, booleans; dicts,
  sets, try/except. The tool gained a Python tab (pygui.py), a subprocess
  runner with a time limit (pyrun.py), a shared ui.py, and a checker path
  for the Python set.
- **Q752-Q771 and P021-P040** current set. The hospital data unchanged (SEED
  731). SQL: fifteen SELECT shapes not asked on this schema before -- a
  pivot by conditional aggregation, two aggregates in HAVING, hours to a
  first event via a per-admission subquery, a username from a name, a
  district CAST to a number, same-day discharges by date(), LEAD with the
  filter outside the window, who was already on the ward, the longest gap
  from a discharge, prescription-days with open ends, a LEFT JOIN anti-join
  on a date, all-or-none by SUM, COUNT(DISTINCT) per ward, NTILE quarters,
  and top-1 per group keyed on the right month -- and five writable: DEFAULT
  values, UNIQUE COLLATE NOCASE, ON DELETE SET NULL, a WITHOUT ROWID table
  filled by a recursive CTE, and ALTER TABLE RENAME TO / RENAME COLUMN.
  Python, a step down from P001-P020 at the user's request: twenty short
  programs, one built-in or method each, named in the title and the prompt.
- **Q772-Q786 and P041-P055** current set, thirty questions instead of forty
  and easier on the SQL side at the user's request. Same hospital data (SEED
  731). SQL, twelve SELECT over the same seven stages -- the catalogue
  against the events, HAVING on a count, substr() from 1, stay_seq = 2, a
  year CAST to a number, julianday() for a length, a day inside an interval
  with the open end supplied, stays touching a weekend, IS NULL against
  = NULL, a self LEFT JOIN for a manager, ROW_NUMBER by the right column, a
  share via SUM() OVER () -- and three writable: an UPDATE with a WHERE,
  DROP COLUMN, and DROP INDEX with CREATE INDEX. Python, fifteen one-tool
  programs on tools the last set did not cover.
- **Q787-Q801 and P056-P070** current set, back at the Q752-Q771 level on
  the SQL side. Same hospital data (SEED 731). SQL, twelve SELECT -- an
  average of products, HAVING on a share, surnames with group_concat,
  stay 1 against stay 3, months crossed by strftime comparison, %W against
  %U, a per-ward peak from a running sum over all events, two prescriptions
  of one drug overlapping, a correlated subquery for the ward's own average,
  three children of one parent, a ROWS frame moving average, and rn = 2 per
  group -- and three writable: ON UPDATE CASCADE, a CHECK on json_valid(),
  and INSTEAD OF UPDATE on a view. Python, fifteen one-tool programs on
  dictionaries, tuples, slices and string tests.
- **Q802-Q816 and P071-P085** current set. Same hospital data (SEED 731).
  SQL at the Q787 level, twelve SELECT -- shifts pivoted by kind, HAVING on
  a share of controlled drugs, printf() padding, which of three stays was
  longest, the last day of a month by modifiers, observations by hour,
  procedures overlapping in one theatre with a computed end, days in
  hospital across admissions with open ends, consultant-surgeon pairs,
  neither procedure nor prescription by two NOT EXISTS, a gap to the leader
  by FIRST_VALUE, and a cumulative share -- and three writable: PRAGMA
  foreign_keys off and on with pragma_foreign_key_check, a JSON column
  filled by UPDATE with json_group_array, and an AFTER UPDATE OF trigger
  that closes the open stay. Python, fifteen tiny functions graded on their
  return, one tool each.
- **Q817-Q831 and P086-P100** current set. Same hospital data (SEED 731).
  SQL at the Q787 level, twelve SELECT -- a ratio of sums against an
  average of ratios, HAVING against a scalar subquery, forenames by substr,
  readings that rose on the previous one by LAG, weekend arrivals with
  Sunday as '0', a stay split into days and hours by CAST, idle gaps in a
  theatre from LAG of a computed end, a ward at two instants by two
  conditional SUMs, a surgeon in two theatres on one day by self-join, a
  LEFT JOIN whose filter stays in the ON, LAG beside LEAD, and CUME_DIST
  within a partition -- and three writable: a view with RANK() in it, a
  CHECK built on GLOB, and INSERT ... SELECT over json_each(). Python,
  fifteen functions with a loop or an if inside, graded on their return.
- **Q832-Q846 and P101-P115** current set. The hospital RE-SEEDED (SEED 731
  -> 846) for the first time since the schema arrived. SQL at the Q787
  level, twelve SELECT -- COUNT(col) against COUNT(*) for temperatures,
  two HAVING conditions on postcode areas, length() of a name, the second
  stay against the first with NOT EXISTS for a third, quarters by (m+2)/3,
  birthdays by '%m-%d', midnights by date() difference, peak concurrent
  prescriptions per drug with the -1 on the day after, two foreign keys
  compared, COUNT(DISTINCT) = 1 as all-or-none, RANK within a partition,
  and LAG of a ward -- and three writable: CHECK (date(x) IS x), INSERT ...
  SELECT WHERE NOT EXISTS, and a UNIQUE index on lower(name). Python,
  fifteen functions over hospital-shaped rows mirroring SQL operations.
- **Q847-Q861 and P116-P130** retired set, on a NEW schema: a public
  library service (9 tables, SEED 861) replacing the hospital. Loans give
  intervals with open ends, holds give queues, fines give money owed, and
  the copy's branch against the member's home branch gives two keys to one
  table. SQL, twelve SELECT -- copies per title with a LEFT JOIN, two
  HAVING conditions on borrowers, LIKE 'The %%' anchored, the queue for one
  book by ROW_NUMBER with the right WHERE, late returns against the stored
  due date, overdue as two conditions, a day inside a loan with COALESCE,
  fulfilled holds only, two children of a book, two keys to branches, top-1
  per genre through two joins, and a share of the branch -- and three
  writable: a trigger that sums unpaid fines, an UPDATE whose WHERE protects
  paid dates, and a view of what is available. Python, fifteen one-tool
  functions, a step back down after the row-shaped set.
- **Q862-Q876 and P131-P145** retired set. The library again (SEED 861),
  with the SQL TOPICS mixed up: EXCEPT for borrowers who never queue, UNION
  ALL for one member's loans and holds with date() on the datetime, a
  condition pivot by SUM over a comparison, four classes of loan with the
  IS NULL branch first, a self-join by strict inequality, NOT EXISTS
  through copies to the book, two EXISTS on one member, a recursive
  calendar that keeps the empty day, a repayment plan with MAX(a, b) as a
  clamp, SUBSTR from INSTR + 1, COALESCE as a group label, and MAX(days, 0)
  so AVG sees zeros -- and three writable: CREATE TABLE with INSERT ...
  SELECT, a DELETE with two conditions, and ALTER TABLE ADD COLUMN with an
  UPDATE by NOT EXISTS. Python, fifteen one-tool functions on tools no
  earlier set used.
- **Q877-Q891 and P146-P160** retired set. The library again (SEED 861),
  the SQL TOPICS mixed up a second time: a scalar subquery as a
  denominator, a derived table to average the borrowers, GROUP_CONCAT with
  its own ORDER BY, COUNT(DISTINCT) beside COUNT, a date test that belongs
  in ON, an anti-join by LEFT JOIN ... IS NULL, IS NOT where <> loses the
  NULLs, a running total by SUM(SUM()) OVER (ORDER BY), LAG for
  month-on-month change, ROWS BETWEEN 2 PRECEDING for a moving average, a
  page by OFFSET with a tie-break, a top ten in the right direction -- and
  three writable on constraints: a CREATE TABLE with two CHECKs driven by
  three inserts, a partial UNIQUE index where the unconditional one cannot
  be built, and an UPSERT where OR REPLACE breaks a foreign key. Python,
  fifteen one-tool functions on tools no earlier set used.
- **Q892-Q906 and P161-P175** retired set. The library again (SEED 861),
  as a REVISION set: tiers pairing concepts the earlier library sets
  introduced -- %w against %W, INTERSECT against UNION, two children of a
  branch without multiplying, a CASE whose WHEN order matters, ROW_NUMBER
  against RANK for a runner-up, LAG over the previous return, a calendar of
  weeks with a half-open boundary, a double NOT EXISTS for 'every', words
  by LENGTH and REPLACE plus one, initials by ||, overlapping loans with
  COALESCE for the open end, holds counted three ways -- and three
  writable: an AFTER UPDATE trigger that prices a late return, an UPDATE
  with a correlated COUNT, and a view of unpaid totals. Python in three
  shapes: five one-tool functions, five with a loop or an if, five over
  library-shaped rows.
- **Q907-Q921 and P176-P190** retired set. The library again (SEED 861),
  a second REVISION set with the concepts re-paired: DENSE_RANK for the
  top three with ties, SUBSTR's length one less than INSTR, julianday
  inside a conditional SUM, a simple CASE on renewals, a recursive run of
  decades with the empty ones kept, EXCEPT the right way round, HAVING on
  MIN for a first loan, quarters by (month + 2) / 3, a correlated role
  average, EXISTS inside EXISTS for a copy on a shelf, three grains of
  author, book and copy -- and four writable: a trigger that counts open
  holds, an UPDATE with a CASE and its ELSE, CREATE TABLE AS SELECT with a
  matching DELETE, and a view with a window function. Python, fifteen
  one-tool functions on tools no earlier set used.
- **Q922-Q936 and P191-P205** retired set. The library again (SEED 861),
  on six tiers none of the library sets used: JSON (json_group_array with
  its own ORDER BY, json_each as a table, json_object), LIKE and GLOB (a
  character class, the underscore wildcard), date modifiers ('-90 days'
  against '-3 months', 'weekday 0', an age with the birthday test), query
  plans (an index lost to arithmetic on the column, a NOCASE index found
  by COLLATE NOCASE), aggregates over windows (AVG over grouped counts,
  a share by PARTITION BY), and three writable: UPDATE ... FROM, a DELETE
  of duplicates by ROW_NUMBER, and a VIRTUAL generated column. Python,
  fifteen one-tool functions on tools no earlier set used.
- **Q937-Q951 and P206-P220** retired set. The library again (SEED 861),
  on five tiers none of the library sets used: CTE chains (per-member
  counts to per-branch averages, days ranked within months, months
  against their year's total), IN/EXISTS/JOIN (a join that needs
  DISTINCT, NOT IN undone by a NULL, two conditions on one hold),
  formatting (printf('%04d'), printf('£%.2f'), strftime('%d/%m/%Y')),
  numeric functions (ROUND against CAST, ABS, / with %), and three
  writable: a BEFORE DELETE trigger, a view on a view, and an UPDATE
  whose WHERE is a LIMIT 1 subquery. Python, fifteen one-tool functions
  on tools no earlier set used.
- **Q952-Q966 and P221-P235** retired set. The library again (SEED 861),
  on five tiers none of the library sets used: aggregates and totals (two
  and three HAVING conditions, a total row by UNION ALL, COUNT(DISTINCT)
  over a concatenated pair), string tricks (printf('%-24s'), a slug by
  LOWER and REPLACE, LTRIM's character set against SUBSTR), pivots both
  ways (SUM over strftime compared as text, an unpivot by UNION ALL),
  SQLite's bare columns beside a single MAX or MIN, and three writable: a
  trigger that logs to a table it creates, a correlated DELETE, and an
  idempotent INSERT ... SELECT ... WHERE NOT EXISTS. Python, fifteen
  one-tool functions on tools no earlier set used.
- **Q967-Q981 and P236-P250** retired set. The library again (SEED 861),
  a step UP: two tools per SQL question -- DENSE_RANK partitioned by a
  CTE's year, NTILE over per-member counts then grouped, LAG then LIMIT
  1, SUM of an EXISTS, a CASE of EXISTS tests in order, two HAVING
  conditions one a SUM over a comparison, a recursive calendar of months
  and one of days each joined to an interval test, json_group_array of
  json_object over a grouped CTE, a ranked CTE packed into JSON,
  GROUP_CONCAT DISTINCT over a SUBSTR, HAVING over an extracted surname
  -- and three writable in two steps: a trigger whose WHEN is an interval
  EXISTS, a ROW_NUMBER CTE feeding an UPDATE, and a view made writable by
  an INSTEAD OF trigger. Python, fifteen functions of two or three named
  tools.
- **Q982-Q996 and P251-P265** retired set. The library again (SEED 861),
  two tools per SQL question in new pairings: a date range that lets
  idx_loans_due be searched under a CASE, a covering read of
  idx_loans_copy under a CASE, json_group_array DISTINCT over strftime
  years, json_each over dates with a due count, MAX's row among the
  never-loaned copies, MIN's row among the open holds, INTERSECT of first
  words, EXCEPT of surnames, a running total of unpaid pence through a
  CASE, COALESCE over LAG, a comma list split by recursion, quarters
  labelled by printf -- and three writable in two steps: a BEFORE UPDATE
  trigger on OLD.due_on, INSERT ... SELECT then an UPSERT with JSON, and
  a DELETE by ROW_NUMBER over closed holds only. Python, fifteen one-tool
  functions with the import line stated where needed.
- **Q997-Q1011 and P266-P280** retired set. The library again (SEED 861),
  two tools per SQL question in a third set of pairings: a weekday share
  by a window SUM over grouped counts, quarters by date arithmetic under
  LAG, DISTINCT titles in JSON beside a copy count, json_group_object
  over a grouped CTE, LIKE with NOT EXISTS, a surname extracted on both
  sides of a correlated EXISTS, a recursive list of ids joined to the
  rowid and graded on the plan, recursive bands joined to a half-open
  range, COUNT(column) in HAVING, COALESCE inside AVG, EXCEPT of Sundays,
  INTERSECT of days -- and three writable: an AFTER INSERT trigger that
  logs JSON, an UPDATE whose SET has a CASE inside a date modifier, and a
  view holding DENSE_RANK. Python, fifteen functions of one simple loop
  each over plain values.
- **Q1012-Q1026 and P281-P295** retired set. The library again (SEED
  861), two tools per SQL question in a fourth set of pairings: open loans
  split by a CASE on due_on, loan lengths banded by CASE, MAX's row with
  strftime beside it twice, a running total packed into JSON per year,
  LAG inside json_object inside json_group_array, a LIKE the NOCASE index
  can search graded on the plan, printf over ROW_NUMBER, recursive
  thresholds against a HAVING, HAVING against a scalar subquery, a top
  decile by NTILE minus the debtors, two ranked lists by UNION ALL -- and
  three writable: a trigger whose WHEN is INSTR, ALTER TABLE then an
  UPDATE from an NTILE CTE, and a DELETE reading json_each. Python,
  fifteen functions of one simple loop each over plain values.
- **Q1027-Q1041 and P296-P310** retired set. The library again (SEED
  861), two tools per SQL question with the tiers named by task: queues
  (a position by ROW_NUMBER with a wait by julianday, queue lengths
  beside an availability EXISTS, fulfilment by month of placement),
  money owed (the biggest debtors with a cumulative share, payment speed
  by CASE over a date difference, unpaid against paid by two conditional
  SUMs in HAVING), stock on the shelf (availability as a SUM of a
  two-part test, single-branch books through a bare column, condition
  shares as a JSON object), who reads what (a favourite genre by
  ROW_NUMBER over a grouped CTE, readers of every genre, loans by age
  band with never-borrowers kept) -- and three writable: a trigger that
  fulfils the oldest waiting hold on a return, an UPDATE capping a fine
  scoped through a subquery join, and an INSERT ... SELECT driven by
  HAVING and NOT EXISTS. Python, fourteen single-loop functions and
  FizzBuzz printed.
- **Q1042-Q1056 and P311-P325** retired set. The library again (SEED
  861), two tools per SQL question with the tiers named by task: late
  returns (a late rate by month under LAG, the worst offenders by a
  clamped SUM with a ranking, fines by band of days late), the branches
  compared (loans per copy ranked, branch pairs by self-join with two
  EXISTS, a manager's name by conditional MAX), authors and titles (the
  widest span of years, the commonest title words by a recursive split,
  first words shared within an author), members over time (cohorts with
  a running total and an EXISTS share, recency by CASE over a LEFT JOIN
  MAX, growth per branch by a partitioned window) -- and three writable:
  a trigger refusing a fine on a loan still out, a ROW_NUMBER CTE feeding
  an UPDATE that trims the queues, and a view made insertable by an
  INSTEAD OF trigger. Python, fifteen single-loop functions.
- **Q1057-Q1071 and P326-P340** retired set. The library again (SEED
  861), two tools per SQL question with the tiers named by task: renewals
  (a renewal rate ranked, lateness by renewal count with a conditional
  AVG, the keenest renewers by HAVING with a floating ratio), the
  catalogue (the longest book per genre through a bare column,
  publication decades with a cumulative share, cookbooks as JSON behind a
  LIKE), staff and salaries (a rank within the role beside a gap to the
  top, service bands by CASE over julianday, wage bill per copy by two
  scalar subqueries against an average), a day in the life (four counts
  by UNION ALL, the busiest hour by strftime under ROW_NUMBER, a day's
  returns with their fines by LEFT JOIN) -- and three writable: a trigger
  checking a renewal's date arithmetic, an UPDATE with a correlated
  average in SET and WHERE, and CREATE TABLE AS SELECT with an index.
  Python, fifteen single-loop functions.
- **Q1072-Q1086 and P341-P355** retired set, on a NEW schema: a city
  bike-hire scheme (6 tables, SEED 1206) replacing the library. Stations,
  bikes, members, rides, maintenance and payments: rides give intervals
  with open ends and a graph between stations, fares and subscriptions
  give money, a casual rider's NULL member_id gives a NULL that is a
  category. SQL, two tools per question in task-named tiers: the busiest
  routes by ROW_NUMBER over a two-column group, inflow against outflow by
  scalar subqueries, a zone-to-zone JSON matrix through two aliases, the
  casual share by AVG(member_id IS NULL), casual fares banded by minutes
  from julianday, free-ride shares by HAVING and AVG, rides per bike with
  never-ridden kept, open jobs with an EXISTS since the report,
  maintenance cost per thousand rides, missed subscriptions by a
  recursive calendar per member, revenue split with a running total,
  payment method by plan through two LEFT JOINs -- and three writable: a
  trigger refusing a ride on a bike already out, an UPDATE closing the
  rides still out with a CASE fare, and a view on a view. Python, fifteen
  single-loop functions.
- **Q1087-Q1101 and P356-P370** retired set, the second on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  the tools the first bike set left out: the biggest station per zone by
  SQLite's bare column beside MAX, rides per dock under DENSE_RANK, bikes
  both casual-ridden and awaiting repair by INTERSECT, riders in quartiles
  by NTILE(4) with an average fare, plans by zone as a conditional-SUM
  pivot, surnames shared within a plan by SUBSTR under GROUP BY, a bike's
  rides through its covering index graded on the plan, the bikes idle
  longest by MAX(ended_at) and julianday under a NOT EXISTS, each bike's
  busiest month by ROW_NUMBER over a grouped CTE, rides by hour with a
  cumulative share, weekday against weekend by two CASEs on strftime
  text, the longest quiet spell per station by LAG partitioned -- and
  three writable: an AFTER UPDATE trigger that prices a ride when it ends,
  a DELETE of stale repair reports by date arithmetic and EXISTS, and
  CREATE TABLE AS SELECT holding RANK. Python in three shapes: one-tool
  functions on itertools.combinations, zip(*rows), bisect_left, sum() with
  a start and sort(reverse=True); five single loops; and five over
  bike-scheme ride dicts with a None member for casual riders.
- **Q1102-Q1116 and P371-P385** retired set, replaced before it was ever
  released, the third on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  the tools the first two bike sets did not reach: speed per model from
  distance and julianday, the longest ride per station by FIRST_VALUE,
  electric bikes never needing a battery by EXCEPT, Old Mill's months to
  the end by a recursive spine under a LEFT JOIN, month-on-month change by
  LAG, the week named by a simple CASE on strftime text, riders who never
  start from home by two EXISTS, age bands by CASE over julianday with a
  scalar subquery, each member's last three rides as JSON under
  ROW_NUMBER, pay-as-you-go months dearer than the fee by HAVING, payment
  method shares by a partitioned window SUM, subscriptions from members
  who never ride by NOT EXISTS with COUNT DISTINCT -- and three writable: a
  BEFORE UPDATE trigger keeping a bike out on a ride in service, ALTER TABLE ADD
  COLUMN filled by a correlated UPDATE, and an UPSERT that retires one bike
  and adds another. Python in three shapes: one-tool functions on divmod,
  defaultdict(list), date.fromisoformat().weekday(), itertools.product and
  zip_longest; five single loops; and five over maintenance-job dicts.
- **Q1117-Q1131 and P386-P400** retired set, the fourth on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  tools no bike set had used: each bike's longest run of days by gaps and
  islands, a seven-day moving average by a ROWS frame computed before the
  filter, the first and last ride of each month by FIRST_VALUE and
  LAST_VALUE with the frame opened, the stations of a zone by GROUP_CONCAT
  with ORDER BY, districts with a zone fallback by COALESCE grouped on the
  result, fares as dollars by FORMAT over a real division, a casual share
  by FILTER, members never named on a payment by NOT EXISTS where NOT IN
  meets NULLs, the top-decile ride count by CUME_DIST with a FILTERed MIN,
  cargo bikes in arrival order through a named WINDOW, weeks labelled by
  their Monday through 'weekday 0', '-6 days', fleet age with COALESCE
  inside julianday -- and three writable: a VIRTUAL generated minutes
  column, a table whose CHECK and REFERENCES refuse three of four driver
  inserts, and a TEMP table of retired bikes feeding a DELETE of their open
  jobs. Python: one-tool functions on str.translate with maketrans,
  deque(maxlen=3), timedelta, sorted with a tuple key and isdigit; four
  single loops and a printed bar-chart program; five over payment dicts.
- **Q1132-Q1146 and P401-P415** retired set, the fifth on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  tools no bike set had used: members who have started from every station
  of their zone by relational division, a month-by-kind grid with its
  zeros by CROSS JOIN and LEFT JOIN, each station's starts and ends by
  UNION ALL, a median by ROW_NUMBER against COUNT, kilometres by division
  by 1000.0, a distance tariff in a VALUES CTE, a seven-day RANGE frame
  over julianday computed before the filter, the next ride after a repair
  by a correlated scalar subquery, the next job on a bike by LEAD, first
  names by SUBSTR with INSTR, stations that opened together by a self-join
  with <, first-month rides by a LEFT JOIN whose condition sits in ON --
  and three writable, one statement each: UPDATE ... FROM, INSERT ...
  SELECT guarded by NOT EXISTS, and a DELETE through ROW_NUMBER over the
  open jobs only. Python: fifteen functions over one list of bike dicts,
  five one-liners (a comprehension, a sum, a None guard, a guarded
  division, all()), five single loops (set union, set intersection, a
  count that breaks ties, a date span with a fallback, a derived key),
  and five in two steps (two values per key, a tuple-key sort and slice,
  count and count-if per key, bucketing, aggregate then argmax).
- **Q1147-Q1161 and P416-P430** retired set, the sixth on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  tools no bike set had used: each zone's share of all rides by
  SUM(COUNT(*)) OVER (), kilometre bands by integer division as the GROUP
  BY key, the average paid fare by AVG over NULLIF, rides during a job by
  a BETWEEN join, the second page of members by LIMIT and OFFSET, stations
  above the average station by HAVING against a nested aggregate, days
  available in the period by the two-argument MAX and MIN, words and
  letters by LENGTH and REPLACE, vowel-first names by a GLOB class, the
  first half of 2026 against 2025 by conditional sums, rebalancing moves
  by LAG of the previous end station, weekend joiners by strftime('%w')
  -- and three writable: a partial UNIQUE INDEX that refuses a second
  fare for a ride, an UPDATE whose SET holds a CASE on zone, and a
  SAVEPOINT that undoes one DELETE and keeps the one before it. Python,
  simpler by request: fifteen functions over plain values, no dicts --
  numbers (a conversion with round, a trimmed mean, the top three summed,
  the commonest value with ties to the smallest, a median by hand), text
  (a card number masked, a bike code validated, a name cut to fit, a
  plural, a surname-first name turned round) and lists (shares of a
  total, weekly totals from daily counts, names by surname, a spread with
  a guard, a percentage change with a guard).
- **Q1162-Q1176 and P431-P445** retired set, the seventh on the bike-hire
  scheme (SEED 1206). SQL, two tools per question in task-named tiers, on
  tools no bike set had used: the busiest bikes with ties kept by
  DENSE_RANK, the next page of rides by a row-value comparison, members
  who have ridden a cargo bike by EXISTS where a join counts rides, riders
  against rides by COUNT(DISTINCT), each month against the average month
  by one CTE used twice, June fares at every station by TOTAL where SUM
  gives NULL, a JSON object per station by json_group_object, fleet labels
  by printf and UPPER, each bike's job kinds by GROUP_CONCAT(DISTINCT ...
  ORDER BY), the last three days of a month by 'start of month', the
  rush hour by comparing 'HH:MM' text, riders' active spans by MAX minus
  MIN in a CTE -- and three writable: a WITH in front of a DELETE, an
  INSERT OR IGNORE that skips existing names, and an ALTER TABLE that
  renames one column and drops another. Python, plain values again on new
  constructs: numbers (a ceiling by floor division of a negative, a fare
  in tiers, a two-pass standard deviation, a fair split with the
  remainder spread, an unbroken-run check), text (an ordinal suffix, a
  slug, a clock time validated with int(), a word blanked with stars of
  its own length, a common prefix by loop) and lists (a nested
  comprehension, a rotation by two slices, a weighted average over zip, a
  moving average by windowed slices, missing ids by set difference).
- **Q1177-Q1191 and P446-P460** retired set, the eighth on the bike-hire
  scheme (SEED 1206), and the first whose SQL prompts name the tool
  without writing the statement. SQL, two tools per question in
  task-named tiers, on tools no bike set had used: the runner-up station
  per zone by NTH_VALUE with the frame opened, each bike against its
  model-mates by EXCLUDE CURRENT ROW, each member's latest ride by a
  correlated MAX, first and last names by MIN and MAX on text, the Uddins
  by COLLATE NOCASE, what rides holds by typeof, the three latest jobs
  per station by a correlated ORDER BY ... LIMIT, new riders by month
  under a running sum, surname-sharing pairs by a self-join on two
  columns, cents per kilometre as a ratio of sums, GROUP BY member_id IS
  NULL, quarters by (month + 2) / 3 -- and three writable: an INSTEAD OF
  DELETE trigger on a view that closes the job instead, a CREATE TABLE
  ... AS SELECT snapshot that avoids the two-join fan-out, and a table
  whose DEFAULTs fill in an INSERT's gaps. Python, easier by request:
  everyday tasks over plain lists and strings with no maths -- every
  position of a value, the n-th visit, what is missing with order kept,
  whether one stop came before another, words in a name; a badge name, a
  list joined with 'and', a vowel at the front, a message shouted when
  urgent, minutes as hours and minutes; a split into two lists as a
  tuple, the first and last stop, a round trip, codes tidied, ids within
  a range.
- **Q1192-Q1206 and P461-P475** retired set, the ninth on the bike-hire
  scheme (SEED 1206), prompts naming the tool but not the statement. SQL,
  two tools per question in task-named tiers, on tools no bike set had
  used: the busiest route's rides by a row value compared with a subquery,
  rides at the stations in a JSON list by json_each, June's rides by a
  half-open range where BETWEEN loses the 30th, four-letter first names by
  LIKE's underscore, subscription payments by strftime('%d'), first-week
  joiners by 'start of year', the longest ride each month by unixepoch,
  the record distance to date by a running MAX, the station two rides
  back by LAG(x, 2, 0), fare bands by a CASE whose order matters, June's
  riders against all riders by COUNT(DISTINCT CASE ...), the routes Old
  Mill's closure took away by EXCEPT on two columns -- and three
  writable: an AFTER DELETE trigger that logs the removed row, a STRICT
  table that refuses text in an integer column, and a composite-key table
  WITHOUT ROWID that refuses a repeated key. Python, everyday tasks again
  on new ground: the stop after a station, stations visited once, visits
  before a point, common stops in order, the first change; a 12-hour
  clock, a station code, a greeting by hour, a countdown in words, a ride
  summary; all the same, stops up to a station, ends swapped, the last n
  with n = 0, legs from two lists.
- **Q1207-Q1221 and P476-P490** retired set, the tenth on the bike-hire
  scheme (SEED 1206), prompts naming the tool but not the statement. SQL,
  two tools per question in task-named tiers, on tools no bike set had
  used: a battery-job flag per station by EXISTS as a column, payers
  against riders by FULL OUTER JOIN, not-round-trips with the open rides
  by IS NOT, where each bike stands among its model by PERCENT_RANK, a
  station's share of its zone and of all by two window sums, a
  one-in-a-hundred sample by %, rides by week of 2026 by strftime('%W'),
  rides on the hour by strftime('%M'), seniors by an exact age with the
  birthday adjustment, rides per dock per active day by COUNT(DISTINCT
  date), stations out of balance by ABS, first casual and member rides by
  MIN of a CASE -- and three writable: REPLACE INTO re-recording a
  payment, a table renamed with a compatibility view, and a STORED
  generated column told from VIRTUAL by pragma_table_xinfo. Python,
  everyday tasks again on new ground: the stops after a station, the run
  at the end, the halfway stop, today's visits against yesterday's, names
  starting with a vowel; a whole percentage with a guard, cents as
  dollars, surname-first names, minutes as a clock time, a bulleted list;
  the stops between two stations, legs from one list, blanks filled,
  names from a comma-separated line, a position struck out.
- **Q1222-Q1236 and P491-P505** retired set, on a NEW schema: a regional
  parcel courier (6 tables, SEED 1241) replacing the bike-hire scheme after
  ten sets. Depots, couriers, customers, parcels, scans and invoices: each
  parcel's scans are an ordered sequence inside a parent, parcels run from
  collection to delivery between two depots with the delivery NULL while
  the parcel moves, postage and monthly invoices give money, a walk-in
  sender's NULL customer_id gives a NULL that is a category, and the
  service is a category with a natural order. One depot closes part-way
  through and its customers' parcels move to the hub; some parcels are
  lost after a failed attempt. SQL, two tools per question in task-named
  tiers, prompts naming the tool but not the statement: each parcel's
  trail numbered by ROW_NUMBER partitioned, transit hours and the share
  inside 48 by julianday and AVG of a comparison, parcels with a failed
  attempt by EXISTS summed, the busiest routes by two aliases of depots
  with a tiebreak, parcels in against out by two scalar subqueries, Old
  Foundry's customers rerouted by conditional sums, walk-ins as a NULL
  category, the customers owing most by a filtered aggregate, the postage
  table recovered by a ceiling in integer arithmetic, drops per working
  day by COUNT(DISTINCT date), collections by weekday name through CASE
  on strftime text, month on month by LAG with a NULL first row -- and
  three writable: an AFTER INSERT trigger with a WHEN clause that
  completes a parcel on its delivery scan, an UPDATE surcharging June's
  heavy parcels, and a DELETE of the customers who never sent where NOT IN
  would meet the walk-ins' NULL. Python, everyday tasks in the courier's
  terms: the status before a given one, attempts before delivery, parcels
  that stayed local by zip, the n-th scan from the end, words across
  lines; a weight label, a route label, a status code as words, an
  address line with blanks skipped, whether a box fits by max(); codes
  from one depot, codes sorted by weight, overweight flags, the first and
  last date, the depots a batch mentions.
- **Q1237-Q1251 and P506-P520** retired set, the second on the
  parcel-courier scheme (SEED 1241), prompts naming the tool but not the
  statement. SQL, two tools per question in task-named tiers, on tools the
  first courier set left out: the parcels whose latest scan is a failure by
  a correlated MAX, trail lengths by an aggregate of an aggregate, the
  longest quiet spell per depot by LAG partitioned, a depot-by-month grid
  with its zeros by CROSS JOIN and LEFT JOIN, each depot's share of its
  region by a window SUM partitioned, the busiest hour per depot by
  ROW_NUMBER = 1 with a tiebreak, big senders who pay well by two
  aggregates in one HAVING, days to pay by method with the unpaid filtered
  before grouping, June's postage not yet billed by NOT EXISTS on two
  columns, courier tenure with COALESCE inside julianday, a new courier's
  first month with the condition in ON and a date modifier, the top
  courier per depot by SQLite's bare column beside MAX -- and three
  writable: a view of the lost parcels, an INSERT ... ON CONFLICT DO
  UPDATE that corrects one invoice and creates another, and a column added
  then filled by an UPDATE. Python, everyday tasks in the courier's terms:
  an adjacent pair of statuses by zip, the heaviest parcel's code by
  max() over zipped pairs, the number inside a code, trails ending in a
  delivery, the longest trail with max(default=); a billing period as
  words by list lookup, a check digit, a box label, a status badge, a
  tracking message; codes over a limit from two lists, a trail's shape
  checked, the trail since the last failure, codes sorted by their
  number, repeats flagged with a set.
- **Q1252-Q1266 and P521-P535** retired set, the third on the
  parcel-courier scheme (SEED 1241), prompts naming the tool but not the
  statement. SQL, two tools per question in task-named tiers, on tools the
  first two courier sets left out: what follows an attempt by LEAD within
  the parcel's trail, the state of the moving parcels by LAST_VALUE with
  the frame opened, scan statuses as columns by a conditional-sum pivot, a
  region-to-region matrix by json_group_object at the right grain,
  parcels leaving and entering each region by UNION ALL, customers using
  more than one depot by COUNT(DISTINCT) in HAVING, weight quartiles by
  NTILE, cents per kilogram as a ratio of sums, paid against unpaid by
  FILTER, idle days as a span minus the distinct days, parcels to date by
  a running SUM, tenure bands by a CASE with ranges -- and three writable:
  a BEFORE INSERT trigger that RAISEs on a second delivery, a VIRTUAL
  generated column of kilograms, and a TEMP table of the lost parcels
  feeding an INSERT ... SELECT of refunds. Python, everyday tasks in the
  courier's terms: index() with a start, the n-th largest, codes filtered
  by a converted part, dates before a cut-off, any trail ending lost; an
  invoice number, a summary with a plural and a price, a text bar, a CSV
  line with quoting, a masked name; well-formed codes, services in
  priority order, a trail split at a status, prefixes stripped, the latest
  delivery from paired lists.
- **Q1267-Q1281 and P536-P550** retired set, the fourth on the
  parcel-courier scheme (SEED 1241), prompts naming the tool but not the
  statement. SQL, two tools per question in task-named tiers, on tools the
  first three courier sets left out: each bike courier's longest run of
  delivery days by gaps and islands, a seven-day rolling average by a ROWS
  frame computed before the filter, a troubled trail in one cell by
  GROUP_CONCAT with ORDER BY, customers who have sent to every region by
  relational division, same-region depot pairs by a self-join with <, Old
  Foundry's months with zeros by a recursive date spine, businesses never
  billed by a LEFT JOIN anti-join, the top-decile spend by CUME_DIST with
  a FILTERed MIN, invoiced money as text by printf('$%,.2f'), the median
  weight by ROW_NUMBER against COUNT, weekend deliveries by AVG of a
  comparison on strftime('%w'), the couriers with the lowest failure rate
  by a ratio with a tiebreak -- and three writable: an UPDATE ... FROM
  moving a closed depot's customers to the hub, an AFTER UPDATE OF trigger
  with a WHEN clause that writes a scan when a parcel is delivered, and an
  INSERT ... SELECT with GROUP BY that bills June. Python, everyday tasks in
  the courier's terms: a rank by counting the heavier, the first mismatch
  by zip, room left in a van, trails mentioning a status, one depot for a
  batch; a delivery slot, the time of a stamp, a ratio in lowest terms, a
  three-line label, early or late in words; trails not lost, codes by
  depot then number, a case clash, codes split into tuples, numeric order
  checked.
- **Q1282-Q1296 and P551-P565** retired set, the fifth on the
  parcel-courier scheme (SEED 1241), prompts naming the tool but not the
  statement. SQL, two tools per question in task-named tiers, on tools the
  first four courier sets left out: customers who have sent both express
  and economy by INTERSECT, couriers who delivered in 2025 and not 2026 by
  EXCEPT, depots ranked by staff with DENSE_RANK where RANK would skip,
  June's deliveries by a half-open range where BETWEEN loses the 30th,
  parcels collected on a month's last day by 'start of month', '+1
  month', '-1 day', days on the payroll inside the period by the
  two-argument MAX and MIN, words in a customer's name by LENGTH and
  REPLACE, what postcode_area holds by typeof, parcels for a JSON list of
  depots by json_each, depots above the average by HAVING against a
  nested aggregate, a lorry-driver flag by EXISTS as a column, June
  postage at every depot by TOTAL where SUM gives NULL -- and three
  writable: a partial UNIQUE INDEX allowing one delivery scan per parcel,
  an UPDATE whose SET holds a CASE on region, and an AFTER DELETE trigger
  logging written-off invoices. Python, everyday tasks in the courier's
  terms: times in a half-open window, a code found by next() with a
  default, a strict majority, the size of an intersection, converted
  parts summed; a signed percentage, minutes between clock times, a
  weight band label, a dotted price line, a date reordered; repeats
  dropped ignoring case, a flat list paired up by stepped slices, a code
  moved to the front, strictly rising weights, a trail padded out.
- **Q1297-Q1311 and P566-P580** retired set, the sixth on the
  parcel-courier scheme (SEED 1241), and the first with SIX writable
  questions: nine that read, three that change rows, three procedures.
  Prompts name the tool but not the statement. SQL, two tools per question
  in task-named tiers, on tools the first five courier sets left out:
  businesses whose name ends in Supplies by LIKE with one wildcard,
  surnames by INSTR and SUBSTR, postcode towns by RTRIM with a character
  list, days after a depot's first hire by FIRST_VALUE, each region's
  share of postage by SUM(SUM()) OVER (), June's top sender per depot with
  ties by RANK, the weight surcharge against an inline VALUES price list,
  parcel 1's route matched as a row value, depots touched at either end
  by UNION. Changing rows: an UPDATE with SET (paid_on, method) = (...)
  for customers named by a subquery, an INSERT OR IGNORE that leaves
  existing invoices alone where OR REPLACE would overwrite them, a DELETE
  keeping each parcel's first failed scan by NOT IN a grouped MIN.
  Procedures, since SQLite has no CREATE PROCEDURE: three UPDATEs closing
  Southfield inside BEGIN ... COMMIT, proved by a ROLLBACK the question
  issues afterwards; lost parcels archived by CREATE TABLE ... AS, then
  their scans deleted, then the parcels, where the archive has to be the
  list because the scans no longer are; and a view with an INSTEAD OF
  INSERT trigger that updates the parcel and writes its delivery scan.
  Python, everyday tasks in the courier's terms: the longest word by max
  with a key, changes counted by zip, the most common code, the lowest
  free bay, matching positions; a line cut to fit, ordinals, a numbered
  list by enumerate, initials, a postcode's letters by rstrip; two lists
  interleaved, a value replaced throughout, the next name on a rota
  wrapping round, a sort ignoring case, the same load in any order.
- **Q1312-Q1326 and P581-P595** retired set, the seventh on the
  parcel-courier scheme (SEED 1241), nine reading and six writable as in
  the sixth, prompts naming the tool but not the statement. SQL, two tools
  per question in task-named tiers, on tools the first six courier sets
  left out: hires beside leavers per depot by a FULL OUTER JOIN of two
  grouped subqueries, business postage beside invoiced money by
  aggregating each before the join, each depot's newest courier by a
  correlated ORDER BY ... LIMIT 1, parcels per quarter by (month + 2) / 3,
  June by weeks labelled with their Monday through 'weekday 0', '-6
  days', senders by the month of their first parcel, parcels over double
  their own service's average by AVG ... OVER (PARTITION BY), customers
  with every invoice paid by HAVING COUNT(*) = COUNT(paid_on), customers
  with one payment method by MIN = MAX. Changing rows: a depot cloned by
  INSERT ... SELECT with two literals, each depot's longest-serving
  current bike courier promoted by an UPDATE reading ROW_NUMBER from a
  subquery, unpaid single-parcel invoices deleted by (customer_id,
  period) IN a grouped subquery. Procedures: Northgate and Moorside swap
  couriers with a TEMP table holding one side; customers 67 and 201
  merged -- parcels repointed, the earlier joined_on kept, the duplicate
  deleted, in that order, proved by a ROLLBACK afterwards; and a
  depot_load table created, filled from history and kept current by an
  AFTER INSERT trigger. Python, everyday tasks in the courier's terms:
  spacing tidied by split and join, a first letter capitalised by
  slices, digits kept by isdigit, text between brackets by find, a
  heading underlined; startswith a tuple, a search ignoring case, a clock
  time validated, the last position of a value, any blank field; a text
  range expanded, pairs unzipped into two lists, two lists merged without
  repeats, a value removed everywhere, every nth item by a stepped
  slice.
- **Q1327-Q1341 and P596-P610** retired set, the eighth and last on the
  parcel-courier scheme (SEED 1241), nine reading and six writable,
  prompts naming the tool but not the statement. SQL, two tools per
  question in task-named tiers, on tools the first seven courier sets left
  out: four-letter first names by LIKE '____ %', postcode areas ending in
  two digits by GLOB '*[0-9][0-9]', reminder references by printf('%05d')
  and ||, record months by MAX over ROWS BETWEEN UNBOUNDED PRECEDING AND 1
  PRECEDING, each month against the same month a year earlier by LAG(n,
  12), customers with a namesake by COUNT(*) OVER (PARTITION BY name),
  fourth to sixth place by LIMIT 3 OFFSET 3, completed years of service
  by a year difference less an 'MM-DD' comparison, customers at or above
  six levels by a join on >= to a VALUES list. Changing rows: two
  couriers inserted in one VALUES with the depot looked up by a scalar
  subquery, bays reset to four per current courier by a correlated
  subquery in SET, old trails thinned by a DELETE with NOT IN where OR
  would delete everything. Procedures: invoices rebuilt to add CHECK
  (paid_on >= issued_on) by create, copy, drop, rename, tested by three
  inserts of which the old UNIQUE must still refuse one; Riverside opened
  and given Docklands' lorry drivers and LE customers through
  last_insert_rowid(), proved by a ROLLBACK afterwards; and a BEFORE
  DELETE trigger on parcels that records the scan count and then deletes
  the scans, in that order. Python, everyday tasks in the courier's terms:
  codes compared after strip and lower, a leading house number as an int,
  an ending cut by a slice where rstrip strips characters, all but the
  last four masked, a letter counted in either case; a safe int with a
  fallback, a clamp by min and max, a thousands separator, hourly slots
  from a range, a weekend test after normalising; chunks of n, a list
  halved with the extra to the front, an insert after a value, all()
  against an allowed list, numbers right-aligned to the widest.
- **Q1342-Q1356 and P611-P625** retired set, on a NEW schema: a small
  group of hotels (7 tables, SEED 1356) replacing the parcel courier after
  eight sets. Eight hotels in four towns, one that closes and one that
  opens during the data; rooms with a list price; guests with a NULL tier
  and a NULL email; bookings as half-open date ranges with a status
  (booked, stayed, cancelled, no_show), an agreed rate and a channel;
  charges for extras; payments in which a negative amount is a refund;
  reviews, at most one per booking. Cancelled bookings keep their dates and
  some of their nights are sold again, so two bookings for a room may
  overlap but never two live ones. Nine reading and six writable, prompts
  naming the tool but not the statement. SQL, the central tools asked on
  new tables: rooms and list prices per hotel, guests who never booked by
  LEFT JOIN, room-nights by julianday, the house on New Year's Eve by
  check_in <= d AND check_out > d, lead time per channel with date() on
  the timestamp, cancelled bookings re-let by an overlap inside EXISTS,
  takings and refunds by CASE in SUM, average extras with COALESCE on a
  LEFT JOIN to an aggregate, reviews per stay by COUNT(column). Changing
  rows: a gala dinner charged per head to every booking in the house by
  INSERT ... SELECT, guests with a hundred nights made gold by an UPDATE
  fed from GROUP BY ... HAVING, never-booked guests from before 2023
  deleted by NOT EXISTS. Procedures: booking 13638 cancelled and its
  deposit refunded as a negative payment in one transaction, proved by a
  ROLLBACK; booking 11988 split at a room move, the new row copied before
  the old one is shortened; and a BEFORE INSERT trigger with RAISE(ABORT)
  that refuses a booking overlapping a live one, tested by three inserts.
  Python, everyday tasks in the hotel's terms, with datetime for the
  first time: nights between two dates, a date so many nights on, the
  weekday by a list lookup, every night of a stay, two ranges colliding;
  a bill split to the cent, adults and children counted, guests on one
  line, the shape of an email address, a list cut short with a count;
  the floor from a room number by a slice from the end, the next type up
  stopping at the top, odd-numbered rooms, a list of lists flattened by
  extend, two positions swapped by a paired assignment.
- **Q1357-Q1371 and P626-P640** retired set, the second on the hotel
  schema. Ten SQL questions on tools new to these tables and five that
  return to what the first set found hard. Reading: the two dearest rooms
  of each hotel by RANK with ties sharing a place, rooms free for
  2026-07-10 to 07-14 by NOT EXISTS over an overlap, every room at
  Fellfoot Inn with its stays in a week by a LEFT JOIN whose conditions
  sit in the ON, the days between guest 306's stays by LAG, guests banded
  by number of stays with a CTE grouped twice, guests who stayed in 2025
  and have no live booking since by EXISTS and NOT EXISTS, discounts per
  channel as SUM of gap times nights, extras and payments per hotel
  without the fan-out of joining both, monthly takings for 2025 with a
  running total by SUM(SUM()) OVER. Changing rows: two reviews upserted
  with ON CONFLICT (booking_id) DO UPDATE, Spa Gardens' list prices reset
  to each room's own average rate by a correlated subquery, all but the
  latest review per guest and hotel deleted by ROW_NUMBER. Procedures:
  guests 1218 and 1425 merged in the order foreign keys allow, proved by
  a ROLLBACK; booking 15170 shortened and then settled by a payment
  computed in the INSERT; and a rate_log table filled by an AFTER UPDATE
  OF trigger with a WHEN clause, tested by three updates. Python,
  everyday tasks in the hotel's terms: a running bill, weeks and nights
  by divmod, rooms needed by rounding up, every seventh night free, a
  budget counted night by night; a request split by partition, a
  greeting with or as a fallback, a name capitalised word by word, money
  text to cents without float, numbers joined after str; every position
  of a value by enumerate, a rota rotated with a remainder, door numbers
  by nested loops, a list reversed into a new one, pairs unpacked and
  summed.
- **Q1372-Q1386 and P641-P655** retired set, the third on the hotel
  schema. Ten SQL questions on tools new to these tables and five that
  return to what the second set found hard. Reading: rooms more than a
  quarter above their own hotel's average by AVG OVER a partition, each
  guest's first stay at each hotel by ROW_NUMBER partitioned by guest
  and hotel and then counted by channel, Abbey Steps' last ten nights
  from a recursive CTE of dates outer-joined to the bookings, email
  domains by instr and substr with members counted beside them, stays
  extended by a second booking found with a self-join, the 71 guests
  who have stayed at every hotel by COUNT(DISTINCT) against a counted
  subquery, arrivals by weekday with strftime, each channel's share of
  2025 room revenue by SUM(SUM()) OVER (), and the bill for booking
  15410 in twelve lines by UNION ALL. Changing rows: Fellfoot Inn's
  prices raised by kind with a CASE in the SET, Station House's future
  rates capped at the list price by UPDATE ... FROM, payments of
  bookings that net to zero deleted by GROUP BY and HAVING. Procedures:
  a bills view and the night audit that inserts 79 payments from it;
  Abbey Steps' cancelled and no-show bookings and their payments
  archived by CREATE TABLE ... AS SELECT and deleted children first,
  proved by a ROLLBACK; and an extras_totals table filled from charges
  and kept right by an AFTER INSERT trigger holding an upsert, tested
  by four inserts. Python, everyday tasks in the hotel's terms: night
  or nights, cents written as money with padding, a late check-out
  charged by bands, the position of the longest stay, every balance
  settled; a surname-first name turned round, initials, a key-card code
  with zfill, a yes typed any way, a whole word counted in a note; the
  last n of a log including none, rooms not in another list, repeats
  dropped in order, two lists zipped into lines, a list cut into tables
  of n.
- **Q1387-Q1401 and P656-P670** retired set, the fourth and last on the hotel
  schema. Ten SQL questions that return to what the third set found hard
  and five on tools new to these tables. Reading: interchangeable rooms
  by a self-join that lists each of 84 pairs once, rooms with fewer than
  two arrivals in February 2026 by an outer join and HAVING on
  COUNT(column), the dearest let of each room at Fellfoot Inn by a row
  value in a two-column subquery, two bookings held for one day by a
  self-join with a status for each alias, the five guests faithful to
  one hotel by two tests in one HAVING, guests of both Keswick hotels
  but not Spa Gardens by INTERSECT and EXCEPT, the sixteen stays whose
  extras were more than twice the room by a sum in HAVING, a
  three-month moving average of room revenue by ROWS BETWEEN, and 2026
  against 2025 month by month from a CTE joined to itself. Changing
  rows: gold members' 2026 parking at Spa Gardens deleted from charges
  by way of bookings, guests and rooms; guests of seven hotels made
  silver without touching existing members; Lakeside Lodge's bookings
  that overlap a fortnight's closure cancelled, status and timestamp
  together. Procedures: a last_stay column added to guests, filled by a
  correlated subquery and used to shorten the mailing list, NULLs
  included; a hotel_scores view and two UPDATEs of stars that read it;
  and a duplicate email cleared so that a unique index can be made,
  with a partial unique index to stop two live bookings of one room on
  one day, both proved by six statements of which three are refused.
  Python, everyday tasks in the hotel's terms: a clock time as minutes,
  a percentage off in whole cents, a countdown with range, the first
  amount over a limit, differences between meter readings; spaces
  tidied with split and join, a label cut to a width, a digit anywhere
  in a text, a range of rooms written as text, names joined with commas
  and an 'and'; a place in a queue, the three best scores, whether a
  list is in order, one column from a list of rows, the longest run of
  nights let.
- **Q1402-Q1416 and P671-P685** retired set, on a NEW schema: a small
  group of veterinary clinics (7 tables, SEED 1416) replacing the hotels
  after four sets. Six clinics, one that closes and one that opens during
  the data; 25 vets, each but a partner reporting to another vet, up to
  three steps below the partner; owners with a NULL plan and a NULL email;
  pets with a species, a NULL insurer, a NULL microchip and a NULL
  died_on; appointments as half-open ranges of time in a vet's diary with
  a status (booked, attended, cancelled, no_show) and sometimes a weight;
  treatments as bill lines of a quantity and a unit price; payments in
  which a negative amount is a refund and an insurer pays weeks later.
  Cancelled appointments keep their times and some are given away again,
  and 72 pairs of live appointments really do clash. Nine reading and six
  writable, prompts naming the tool but not the statement. Reading: each
  vet beside the vet they report to by a self-join kept whole with LEFT
  JOIN, everyone under one partner by a recursive CTE, the 72 clashes by
  a self-join with the overlap test, owners none of whose pets has been
  seen by NOT EXISTS with a join inside, households of three living pets
  of three species by WHERE and a two-part HAVING, a puppy's gains from
  weigh-in to weigh-in by LAG, what each clinic billed in 2026 by SUM of
  qty times unit_cents down four tables, September's unsettled bills by
  two CTE sums with a LEFT JOIN and COALESCE, and the length of a visit
  by strftime seconds. Changing rows: plus-plan owners' 2026 microchip
  lines deleted from treatments by way of appointments, pets and owners;
  seven bookings of dead pets cancelled with an exact timestamp and their
  history left alone; a fee inserted for each of September's 36 no-shows
  with a CASE and a half-open month. Procedures: a bills view and 138
  Petsure payments inserted from it; a BEFORE INSERT trigger with RAISE
  that refuses an overlapping live appointment, tested by six inserts;
  and one owner's payments, treatments, appointments, pets and own row
  deleted children first in a transaction, proved by a ROLLBACK. Python,
  everyday tasks in a vet's terms: grams as kilos to two places, minutes
  added to a clock time, the last weight that is not None, a bill from
  quantity times price, a guarded percentage; a microchip number
  checked, the last word of a name, a capital first letter with the rest
  untouched, a or an, the text between brackets; the longest name by a
  key, minutes from pairs of times, enumerate from one, turns with %,
  the latest matching row.
- **Q1417-Q1431 and P686-P700** retired set, the second on the vet-clinic
  schema. Ten SQL questions on tools new to these tables and five that
  return to what the first set needed hints on. Reading: the two busiest
  vets at each clinic by RANK partitioned by clinic over a grouped query,
  the five vets with no attended appointment in September 2026 by a LEFT
  JOIN with its conditions in the ON and IS NULL, the four appointments a
  power cut at Hillcrest interrupted by the overlap test, chipped and
  insured by species with COUNT(column) and 100.0, an owner's four pets
  on one line by GROUP_CONCAT with an ORDER BY inside, living dogs in
  three age bands by CASE, one week at Riverside day by day with both
  ends of the timestamp range closed, Old Forge's billing with a running
  total, and the seven owners billed over 400,000 cents in 2026 by a sum
  in HAVING grouped by owner. Changing rows: Petsure and Tailwind swapped
  for Settle's pets by CASE in one UPDATE; a clinic moved and a clinic
  added by INSERT ... ON CONFLICT (name) DO UPDATE; fourteen follow-up
  appointments inserted two weeks after surgery, seven columns by
  position with strftime modifiers. Procedures: an AFTER UPDATE OF
  status trigger that refunds whatever was paid when a booking is
  cancelled 48 hours ahead, tested by five cancellations; a last_seen
  column added to pets, filled by a correlated subquery and kept right
  by an AFTER INSERT trigger that never moves it backwards, tested by
  four inserts; and a sick vet's four bookings moved to a colleague
  where she is free and cancelled where she is not, in one transaction
  proved by a ROLLBACK. Python, everyday tasks in a vet's terms: a price
  rounded to the nearest 50, a count past a limit, the negatives of a
  list added up, the digits of a text added up, a while loop that
  counts; a blank note, a title underlined, digits kept from a phone
  number, startswith with a tuple, a date's parts rearranged; items
  sorted into two lists, one item moved to the front, a total for each
  inner list, a slice with a step, the row with the smallest value.
- **Q1432-Q1446 and P701-P715** current set, the third on the vet-clinic
  schema. Ten SQL questions on tools new to these tables and five that
  return to what the second set needed hints on. Reading: the free time
  after each of a vet's appointments by LEAD and seconds, Hillcrest's
  attended appointments by hour of the day with strftime and three
  conditions, hirings and leavings as one list by UNION ALL, each living
  rabbit's latest weight by ROW_NUMBER descending, owners of a dog and a
  cat but no rabbit by INTERSECT and EXCEPT, how many pets came once,
  twice, up to twelve times by a grouped query grouped again, each
  reason's share of 2026's billing by SUM(SUM()) OVER (), Riverside's
  monthly visits with a three-month moving average by ROWS BETWEEN, and
  the till on the last day by sums that count one sign each. Changing
  rows: a vet's booked morning moved an hour later, start and end, in the
  table's format; owners with fourteen attended visits and no plan put
  on basic by UPDATE ... FROM a grouped subquery; the seventeen owners
  with no pet registered before 2021 deleted by NOT EXISTS and a date.
  Procedures: ten owners entered twice merged through a dupes table made
  by CREATE TABLE ... AS SELECT from a self-join, their fourteen pets
  moved and the duplicates deleted; a BEFORE DELETE trigger on
  appointments that deletes the row's treatments and payments first,
  tested by five deletions; and Riverside's five afternoon bookings moved
  four days on before one vet's five bookings on that day are cancelled,
  in one transaction proved by a ROLLBACK. Python, everyday tasks in a
  vet's terms: two results as a list, minutes as hours and minutes, and
  with or, a subtraction that stops at zero, kilos as text to whole
  grams with round; an initial and the last word, the first n words, a
  whole word replaced, endswith after strip, the lines that are not
  blank; a list without one position, sorted twice for ties, a column
  from the rows that match, range with a step and the right stop, a
  clash between neighbours in a list of pairs.
