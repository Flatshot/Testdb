"""Python practice exercises: fifteen everyday functions over plain values.

The forty-sixth Python set, at the easy level of the last sixteen -- no
statistics, no dicts, nothing to import -- and the second in a vet's
terms. Counting and money: a price rounded to the nearest 50 cents, the
pets overdue a booster, the refunds in a list of payments, the digits of
a chip number added up, the weeks a diet will take. Text on the screen:
a note that is blank, a title underlined, a phone number stripped to its
digits, a name that begins with Dr, a date turned round for a letter.
Lists and rows: pets sorted into two piles, a name moved to the front of
a queue, each day's takings from a list of lists, every other day of a
rota, the youngest animal in a list of rows.

Every question is a `kind="function"`: the editor defines a function named
`func`. Run calls it once per case in `cases` and shows each call and its
result; Check compares each result with the reference function's. Values
are compared, not their printed form, but the container type counts, so a
tuple is not a list, and 0 is not False.

Every question carries a `trap`: a wrong answer a beginner is likely to
write, which check_questions.py proves the grader rejects. The `note` is
shown when the answer is right, and says what the trap would have got wrong.

The code runs in a separate interpreter with a time limit (see pyrun.py).
"""

import pyrun

EXERCISES = [
    # ============================================== 1 Counting and money
    dict(
        id=1, ledger="P686", concept="PY3 round to the nearest 50", tier="1 - Counting and money",
        title="Prices end in 00 or 50", kind="function",
        func="round_to_50",
        cases=[(4830,), (4820,), (4825,), (4800,), (20,), (4874,), (4875,)],
        prompt=(
            "The clinics price everything to the nearest 50 cents."
            " Write a function `round_to_50(cents)` that takes a"
            " whole number of cents, never negative, and returns the"
            " nearest multiple of 50; an amount exactly half way"
            " between two goes UP. Whole numbers only: add half of"
            " 50, then use // to count how many whole fifties fit,"
            " and multiply back.\n\n"
            "  round_to_50(4830) -> 4850\n"
            "  round_to_50(4820) -> 4800\n"
            "  round_to_50(4825) -> 4850\n\n"
            "Return: an int."
        ),
        solution=("def round_to_50(cents):\n"
                  "    return (cents + 25) // 50 * 50\n"),
        trap=("def round_to_50(cents):\n"
              "    return cents // 50 * 50\n"),
        note="cents // 50 counts the whole fifties in the amount and"
             " * 50 turns the count back into cents, which always"
             " rounds DOWN: the trap sends 4830 to 4800 and 4875 to"
             " 4850. Adding 25 first pushes anything in the upper"
             " half of a step over the next boundary, so the same"
             " floor division now lands on the NEAREST fifty, and"
             " 4825 goes up because 4850 // 50 is 97. It works for"
             " any step: add half the step, floor-divide by it,"
             " multiply back. No float ever appears, so there is"
             " nothing to turn back into an int and no 4850.0.",
    ),
    dict(
        id=2, ledger="P687", concept="PY4 count the items past a limit", tier="1 - Counting and money",
        title="How many are overdue?", kind="function",
        func="count_overdue",
        cases=[([400, 365, 30, 500], 365), ([10, 20], 365), ([], 365), ([366], 365), ([365, 365], 365),
               ([90, 91, 92], 90)],
        prompt=(
            "For each pet the system knows how many days it is since"
            " its last booster. Write a function"
            " `count_overdue(days, limit)` that returns how many of"
            " the numbers in the list are MORE than the limit. A pet"
            " exactly at the limit is not overdue yet. A counter"
            " that starts at 0 and goes up by one each time the test"
            " passes.\n\n"
            "  count_overdue([400, 365, 30, 500], 365) -> 2\n"
            "  count_overdue([], 365) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def count_overdue(days, limit):\n"
                  "    n = 0\n"
                  "    for d in days:\n"
                  "        if d > limit:\n"
                  "            n += 1\n"
                  "    return n\n"),
        trap=("def count_overdue(days, limit):\n"
              "    n = 0\n"
              "    for d in days:\n"
              "        if d >= limit:\n"
              "            n += 1\n"
              "    return n\n"),
        note="The counter pattern: start at 0, look at every item,"
             " add one when it passes. All of the question is in the"
             " comparison. 'More than' is >, and the trap's >= also"
             " counts the pet that is exactly 365 days on -- due"
             " today, not overdue -- so the first list gives 3. It is"
             " right for every list that has nobody on the line,"
             " which is why the example to try is the one with a 365"
             " in it. sum(d > limit for d in days) is the same count"
             " in one line, because True adds up as 1. In SQL this"
             " is COUNT(*) with a WHERE.",
    ),
    dict(
        id=3, ledger="P688", concept="PY4 add up only the negatives", tier="1 - Counting and money",
        title="How much was given back?", kind="function",
        func="refunds_total",
        cases=[([5000, -5000, 12000, -1200],), ([4800, 2200],), ([],), ([-300],), ([100, -40, -60, 100],)],
        prompt=(
            "Payments are amounts in cents, and a refund is a"
            " NEGATIVE amount. Write a function"
            " `refunds_total(payments)` that returns the total"
            " refunded as a POSITIVE number: add up the negative"
            " amounts only, and turn the answer round. No refunds, or"
            " no payments at all, gives 0.\n\n"
            "  refunds_total([5000, -5000, 12000, -1200]) -> 6200\n"
            "  refunds_total([4800, 2200]) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def refunds_total(payments):\n"
                  "    total = 0\n"
                  "    for p in payments:\n"
                  "        if p < 0:\n"
                  "            total += p\n"
                  "    return -total\n"),
        trap=("def refunds_total(payments):\n"
              "    return abs(sum(payments))\n"),
        note="A running total that only some items are allowed to"
             " join: the if lets the negatives in, and the minus sign"
             " at the end turns -6200 into 6200. The trap adds"
             " EVERYTHING and then removes the sign: the payments and"
             " refunds net off to 10,800, which is what the till"
             " kept, not what it gave back. Filtering has to happen"
             " before the adding; no amount of tidying afterwards can"
             " separate two things that have already been summed"
             " together. In SQL it is SUM(CASE WHEN amount_cents < 0"
             " THEN -amount_cents ELSE 0 END), the same filter"
             " written inside the sum.",
    ),
    dict(
        id=4, ledger="P689", concept="PY4 add up the digits of a text", tier="1 - Counting and money",
        title="The digits of a chip number, added up", kind="function",
        func="digit_sum",
        cases=[("982000123456789",), ("0000",), ("",), ("9",), ("123",), ("505050",)],
        prompt=(
            "A simple check on a mistyped microchip number is to add"
            " up its digits. Write a function `digit_sum(code)` that"
            " takes a text made only of digits and returns the sum of"
            " them: for '123' that is 1 + 2 + 3. An empty text gives"
            " 0. A for loop over a string hands over one character at"
            " a time, and each character is still text until int"
            " makes it a number.\n\n"
            "  digit_sum('123') -> 6\n"
            "  digit_sum('982000123456789') -> 64\n\n"
            "Return: an int."
        ),
        solution=("def digit_sum(code):\n"
                  "    total = 0\n"
                  "    for ch in code:\n"
                  "        total += int(ch)\n"
                  "    return total\n"),
        trap=("def digit_sum(code):\n"
              "    total = \"\"\n"
              "    for ch in code:\n"
              "        total += ch\n"
              "    return total\n"),
        note="Looping over a string gives its characters one by one,"
             " and int('7') is the number 7. The total starts as the"
             " NUMBER 0 and each digit is converted before it is"
             " added. The trap starts with an empty string and adds"
             " the characters as they are: for text, + means 'put"
             " next to', so it rebuilds '123' and returns the string"
             " it was given. Nothing fails. What + does depends"
             " entirely on what is either side of it, which is why"
             " the starting value of a total -- 0 or '' or [] -- is"
             " a decision, not a formality. int(code) would be the"
             " whole number 123, a third thing again.",
    ),
    dict(
        id=5, ledger="P690", concept="PY4 a while loop that counts", tier="1 - Counting and money",
        title="How many weeks on the diet?", kind="function",
        func="weeks_to_target",
        cases=[(5200, 4500, 200), (4500, 4500, 200), (4000, 4500, 100), (4600, 4500, 250), (9000, 8000, 500),
               (4700, 4500, 200)],
        prompt=(
            "An overweight cat is put on a diet and loses the same"
            " number of grams every week. Write a function"
            " `weeks_to_target(weight, target, loss)` that returns"
            " how many whole weeks it takes until the weight is AT OR"
            " BELOW the target. A cat already at or below it needs 0"
            " weeks. loss is more than 0. A while loop repeats for as"
            " long as its test is true: take a week's loss off,"
            " count the week, and test again.\n\n"
            "  weeks_to_target(5200, 4500, 200) -> 4\n"
            "  weeks_to_target(4500, 4500, 200) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def weeks_to_target(weight, target, loss):\n"
                  "    weeks = 0\n"
                  "    while weight > target:\n"
                  "        weight -= loss\n"
                  "        weeks += 1\n"
                  "    return weeks\n"),
        trap=("def weeks_to_target(weight, target, loss):\n"
              "    weeks = 0\n"
              "    while weight >= target:\n"
              "        weight -= loss\n"
              "        weeks += 1\n"
              "    return weeks\n"),
        note="A for loop walks through something that already"
             " exists; a while loop keeps going until something"
             " becomes true, and nobody knows in advance how many"
             " turns that takes. The test is 'still above the"
             " target', checked BEFORE each week, so a cat already"
             " there does no weeks. The trap goes on while the weight"
             " is at or above the target and so dieting continues for"
             " a week after the target has been reached: 1 week for"
             " the cat that started on it, and 3 where 9,000 to 8,000"
             " at 500 a week is 2. Every while loop needs something"
             " inside it that moves towards the exit -- here weight"
             " -= loss -- or it never stops.",
    ),
    # ================================================ 2 Text on the screen
    dict(
        id=6, ledger="P691", concept="PY3 empty, or nothing but spaces", tier="2 - Text on the screen",
        title="Is the note blank?", kind="function",
        func="is_blank",
        cases=[("",), ("   ",), ("x",), (" recheck ",), ("\t",), ("0",)],
        prompt=(
            "The form will not save a visit with a blank note. Write"
            " a function `is_blank(note)` that returns True when the"
            " note is empty OR is made of nothing but spaces and"
            " tabs, and False when it has any other character in it,"
            " a single '0' included. strip removes the white space"
            " from both ends; think about what is left of a note"
            " that was all white space.\n\n"
            "  is_blank('   ') -> True\n"
            "  is_blank(' recheck ') -> False\n\n"
            "Return: a bool."
        ),
        solution=("def is_blank(note):\n"
                  "    return note.strip() == \"\"\n"),
        trap=("def is_blank(note):\n"
              "    return note == \"\"\n"),
        note="strip() takes the white space off both ends, and if the"
             " note was nothing but white space there is no middle,"
             " so what is left is the empty string. Comparing THAT"
             " with \"\" covers both kinds of blank. The trap compares"
             " the note as it was typed, and three spaces are not the"
             " empty string: a note that looks empty on the screen is"
             " saved as if it said something. `not note.strip()` does"
             " the same job, because an empty string counts as false;"
             " the '0' case is there to show that this is about being"
             " EMPTY, and the text '0' is not empty. SQL has the same"
             " trap with '' and NULL and ' '.",
    ),
    dict(
        id=7, ledger="P692", concept="PY3 a line of dashes as long as a title", tier="2 - Text on the screen",
        title="A title with a line under it", kind="function",
        func="underline",
        cases=[("Vaccinations",), ("Riverside Vets",), ("",), ("X",), ("Bills: 2026",)],
        prompt=(
            "Printed reports put a row of dashes under each heading,"
            " exactly as long as the heading. Write a function"
            " `underline(title)` that returns the title, a newline"
            " character, and then one '-' for every character of the"
            " title. A string can be multiplied by a number, and len"
            " gives the number.\n\n"
            "  underline('Bella') -> 'Bella\\n-----'\n"
            "  underline('X') -> 'X\\n-'\n\n"
            "Return: a string."
        ),
        solution=("def underline(title):\n"
                  "    return title + \"\\n\" + \"-\" * len(title)\n"),
        trap=("def underline(title):\n"
              "    return title + \"\\n\" + \"-\" * 10\n"),
        note="\"-\" * 5 is '-----': multiplying a string repeats it."
             " len(title) makes the line exactly as long as the"
             " heading, whatever the heading is, and \"\\n\" is one"
             " character, the line break, written as two inside the"
             " quotes. The trap decides the line is ten dashes and"
             " looks right for any title about ten letters long. A"
             " number typed into the code that ought to come from"
             " the data is the commonest way for a function to work"
             " on the example and nowhere else. An empty title gives"
             " an empty line under it: \"-\" * 0 is ''.",
    ),
    dict(
        id=8, ledger="P693", concept="PY4 keep only the digits", tier="2 - Text on the screen",
        title="A phone number, digits only", kind="function",
        func="digits_only",
        cases=[("01756 123-456",), ("(01423) 55 66 77",), ("",), ("no number",), ("+44 1756 123456",),
               ("07700900123",)],
        prompt=(
            "Owners type their phone numbers with spaces, hyphens,"
            " brackets and plus signs. Write a function"
            " `digits_only(phone)` that returns a string holding only"
            " the digits, in their original order, and '' if there"
            " are none. Build the answer one character at a time,"
            " keeping a character only if it is a digit.\n\n"
            "  digits_only('01756 123-456') -> '01756123456'\n"
            "  digits_only('(01423) 55 66 77') -> '01423556677'\n\n"
            "Return: a string."
        ),
        solution=("def digits_only(phone):\n"
                  "    out = \"\"\n"
                  "    for ch in phone:\n"
                  "        if ch.isdigit():\n"
                  "            out += ch\n"
                  "    return out\n"),
        trap=("def digits_only(phone):\n"
              "    return phone.replace(\" \", \"\").replace(\"-\", \"\")\n"),
        note="The loop says what to KEEP: a character joins the"
             " answer only if isdigit says yes, so anything else is"
             " dropped without having to be named. The trap says what"
             " to REMOVE, spaces and hyphens, and is right until an"
             " owner types something nobody thought of: the brackets"
             " in '(01423)' and the plus in '+44' sail through. A"
             " list of things to throw away is never finished; a"
             " rule for what to keep is. The answer stays a string"
             " on purpose -- as a number, 01756 would lose the zero"
             " it starts with. \"\".join(ch for ch in phone if"
             " ch.isdigit()) is the loop on one line.",
    ),
    dict(
        id=9, ledger="P694", concept="PY3 does the text start with a title", tier="2 - Text on the screen",
        title="Is that one of the vets?", kind="function",
        func="is_doctor",
        cases=[("Dr Priya Chandra",), ("dr. owen driscoll",), ("Andrew Farrow",), ("Mr Drummond",),
               ("DR Evans",), ("",), ("Drew Nowak",)],
        prompt=(
            "Staff names are typed with a title. Write a function"
            " `is_doctor(name)` that returns True when the name"
            " BEGINS with 'Dr' followed by a space or by a full stop"
            " -- in capitals or not -- and False otherwise. 'Andrew'"
            " has the letters d-r inside it, and 'Drew' begins with"
            " them, and neither is a doctor. A string's startswith"
            " method tests the beginning, and it accepts a tuple of"
            " several beginnings to try.\n\n"
            "  is_doctor('Dr Priya Chandra') -> True\n"
            "  is_doctor('Andrew Farrow') -> False\n\n"
            "Return: a bool."
        ),
        solution=("def is_doctor(name):\n"
                  "    return name.lower().startswith((\"dr \", \"dr.\"))\n"),
        trap=("def is_doctor(name):\n"
              "    return \"dr\" in name.lower()\n"),
        note="startswith looks only at the beginning, and given a"
             " tuple it is true if the text begins with ANY of them."
             " The third character does the real work: 'dr ' and"
             " 'dr.' are titles, while 'Drew' begins with d-r and"
             " carries on as a name. Lower-casing first lets 'DR' and"
             " 'dr.' through. The trap asks whether d-r appears"
             " anywhere at all, and finds a doctor in Andrew, in Mr"
             " Drummond and in Drew. `in` on text means 'somewhere"
             " inside', which is almost never the question when the"
             " thing wanted has a place -- the start, the end, a"
             " whole word. In SQL it is LIKE 'dr %' against LIKE"
             " '%dr%'.",
    ),
    dict(
        id=10, ledger="P695", concept="PY3 rearrange the parts of a date", tier="2 - Text on the screen",
        title="A date the way letters write it", kind="function",
        func="uk_date",
        cases=[("2026-09-30",), ("2025-01-07",), ("2026-12-25",), ("2024-02-29",)],
        prompt=(
            "The database writes dates as year, month, day with"
            " hyphens; letters to owners write day, month, year with"
            " slashes. Write a function `uk_date(iso)` that turns"
            " 'YYYY-MM-DD' into 'DD/MM/YYYY'. The digits stay exactly"
            " as they are, leading zeros and all; only the order of"
            " the three parts and the separator change. split cuts"
            " the text into its parts.\n\n"
            "  uk_date('2026-09-30') -> '30/09/2026'\n"
            "  uk_date('2025-01-07') -> '07/01/2025'\n\n"
            "Return: a string."
        ),
        solution=("def uk_date(iso):\n"
                  "    year, month, day = iso.split(\"-\")\n"
                  "    return day + \"/\" + month + \"/\" + year\n"),
        trap=("def uk_date(iso):\n"
              "    return iso[::-1].replace(\"-\", \"/\")\n"),
        note="split(\"-\") gives three pieces of text and the"
             " assignment unpacks them into three names; they are put"
             " back in the other order with slashes between. Nothing"
             " is converted to a number, so '07' keeps its zero. The"
             " trap reverses the whole string, which does put the"
             " parts in the right order -- and reverses the"
             " characters inside each part too: '03/90/6202'. To"
             " reverse the PARTS, the text has to be cut into parts"
             " first; \"/\".join(reversed(iso.split(\"-\"))) is that"
             " idea done properly. The database's own order has one"
             " great merit: as text it sorts by date, which"
             " '30/09/2026' does not.",
    ),
    # ================================================== 3 Lists and rows
    dict(
        id=11, ledger="P696", concept="PY4 sort items into two lists", tier="3 - Lists and rows",
        title="Seen this year, and not", kind="function",
        func="seen_and_not",
        cases=[(["Bella", "Milo", "Pip", "Rex"], ["Pip", "Bella"]), (["Bella"], []), ([], ["Pip"]),
               (["Luna", "Coco"], ["Luna", "Coco"]), (["Fern", "Olive", "Fern"], ["Fern"])],
        prompt=(
            "Reception has a list of every pet's name and a list of"
            " the names seen this year. Write a function"
            " `seen_and_not(pets, seen)` that returns a list of TWO"
            " lists: first the pets that are in seen, then the pets"
            " that are not, each in the order they had in pets. Two"
            " empty lists to start with, and every pet is appended"
            " to exactly one of them.\n\n"
            "  seen_and_not(['Bella', 'Milo', 'Pip', 'Rex'], ['Pip', 'Bella']) -> [['Bella', 'Pip'], ['Milo', 'Rex']]\n"
            "  seen_and_not(['Bella'], []) -> [[], ['Bella']]\n\n"
            "Return: a list of two lists of strings."
        ),
        solution=("def seen_and_not(pets, seen):\n"
                  "    yes = []\n"
                  "    no = []\n"
                  "    for pet in pets:\n"
                  "        if pet in seen:\n"
                  "            yes.append(pet)\n"
                  "        else:\n"
                  "            no.append(pet)\n"
                  "    return [yes, no]\n"),
        trap=("def seen_and_not(pets, seen):\n"
              "    no = []\n"
              "    for pet in pets:\n"
              "        if pet not in seen:\n"
              "            no.append(pet)\n"
              "    return [seen, no]\n"),
        note="One pass, two piles: the if sends each pet to one list"
             " and the else sends it to the other, so nobody is in"
             " both and nobody is left out. The order within each"
             " pile is the order of pets, because that is the list"
             " being walked. The trap builds only the 'not' pile and"
             " hands back the seen list it was given as the other"
             " half. That list is in ITS OWN order -- Pip before"
             " Bella -- and may hold names that are not pets here at"
             " all. A list that happens to contain the right things"
             " is not the list that was asked for. The pair is"
             " returned as a list because that is what the question"
             " says; a tuple would not match.",
    ),
    dict(
        id=12, ledger="P697", concept="PY3 move one item to the front", tier="3 - Lists and rows",
        title="An emergency goes to the front", kind="function",
        func="to_front",
        cases=[(["Bella", "Milo", "Pip"], "Pip"), (["Bella", "Milo", "Pip"], "Bella"),
               (["Bella", "Milo"], "Rex"), ([], "Rex"), (["Luna", "Coco", "Fern", "Olive"], "Coco")],
        prompt=(
            "The waiting list is in order of arrival. Write a"
            " function `to_front(queue, name)` that returns a NEW"
            " list in which that name comes first and everyone else"
            " follows in their original order. If the name is not in"
            " the queue, the new list is simply a copy of the queue:"
            " nobody is added. Names in the queue are all"
            " different.\n\n"
            "  to_front(['Bella', 'Milo', 'Pip'], 'Pip') -> ['Pip', 'Bella', 'Milo']\n"
            "  to_front(['Bella', 'Milo'], 'Rex') -> ['Bella', 'Milo']\n\n"
            "Return: a list of strings."
        ),
        solution=("def to_front(queue, name):\n"
                  "    if name not in queue:\n"
                  "        return list(queue)\n"
                  "    rest = []\n"
                  "    for q in queue:\n"
                  "        if q != name:\n"
                  "            rest.append(q)\n"
                  "    return [name] + rest\n"),
        trap=("def to_front(queue, name):\n"
              "    rest = []\n"
              "    for q in queue:\n"
              "        if q != name:\n"
              "            rest.append(q)\n"
              "    return [name] + rest\n"),
        note="The answer is two lists joined with +: a list holding"
             " just the name, and everyone who is not that name."
             " [name] has square brackets because + joins a list to"
             " a list, not a string to a list. The guard comes first,"
             " and it is the whole difference: the trap skips it, and"
             " when Rex is not waiting it puts Rex at the head of the"
             " queue anyway -- a patient who is not in the building."
             " 'Move X' quietly assumes X is there; decide what"
             " happens when it is not before writing the rest."
             " list(queue) hands back a copy, so the caller can"
             " change the result without changing the original.",
    ),
    dict(
        id=13, ledger="P698", concept="PY4 a total for each inner list", tier="3 - Lists and rows",
        title="Each day's takings", kind="function",
        func="daily_totals",
        cases=[([[4800, 1200], [3600], [9500, 2200, 800]],), ([],), ([[100]],), ([[5000, -5000], [], [250, 250]],),
               ([[1, 2, 3], [4, 5, 6]],)],
        prompt=(
            "The week's payments are a list of days, and each day is"
            " a list of amounts in cents. Write a function"
            " `daily_totals(days)` that returns a list with ONE total"
            " for each day, in order. A day with no payments totals"
            " 0. The outer loop takes one day at a time, and sum adds"
            " up a list of numbers.\n\n"
            "  daily_totals([[4800, 1200], [3600], [9500, 2200, 800]]) -> [6000, 3600, 12500]\n"
            "  daily_totals([]) -> []\n\n"
            "Return: a list of ints."
        ),
        solution=("def daily_totals(days):\n"
                  "    out = []\n"
                  "    for day in days:\n"
                  "        out.append(sum(day))\n"
                  "    return out\n"),
        trap=("def daily_totals(days):\n"
              "    total = 0\n"
              "    for day in days:\n"
              "        total += sum(day)\n"
              "    return total\n"),
        note="The loop variable `day` is itself a list, and sum(day)"
             " boils it down to one number, which is appended; three"
             " days in, three totals out. sum of an empty list is 0,"
             " so the quiet day needs no special case. The trap adds"
             " every day into one running total and returns the"
             " week's takings, a single number where a list was"
             " asked for: the right money in the wrong shape. Whether"
             " the answer has one value per GROUP or one value"
             " altogether is the difference between GROUP BY day and"
             " no GROUP BY at all. [sum(day) for day in days] is the"
             " loop on one line.",
    ),
    dict(
        id=14, ledger="P699", concept="PY3 every other item, by a slice step", tier="3 - Lists and rows",
        title="Every other Saturday", kind="function",
        func="every_other",
        cases=[(["3 Oct", "10 Oct", "17 Oct", "24 Oct", "31 Oct"],), (["3 Oct", "10 Oct"],), ([],), (["3 Oct"],),
               (["a", "b", "c", "d", "e", "f"],)],
        prompt=(
            "A vet works alternate Saturdays, starting with the first"
            " on the list. Write a function `every_other(days)` that"
            " returns a new list of the first, third, fifth ... items"
            " of the list. A slice has a third part after a second"
            " colon, the step, which says how far to jump each"
            " time.\n\n"
            "  every_other(['3 Oct', '10 Oct', '17 Oct', '24 Oct', '31 Oct']) -> ['3 Oct', '17 Oct', '31 Oct']\n"
            "  every_other(['3 Oct']) -> ['3 Oct']\n\n"
            "Return: a list of strings."
        ),
        solution=("def every_other(days):\n"
                  "    return days[::2]\n"),
        trap=("def every_other(days):\n"
              "    return days[1::2]\n"),
        note="A slice is start, stop and step. Leave the first two"
             " empty and days[::2] runs from the beginning to the end"
             " in jumps of two: positions 0, 2, 4. The 'first, third,"
             " fifth' of everyday speech are positions 0, 2 and 4,"
             " because positions count from 0 -- and the trap, which"
             " starts at 1 because the first item 'is number one',"
             " returns the second, fourth and sixth: the Saturdays"
             " the vet has OFF. With one date on the list it returns"
             " nothing at all. days[::-1], the same idea with a"
             " negative step, is the list backwards, which is what"
             " reversed the characters in the date question.",
    ),
    dict(
        id=15, ledger="P700", concept="PY4 the row with the smallest value", tier="3 - Lists and rows",
        title="Which is the youngest?", kind="function",
        func="youngest",
        cases=[([["Rex", 9], ["Pip", 2], ["Bella", 5]],), ([["Coco", 4], ["Alfie", 4], ["Ziggy", 7]],), ([],),
               ([["Olive", 11]],), ([["Milo", 3], ["Luna", 1], ["Fern", 1], ["Ace", 6]],)],
        prompt=(
            "A list of rows holds each pet's name and its age in"
            " years. Write a function `youngest(pets)` that returns"
            " the NAME of the pet with the smallest age; the first of"
            " them in the list if several are equally young; and None"
            " for an empty list. Keep the best row found so far and"
            " replace it only when a row with a strictly smaller age"
            " turns up.\n\n"
            "  youngest([['Rex', 9], ['Pip', 2], ['Bella', 5]]) -> 'Pip'\n"
            "  youngest([['Coco', 4], ['Alfie', 4], ['Ziggy', 7]]) -> 'Coco'\n\n"
            "Return: a string, or None."
        ),
        solution=("def youngest(pets):\n"
                  "    best = None\n"
                  "    for row in pets:\n"
                  "        if best is None or row[1] < best[1]:\n"
                  "            best = row\n"
                  "    if best is None:\n"
                  "        return None\n"
                  "    return best[0]\n"),
        trap=("def youngest(pets):\n"
              "    if not pets:\n"
              "        return None\n"
              "    return min(pets)[0]\n"),
        note="`best` holds a whole ROW, so that at the end the name"
             " can be read off the row that won; the comparison looks"
             " at row[1], the age. Strictly smaller, <, means a later"
             " pet of the same age does not replace an earlier one."
             " The trap asks min for the smallest row, and rows are"
             " compared item by item from the left: the NAME decides,"
             " and the age is consulted only when two names are the"
             " same. It returns Bella, first in the alphabet, where"
             " Pip is two years old. min(pets, key=lambda row:"
             " row[1])[0] tells min to compare the ages and is the"
             " short way. In SQL this is ORDER BY age LIMIT 1 -- and"
             " there too a tie needs a second rule.",
    ),
]

