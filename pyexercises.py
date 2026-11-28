"""Python practice exercises: fifteen everyday functions over plain values.

The forty-fifth Python set, at the easy level of the last fifteen -- no
statistics, no dicts, nothing to import -- and the first in a vet's
terms. Numbers at the surgery: grams written as kilos, minutes added to
a clock time, the last weight on record, a bill added up from quantity
and price, a share as a whole percentage. Words on the record: a
microchip number checked, a surname picked out, a note given its capital
letter, 'a' or 'an' before an animal, the words inside square brackets.
Lists in the diary: the longest name, minutes booked from pairs of
times, a numbered list, vets taking turns, the latest visit of one pet.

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
    # ============================================ 1 Numbers at the surgery
    dict(
        id=1, ledger="P671", concept="PY3 two decimal places, always", tier="1 - Numbers at the surgery",
        title="Grams on the scales, kilos on the card", kind="function",
        func="kilos",
        cases=[(4250,), (4500,), (12000,), (35,), (27580,), (0,)],
        prompt=(
            "The scales give grams and the record card wants kilos."
            " Write a function `kilos(grams)` that returns the weight"
            " in kilograms as text, ALWAYS with two digits after the"
            " point, followed by a space and 'kg'. Dividing by 1000"
            " gives the number; inside an f-string's braces a format"
            " spec after a colon fixes how many decimal places are"
            " shown.\n\n"
            "  kilos(4250) -> '4.25 kg'\n"
            "  kilos(4500) -> '4.50 kg'\n\n"
            "Return: a string."
        ),
        solution=("def kilos(grams):\n"
                  "    return f\"{grams / 1000:.2f} kg\"\n"),
        trap=("def kilos(grams):\n"
              "    return str(grams / 1000) + \" kg\"\n"),
        note="{grams / 1000:.2f} divides, then writes the result with"
             " exactly two digits after the point, rounding or adding"
             " zeros as needed. The trap turns the number into text"
             " with str, which writes as few digits as it can: '4.25"
             " kg' is right by luck, 4500 gives '4.5 kg', 12000 gives"
             " '12.0 kg' and 35 grams gives '0.035 kg'. A column of"
             " those does not line up, and '4.5' beside '4.25' reads"
             " as less precise than it is. How a number is SHOWN is"
             " a separate decision from what it is, and the format"
             " spec is where it is made. ROUND in SQL has the same"
             " gap: it changes the value, not the number of digits"
             " printed.",
    ),
    dict(
        id=2, ledger="P672", concept="PY3 add minutes to a clock time", tier="1 - Numbers at the surgery",
        title="When does the appointment end?", kind="function",
        func="add_minutes",
        cases=[("09:50", 25), ("14:00", 120), ("09:05", 0), ("16:45", 15), ("08:30", 20), ("11:59", 1)],
        prompt=(
            "An appointment starts at a time written 'HH:MM' and"
            " lasts a number of minutes. Write a function"
            " `add_minutes(clock, minutes)` that returns the time it"
            " ends, written the same way, two digits each side of the"
            " colon. It never runs past midnight. Turn the start into"
            " minutes since midnight, add, and turn the total back:"
            " // 60 gives the hours and % 60 the minutes left over.\n\n"
            "  add_minutes('09:50', 25) -> '10:15'\n"
            "  add_minutes('14:00', 120) -> '16:00'\n\n"
            "Return: a string."
        ),
        solution=("def add_minutes(clock, minutes):\n"
                  "    hours, mins = clock.split(\":\")\n"
                  "    total = int(hours) * 60 + int(mins) + minutes\n"
                  "    return f\"{total // 60:02d}:{total % 60:02d}\"\n"),
        trap=("def add_minutes(clock, minutes):\n"
              "    hours, mins = clock.split(\":\")\n"
              "    return f\"{int(hours):02d}:{int(mins) + minutes:02d}\"\n"),
        note="A clock time is two numbers that carry into each other"
             " at 60, and the simplest way to do sums with it is to"
             " stop it being two numbers: everything into minutes,"
             " add, then // 60 and % 60 to split it again. :02d"
             " writes each part two digits wide. The trap adds the"
             " minutes to the minutes and leaves the hour alone: 16:45"
             " and fifteen minutes is '16:60', 09:50 and twenty-five"
             " is '09:75', and two hours after 14:00 is '14:120'. It"
             " is right only when the appointment ends inside the"
             " hour it began. This is the SQL trick of turning"
             " timestamps into seconds, in miniature.",
    ),
    dict(
        id=3, ledger="P673", concept="PY4 the last value that is not None", tier="1 - Numbers at the surgery",
        title="The last weight on record", kind="function",
        func="last_weight",
        cases=[([4200, None, 4350, None],), ([4200, 4350],), ([None, None],), ([],), ([None, 510],),
               ([7260, None, None],)],
        prompt=(
            "A pet's visits are listed in order with the weight"
            " recorded at each, or None if it was not weighed. Write"
            " a function `last_weight(weights)` that returns the most"
            " recent weight that was actually recorded, or None if"
            " there is none. The answer is the last item that is not"
            " None, which is not always the last item. Compare with"
            " None using `is not`.\n\n"
            "  last_weight([4200, None, 4350, None]) -> 4350\n"
            "  last_weight([None, None]) -> None\n\n"
            "Return: an int, or None."
        ),
        solution=("def last_weight(weights):\n"
                  "    found = None\n"
                  "    for w in weights:\n"
                  "        if w is not None:\n"
                  "            found = w\n"
                  "    return found\n"),
        trap=("def last_weight(weights):\n"
              "    if not weights:\n"
              "        return None\n"
              "    return weights[-1]\n"),
        note="`found` starts as None and is overwritten by every real"
             " weight the loop meets, so when the loop ends it holds"
             " the latest one -- or still None if there was nothing"
             " to find, including for an empty list. Here overwriting"
             " is exactly right: for the FIRST charge over the limit"
             " the loop had to stop, and for the LAST of something it"
             " has to keep going. The trap takes the final item,"
             " weights[-1], which is the last VISIT, and returns None"
             " whenever the pet was not weighed that day. Walking"
             " reversed(weights) and returning at the first real"
             " value does the same job from the other end. In SQL"
             " this was the WHERE weight_g IS NOT NULL before the"
             " LAG.",
    ),
    dict(
        id=4, ledger="P674", concept="PY4 sum of quantity times price", tier="1 - Numbers at the surgery",
        title="Adding up the bill", kind="function",
        func="bill_total",
        cases=[([[1, 4800], [3, 1200], [1, 6500]],), ([],), ([[2, 3600]],), ([[1, 4800], [1, 2200]],),
               ([[4, 900], [2, 1450], [1, 14500]],)],
        prompt=(
            "A bill is a list of lines, and each line is a small list"
            " of two numbers: a quantity and the price of one, in"
            " cents. Write a function `bill_total(lines)` that"
            " returns what the whole bill comes to. A line costs its"
            " quantity TIMES its price. An empty bill comes to 0. A"
            " for loop can unpack each line into two names as it"
            " goes.\n\n"
            "  bill_total([[1, 4800], [3, 1200], [1, 6500]]) -> 14900\n"
            "  bill_total([]) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def bill_total(lines):\n"
                  "    total = 0\n"
                  "    for qty, price in lines:\n"
                  "        total += qty * price\n"
                  "    return total\n"),
        trap=("def bill_total(lines):\n"
              "    total = 0\n"
              "    for qty, price in lines:\n"
              "        total += price\n"
              "    return total\n"),
        note="`for qty, price in lines` takes each two-item line"
             " apart into two names, and the running total grows by"
             " their product. The multiplying happens inside the"
             " loop, once per line, before the adding -- which is"
             " SUM(qty * unit_cents) exactly. The trap adds the"
             " prices and forgets the quantities. It is right for"
             " every bill on which each quantity is 1, and most"
             " lines of most bills are like that, so it passes a"
             " casual look: [[1, 4800], [1, 2200]] comes to 7000"
             " either way, and three boxes of tablets are charged as"
             " one. The clinics' totals came out a tenth short in"
             " SQL by the same slip.",
    ),
    dict(
        id=5, ledger="P675", concept="PY3 a percentage, guarding the division", tier="1 - Numbers at the surgery",
        title="What share turned up?", kind="function",
        func="percent_seen",
        cases=[(45, 50), (0, 12), (0, 0), (7, 7), (1, 3), (200, 1000)],
        prompt=(
            "Of the appointments booked on a day, some were attended."
            " Write a function `percent_seen(attended, booked)` that"
            " returns the share attended as a whole-number"
            " percentage, any fraction dropped. On a day with no"
            " appointments at all, booked is 0 and the answer is 0 --"
            " dividing by zero is an error, so that case is dealt"
            " with first. Multiply before you divide, and divide with"
            " the operator that keeps whole numbers.\n\n"
            "  percent_seen(45, 50) -> 90\n"
            "  percent_seen(1, 3) -> 33\n"
            "  percent_seen(0, 0) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def percent_seen(attended, booked):\n"
                  "    if booked == 0:\n"
                  "        return 0\n"
                  "    return attended * 100 // booked\n"),
        trap=("def percent_seen(attended, booked):\n"
              "    return attended // booked * 100\n"),
        note="The guard comes first because Python stops with a"
             " ZeroDivisionError the moment anything is divided by"
             " 0. After it, attended * 100 // booked multiplies while"
             " the numbers are still whole and divides last. The"
             " trap has two faults. It has no guard, so the empty"
             " day crashes. And it divides first: 45 // 50 is 0, and"
             " 0 times 100 is 0, so every day comes out as 0 per"
             " cent unless everyone turned up, when it is 100. With"
             " whole-number division the order of the operations"
             " changes the answer, which never happens in ordinary"
             " arithmetic. SQL divides integers the same way, which"
             " is why percentages there are written 100.0 * a / b.",
    ),
    # ============================================== 2 Words on the record
    dict(
        id=6, ledger="P676", concept="PY3 right length and all digits", tier="2 - Words on the record",
        title="Is that a microchip number?", kind="function",
        func="chip_ok",
        cases=[("982000123456789",), ("98200012345678",), ("9820001234567890",), ("98200012345678X",),
               ("",), ("982 00012345678",)],
        prompt=(
            "A microchip number is exactly fifteen digits and nothing"
            " else. Write a function `chip_ok(code)` that returns"
            " True when the text is one, and False when it is too"
            " short, too long, or has anything in it that is not a"
            " digit -- a letter, a space. len measures a string, a"
            " string method says whether it is all digits, and `and`"
            " joins two tests.\n\n"
            "  chip_ok('982000123456789') -> True\n"
            "  chip_ok('98200012345678') -> False\n\n"
            "Return: a bool."
        ),
        solution=("def chip_ok(code):\n"
                  "    return len(code) == 15 and code.isdigit()\n"),
        trap=("def chip_ok(code):\n"
              "    return code.isdigit()\n"),
        note="Two facts have to hold together, so two tests are"
             " joined with `and`: the length is exactly 15, and every"
             " character is a digit. isdigit on the whole string"
             " means ALL of them, which here is what is wanted. The"
             " trap checks what the characters are and not how many"
             " there are, so a chip number with a digit missing, or"
             " one too many, is waved through -- the commonest way a"
             " number is mistyped. The comparison already produces"
             " True or False, so the function returns it directly;"
             " there is no need for an if that says return True,"
             " else return False.",
    ),
    dict(
        id=7, ledger="P677", concept="PY3 the last word of a name", tier="2 - Words on the record",
        title="Filed under the surname", kind="function",
        func="surname",
        cases=[("Joanna Zielinski",), ("Ruth Mary Jessop",), ("  Kofi   Tordoff ",), ("Cher",),
               ("Ana de la Cruz",)],
        prompt=(
            "Record cards are filed by surname, which for this"
            " purpose is simply the LAST word of the name. Write a"
            " function `surname(name)` that returns it. A name has at"
            " least one word and may have middle names and stray"
            " spaces. split with no argument cuts at any run of"
            " spaces, and a negative index counts from the end.\n\n"
            "  surname('Joanna Zielinski') -> 'Zielinski'\n"
            "  surname('Ruth Mary Jessop') -> 'Jessop'\n\n"
            "Return: a string."
        ),
        solution=("def surname(name):\n"
                  "    return name.split()[-1]\n"),
        trap=("def surname(name):\n"
              "    return name.split(\" \")[1]\n"),
        note="name.split() gives the words whatever the spacing, and"
             " [-1] is the last of them however many there are -- one,"
             " two or four. The trap makes two assumptions. It asks"
             " for item [1], the SECOND word, which is the surname"
             " only when there are exactly two: Ruth Mary Jessop is"
             " filed under Mary, and a single name is an IndexError."
             " And it splits on one space exactly, so two spaces"
             " running produce an empty string between them and a"
             " leading space produces one at the front. Counting"
             " from the end says what is meant: the last, wherever"
             " that is.",
    ),
    dict(
        id=8, ledger="P678", concept="PY3 capital first letter, rest untouched", tier="2 - Words on the record",
        title="A note that starts with a capital", kind="function",
        func="sentence_case",
        cases=[("given by Dr Evans",), ("Recheck in May",), ("",), ("x",), ("no change since March",),
               ("iV fluids",)],
        prompt=(
            "Clinical notes should start with a capital letter. Write"
            " a function `sentence_case(note)` that returns the note"
            " with its first character made a capital and every other"
            " character left EXACTLY as it was -- names and"
            " abbreviations inside the note keep their own capitals."
            " An empty note is returned empty. note[0] is the first"
            " character and note[1:] is the rest.\n\n"
            "  sentence_case('given by Dr Evans') -> 'Given by Dr Evans'\n"
            "  sentence_case('') -> ''\n\n"
            "Return: a string."
        ),
        solution=("def sentence_case(note):\n"
                  "    if not note:\n"
                  "        return note\n"
                  "    return note[0].upper() + note[1:]\n"),
        trap=("def sentence_case(note):\n"
              "    return note.capitalize()\n"),
        note="The note is cut in two: the first character, made a"
             " capital, and the rest, glued back unchanged. The guard"
             " is for the empty note, where note[0] does not exist."
             " The trap uses capitalize, which sounds like exactly"
             " the right method and does one thing more than its name"
             " suggests: it also turns every OTHER letter into lower"
             " case. 'Given by dr evans', 'No change since march',"
             " 'Iv fluids'. A method that nearly does the job is"
             " worth trying on a value with something to lose --"
             " here, a capital in the middle. title() is worse"
             " still: it capitalises every word.",
    ),
    dict(
        id=9, ledger="P679", concept="PY3 a or an, by the first letter", tier="2 - Words on the record",
        title="A dog, an iguana", kind="function",
        func="with_article",
        cases=[("dog",), ("iguana",), ("Owl",), ("rabbit",), ("African grey",), ("eel",), ("Umbrella cockatoo",)],
        prompt=(
            "A letter reads 'we saw your dog today' or 'we saw your"
            " iguana'; a reminder says 'a dog' or 'an iguana'. Write"
            " a function `with_article(animal)` that returns the"
            " animal's name with 'an' in front if it begins with a"
            " vowel -- a, e, i, o or u, capital or small -- and 'a'"
            " otherwise, a space between. The name itself is returned"
            " as it was given. `in` tests whether a character is one"
            " of the characters in a string.\n\n"
            "  with_article('dog') -> 'a dog'\n"
            "  with_article('iguana') -> 'an iguana'\n"
            "  with_article('Owl') -> 'an Owl'\n\n"
            "Return: a string."
        ),
        solution=("def with_article(animal):\n"
                  "    if animal[0].lower() in \"aeiou\":\n"
                  "        return \"an \" + animal\n"
                  "    return \"a \" + animal\n"),
        trap=("def with_article(animal):\n"
              "    if animal[0] in \"aeiou\":\n"
              "        return \"an \" + animal\n"
              "    return \"a \" + animal\n"),
        note="animal[0] is the first letter, and `in \"aeiou\"` asks"
             " whether it is any of those five -- one test in place"
             " of five joined by or. The letter is lower-cased for"
             " the TEST only; the name goes back as it came. The"
             " trap skips the lower-casing, and a capital O is not"
             " in a string of small letters: 'a Owl', 'a African"
             " grey'. It passes every example typed in lower case,"
             " which is how most people would test it. When text is"
             " compared, decide first whether capitals matter, and"
             " if they do not, fold both sides the same way.",
    ),
    dict(
        id=10, ledger="P680", concept="PY3 the text between two markers", tier="2 - Words on the record",
        title="The warning in square brackets", kind="function",
        func="in_brackets",
        cases=[("Bella [nervous] bites when cornered",), ("no warnings",), ("[fasting] from midnight",),
               ("ends with [muzzle]",), ("empty [] pair",)],
        prompt=(
            "Reception puts a warning in square brackets somewhere in"
            " a pet's note. Write a function `in_brackets(note)` that"
            " returns the text between the first '[' and the ']'"
            " after it, without the brackets themselves, or '' if the"
            " note has no '['. A note never has one bracket without"
            " the other. find gives the position of a character, or"
            " -1 if it is not there, and a slice takes what lies"
            " between two positions.\n\n"
            "  in_brackets('Bella [nervous] bites when cornered') -> 'nervous'\n"
            "  in_brackets('no warnings') -> ''\n\n"
            "Return: a string."
        ),
        solution=("def in_brackets(note):\n"
                  "    start = note.find(\"[\")\n"
                  "    if start == -1:\n"
                  "        return \"\"\n"
                  "    end = note.find(\"]\", start)\n"
                  "    return note[start + 1:end]\n"),
        trap=("def in_brackets(note):\n"
              "    start = note.find(\"[\")\n"
              "    end = note.find(\"]\")\n"
              "    return note[start:end]\n"),
        note="find(\"[\") is where the opening bracket sits; the text"
             " wanted begins one place after it, so the slice starts"
             " at start + 1, and it stops at the closing bracket,"
             " which a slice leaves out anyway. The trap has two"
             " slips. It slices from start, so the '[' comes too:"
             " '[nervous'. And it has no guard: when there are no"
             " brackets both finds return -1, and note[-1:-1] is"
             " empty by luck -- but had only the first slip been"
             " mended, note[0:-1] would return nearly the whole note."
             " A -1 from find is a real number as far as a slice is"
             " concerned, so it has to be caught before it is used"
             " as a position.",
    ),
    # ================================================ 3 Lists in the diary
    dict(
        id=11, ledger="P681", concept="PY3 max with a key", tier="3 - Lists in the diary",
        title="The longest name on the list", kind="function",
        func="longest_name",
        cases=[(["Pip", "Bramble", "Rex"],), (["Milo", "Luna", "Coco"],), ([],), (["Ziggy"],),
               (["Zola", "Winston", "Biscuit", "Al"],)],
        prompt=(
            "The label printer needs to know the longest name it will"
            " meet. Write a function `longest_name(names)` that"
            " returns the name with the most characters; the first of"
            " them if several are equally long; and '' for an empty"
            " list. max finds the largest item, and it can be told"
            " what 'largest' means by handing it a function as"
            " key.\n\n"
            "  longest_name(['Pip', 'Bramble', 'Rex']) -> 'Bramble'\n"
            "  longest_name(['Milo', 'Luna', 'Coco']) -> 'Milo'\n\n"
            "Return: a string."
        ),
        solution=("def longest_name(names):\n"
                  "    if not names:\n"
                  "        return \"\"\n"
                  "    return max(names, key=len)\n"),
        trap=("def longest_name(names):\n"
              "    if not names:\n"
              "        return \"\"\n"
              "    return max(names)\n"),
        note="max(names, key=len) measures every name with len and"
             " returns the NAME whose measurement is greatest -- not"
             " the length -- and on a tie it keeps the first one it"
             " met. key=len hands over the function itself, with no"
             " brackets. Without a key, the trap, max compares the"
             " strings as text, and the largest text is the one that"
             " comes last in the alphabet: 'Rex' beats 'Bramble',"
             " 'Zola' beats 'Winston'. It answers a question nobody"
             " asked without complaint. max of an empty list is an"
             " error, hence the guard. sorted takes a key in the"
             " same way, and ORDER BY length(name) is the SQL for"
             " it.",
    ),
    dict(
        id=12, ledger="P682", concept="PY4 unpack pairs and add the differences", tier="3 - Lists in the diary",
        title="Minutes booked in a morning", kind="function",
        func="minutes_booked",
        cases=[([[540, 560], [570, 600], [600, 645]],), ([],), ([[840, 960]],), ([[540, 555], [555, 570]],),
               ([[600, 620], [700, 730], [900, 915], [915, 960]],)],
        prompt=(
            "A vet's appointments are a list of pairs, each the start"
            " and the end of one appointment in minutes since"
            " midnight. Write a function `minutes_booked(appts)` that"
            " returns the total number of minutes booked: for each"
            " appointment its end less its start, all added together."
            " No appointments, no minutes. Unpack each pair into two"
            " names in the for.\n\n"
            "  minutes_booked([[540, 560], [570, 600], [600, 645]]) -> 95\n"
            "  minutes_booked([]) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def minutes_booked(appts):\n"
                  "    total = 0\n"
                  "    for start, end in appts:\n"
                  "        total += end - start\n"
                  "    return total\n"),
        trap=("def minutes_booked(appts):\n"
              "    if not appts:\n"
              "        return 0\n"
              "    return appts[-1][1] - appts[0][0]\n"),
        note="Each pair is unpacked into start and end, and the"
             " length of that one appointment joins the total. The"
             " trap takes a short cut: the end of the last"
             " appointment less the start of the first. That is how"
             " long the vet was AT WORK, gaps included -- 105"
             " minutes for the first morning, where 95 were booked."
             " It is right only when every appointment follows"
             " straight on from the one before. Time between the"
             " first and the last is a span; time booked is a sum."
             " SQL made the same distinction: the length of each"
             " visit was worked out per row and then added, never"
             " taken from the ends of the day.",
    ),
    dict(
        id=13, ledger="P683", concept="PY3 enumerate from one", tier="3 - Lists in the diary",
        title="The waiting list, numbered", kind="function",
        func="numbered",
        cases=[(["Bella", "Milo"],), ([],), (["Pip"],), (["Rex", "Luna", "Coco", "Fern"],)],
        prompt=(
            "The waiting-room screen shows the queue with a number in"
            " front of each name. Write a function `numbered(names)`"
            " that returns a list of lines: the position counted from"
            " 1, a full stop, a space, and the name. enumerate hands"
            " over a counter with each item, and can be told where to"
            " start counting.\n\n"
            "  numbered(['Bella', 'Milo']) -> ['1. Bella', '2. Milo']\n"
            "  numbered([]) -> []\n\n"
            "Return: a list of strings."
        ),
        solution=("def numbered(names):\n"
                  "    out = []\n"
                  "    for i, name in enumerate(names, start=1):\n"
                  "        out.append(f\"{i}. {name}\")\n"
                  "    return out\n"),
        trap=("def numbered(names):\n"
              "    out = []\n"
              "    for i, name in enumerate(names):\n"
              "        out.append(f\"{i}. {name}\")\n"
              "    return out\n"),
        note="enumerate(names, start=1) gives pairs -- (1, 'Bella'),"
             " (2, 'Milo') -- and the for unpacks each into a number"
             " and a name, so there is no counter to keep and no"
             " names[i] to look up. Left to itself, the trap,"
             " enumerate counts from 0 as positions do, and the"
             " screen tells the first owner in the queue that they"
             " are number 0. Python counts from 0 and people from 1;"
             " every time a position is shown to a person the 1 has"
             " to be put back, and start=1 is the tidiest place to"
             " do it. range(len(names)) with names[i] works too, and"
             " is the longer way round.",
    ),
    dict(
        id=14, ledger="P684", concept="PY3 going round a list with %", tier="3 - Lists in the diary",
        title="The vets take turns", kind="function",
        func="take_turns",
        cases=[(["Priya", "Owen", "Lucy"], 5), (["Priya", "Owen"], 4), (["Ruth"], 3), (["Priya", "Owen", "Lucy"], 0),
               (["Priya", "Owen", "Lucy"], 2)],
        prompt=(
            "Walk-in patients are shared out in turn: the first to"
            " the first vet, the second to the second, and after the"
            " last vet it goes back to the first. Write a function"
            " `take_turns(vets, n)` that returns a list of n names:"
            " which vet takes each of n patients. There is always at"
            " least one vet. The remainder operator % brings a"
            " counter back to 0 when it reaches the length of the"
            " list.\n\n"
            "  take_turns(['Priya', 'Owen', 'Lucy'], 5) -> ['Priya', 'Owen', 'Lucy', 'Priya', 'Owen']\n"
            "  take_turns(['Ruth'], 3) -> ['Ruth', 'Ruth', 'Ruth']\n\n"
            "Return: a list of strings."
        ),
        solution=("def take_turns(vets, n):\n"
                  "    out = []\n"
                  "    for i in range(n):\n"
                  "        out.append(vets[i % len(vets)])\n"
                  "    return out\n"),
        trap=("def take_turns(vets, n):\n"
              "    return vets[:n]\n"),
        note="i runs 0, 1, 2, 3, 4 and i % 3 runs 0, 1, 2, 0, 1: the"
             " remainder after dividing by the length can never"
             " reach the length, so vets[i % len(vets)] is always a"
             " real position and it comes round again by itself. The"
             " trap takes the first n vets, which is the same thing"
             " for as long as there are more vets than patients, and"
             " then simply runs out: five patients, three names."
             " Asking a slice for more than there is gives no error,"
             " only a short list. Anything that repeats in a fixed"
             " cycle -- days of the week, a rota, alternate rows --"
             " is a counter and a %.",
    ),
    dict(
        id=15, ledger="P685", concept="PY4 the latest match in a list of rows", tier="3 - Lists in the diary",
        title="When was that pet last in?", kind="function",
        func="last_visit",
        cases=[([["Bella", "2026-03-02"], ["Milo", "2026-03-09"], ["Bella", "2026-06-15"]], "Bella"),
               ([["Bella", "2026-03-02"], ["Milo", "2026-03-09"], ["Bella", "2026-06-15"]], "Milo"),
               ([["Bella", "2026-03-02"]], "Rex"), ([], "Bella"),
               ([["Pip", "2025-11-30"], ["Pip", "2026-01-04"], ["Pip", "2026-08-21"], ["Fern", "2026-09-01"]], "Pip")],
        prompt=(
            "The visit log is a list of rows in date order, each a"
            " pet's name and a date as text. Write a function"
            " `last_visit(log, pet)` that returns the date of that"
            " pet's most recent visit, or None if the pet is not in"
            " the log. The log is in order, so the most recent visit"
            " is the LAST row with that name. Unpack each row into a"
            " name and a date.\n\n"
            "  last_visit([['Bella', '2026-03-02'], ['Milo', '2026-03-09'], ['Bella', '2026-06-15']], 'Bella') -> '2026-06-15'\n"
            "  last_visit([['Bella', '2026-03-02']], 'Rex') -> None\n\n"
            "Return: a string, or None."
        ),
        solution=("def last_visit(log, pet):\n"
                  "    found = None\n"
                  "    for name, day in log:\n"
                  "        if name == pet:\n"
                  "            found = day\n"
                  "    return found\n"),
        trap=("def last_visit(log, pet):\n"
              "    for name, day in log:\n"
              "        if name == pet:\n"
              "            return day\n"
              "    return None\n"),
        note="This is the last weight on record with a condition"
             " added: every row for the pet overwrites `found`, so"
             " what is left at the end is the last such row, and"
             " None if there was never one. The trap returns at the"
             " first row that matches, the pattern that was right"
             " for the first charge over the limit, and here it"
             " gives the pet's EARLIEST visit, 2 March where the"
             " answer is 15 June. It is right for any pet that has"
             " been in once. First or last decides whether the loop"
             " stops or runs on; in SQL the same choice is MIN or"
             " MAX of the date.",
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