BY_ID = {e["id"]: e for e in EXERCISES}
TIERS = list(dict.fromkeys(e["tier"] for e in EXERCISES))


def is_program(exercise):
    return exercise["kind"] == "program"


def run(exercise, code):
    """Run the learner's code the way the question needs, and return the
    raw pyrun result."""
    if is_program(exercise):
        return pyrun.run_program(code, exercise.get("stdin", ""))
    return pyrun.run_function(code, exercise["func"], exercise["cases"])


def render(exercise, result):
    """The text for the output pane after a Run."""
    if is_program(exercise):
        text = result["stdout"]
        if result["stderr"]:
            text += ("\n" if text and not text.endswith("\n") else "") + result["stderr"]
        return text or "(nothing printed)"
    parts = []
    if result.get("stdout", "").strip():
        parts.append(result["stdout"].rstrip() + "\n")
    if result["define_error"]:
        parts.append(result["define_error"])
        return "\n".join(parts)
    parts.append("Test calls:")
    for r in result["results"]:
        if "error" in r:
            parts.append(f"  {r['call']}\n    raised: {r['error'].splitlines()[-1]}")
        else:
            parts.append(f"  {r['call']} -> {r['repr']}")
    return "\n".join(parts)


def _lines(text):
    """Output as a list of lines, trailing spaces and blank lines dropped."""
    lines = [ln.rstrip() for ln in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _short(s, n=60):
    return s if len(s) <= n else s[:n - 3] + "..."


def grade(exercise, code):
    """(passed, message, output_text): run the learner's code and the
    reference the same way, and compare."""
    got = run(exercise, code)
    text = render(exercise, got)
    if got.get("timed_out"):
        return False, (got.get("stderr") or got.get("define_error")), text

    if is_program(exercise):
        if got["stderr"]:
            return False, "Your program raised an error -- see the output pane.", text
        want = pyrun.run_program(exercise["solution"], exercise.get("stdin", ""))
        g, w = _lines(got["stdout"]), _lines(want["stdout"])
        if g == w:
            return True, f"Correct - {len(w)} line(s) matched.", text
        if not g:
            return False, f"Your program printed nothing; expected {len(w)} line(s).", text
        if len(g) != len(w):
            return False, (f"Wrong number of lines: you printed {len(g)},"
                           f" expected {len(w)}."), text
        for i, (a, b) in enumerate(zip(g, w), 1):
            if a != b:
                return False, (f"Line {i} differs.\n  Expected: {_short(b)!r}"
                               f"\n  Printed:  {_short(a)!r}"), text
        return False, "Output differs.", text

    if got["define_error"]:
        return False, got["define_error"].splitlines()[-1], text
    want = pyrun.run_function(exercise["solution"], exercise["func"], exercise["cases"])
    if want["define_error"]:
        return False, f"reference solution failed: {want['define_error']}", text
    failed = 0
    first = None
    for g, w in zip(got["results"], want["results"]):
        if "error" in g:
            failed += 1
            first = first or (f"{g['call']} raised {g['error'].splitlines()[-1]};"
                              f" expected {w['repr']}")
        elif g["canon"] != w["canon"]:
            failed += 1
            first = first or (f"{g['call']} returned {_short(g['repr'])},"
                              f" expected {_short(w['repr'])}")
    if not failed:
        return True, f"Correct - all {len(want['results'])} test call(s) matched.", text
    return False, (f"{failed} of {len(want['results'])} test call(s) wrong."
                   f"\n  {first}"), text
