"""Python practice exercises: fifteen everyday functions over plain values.

The forty-seventh Python set, at the easy level of the last seventeen --
no statistics, no dicts, nothing to import -- and the third in a vet's
terms. Numbers and times: the lightest and heaviest as a list of two,
minutes written as hours and minutes, whether the clinic is open, the
tablets left in a pack, kilos typed as text turned into grams. Words:
an initial and a surname, the first few words of a note, a pet's name
changed wherever it stands alone, whether a line is a question, the
lines of a note that say something. Lists: one position taken out, names
sorted by length, the cats picked out of a list of rows, the slots that
fit in a morning, a diary checked for a double booking.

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
    # ================================================ 1 Numbers and times
    dict(
        id=1, ledger="P701", concept="PY3 two results as a list, not a tuple", tier="1 - Numbers and times",
        title="The lightest and the heaviest", kind="function",
        func="low_high",
        cases=[([4200, 3900, 4350],), ([510],), ([],), ([7260, 27580, 14230, 18330],), ([300, 300],)],
        prompt=(
            "A pet's recorded weights, in grams, come as a list."
            " Write a function `low_high(weights)` that returns a"
            " LIST of two numbers, the smallest and then the"
            " largest, and an empty list when there are no weights."
            " min and max find the two. What matters is the last"
            " line: two values separated by a comma make a tuple,"
            " with round brackets, and the check does not accept a"
            " tuple where a list is asked for.\n\n"
            "  low_high([4200, 3900, 4350]) -> [3900, 4350]\n"
            "  low_high([510]) -> [510, 510]\n"
            "  low_high([]) -> []\n\n"
            "Return: a list of two ints, or an empty list."
        ),
        solution=("def low_high(weights):\n"
                  "    if not weights:\n"
                  "        return []\n"
                  "    return [min(weights), max(weights)]\n"),
        trap=("def low_high(weights):\n"
              "    if not weights:\n"
              "        return []\n"
              "    return min(weights), max(weights)\n"),
        note="`return a, b` builds a tuple: the comma does it, and"
             " the round brackets Python prints are only how a tuple"
             " is shown. (3900, 4350) and [3900, 4350] hold the same"
             " numbers and are not equal. The square brackets on the"
             " last line are the whole answer, and the trap leaves"
             " them off. The difference is more than fussiness: a"
             " list can be appended to and changed, a tuple cannot,"
             " and code that receives one when it expected the other"
             " fails later, somewhere else. When a function's"
             " description says what KIND of thing comes back, that"
             " is part of the job. min and max of an empty list are"
             " an error, so the guard comes first.",
    ),
    dict(
        id=2, ledger="P702", concept="PY3 minutes as hours and minutes text", tier="1 - Numbers and times",
        title="Ninety minutes is 1h 30m", kind="function",
        func="duration_text",
        cases=[(90,), (45,), (120,), (0,), (61,), (600,)],
        prompt=(
            "The diary shows how long an appointment lasts. Write a"
            " function `duration_text(minutes)` that returns the"
            " length as text: under an hour, just the minutes, like"
            " '45m'; an exact number of hours, just the hours, like"
            " '2h'; otherwise both with a space between, like"
            " '1h 30m'. Zero minutes is '0m'. // 60 gives the hours"
            " and % 60 the minutes left over; then decide which of"
            " the three forms to build.\n\n"
            "  duration_text(90) -> '1h 30m'\n"
            "  duration_text(45) -> '45m'\n"
            "  duration_text(120) -> '2h'\n\n"
            "Return: a string."
        ),
        solution=("def duration_text(minutes):\n"
                  "    hours = minutes // 60\n"
                  "    rest = minutes % 60\n"
                  "    if hours == 0:\n"
                  "        return f\"{rest}m\"\n"
                  "    if rest == 0:\n"
                  "        return f\"{hours}h\"\n"
                  "    return f\"{hours}h {rest}m\"\n"),
        trap=("def duration_text(minutes):\n"
              "    hours = minutes // 60\n"
              "    rest = minutes % 60\n"
              "    return f\"{hours}h {rest}m\"\n"),
        note="The arithmetic is two lines and the same for every"
             " input; the work is in the three shapes of the answer."
             " The tests are asked in an order that makes each one"
             " simple: no hours at all, then no minutes left over,"
             " and what remains has both. Zero falls into the first"
             " and comes out as '0m'. The trap does the sums and"
             " always prints both parts, so three-quarters of an"
             " hour is '0h 45m' and two hours is '2h 0m' -- true,"
             " and not how anybody writes it. A function that"
             " formats for people usually has more cases than"
             " calculations, and each case in the description is an"
             " input worth trying.",
    ),
    dict(
        id=3, ledger="P703", concept="PY3 and, or, and the brackets between", tier="1 - Numbers and times",
        title="Is the clinic open?", kind="function",
        func="is_open",
        cases=[(2, 10), (2, 17), (5, 10), (5, 14), (6, 10), (0, 8), (4, 16), (5, 12), (5, 9)],
        prompt=(
            "Days are numbered 0 for Monday to 6 for Sunday, and"
            " hours 0 to 23. The clinic is open Monday to Friday"
            " from 9 up to but not including 17, and on Saturday"
            " from 9 up to but not including 12. It is closed on"
            " Sunday. Write a function `is_open(day, hour)` that"
            " returns True or False. Two situations joined by `or`,"
            " each of them made of tests joined by `and`. Python"
            " does `and` before `or`; brackets make the grouping"
            " plain.\n\n"
            "  is_open(2, 10) -> True\n"
            "  is_open(5, 14) -> False\n"
            "  is_open(6, 10) -> False\n\n"
            "Return: a bool."
        ),
        solution=("def is_open(day, hour):\n"
                  "    weekday = day <= 4 and 9 <= hour < 17\n"
                  "    saturday = day == 5 and 9 <= hour < 12\n"
                  "    return weekday or saturday\n"),
        trap=("def is_open(day, hour):\n"
              "    return day <= 5 and 9 <= hour < 17\n"),
        note="Each opening rule is a day test AND an hour test, and"
             " the clinic is open if EITHER rule holds. Giving each"
             " rule a name keeps the two apart and makes the last"
             " line read like the sentence. 9 <= hour < 17 is a"
             " chained comparison: at least 9 and under 17, so 17"
             " itself is closed. The trap tries to cover both rules"
             " with one: Monday to Saturday, nine to five. It is"
             " right for every weekday and for Saturday morning,"
             " and it opens the clinic on Saturday afternoon. When"
             " two cases differ in more than one way they are two"
             " rules, and squeezing them into one always loses a"
             " corner. In SQL the same shape is (a AND b) OR (c"
             " AND d), and there the brackets are not optional.",
    ),
    dict(
        id=4, ledger="P704", concept="PY3 a subtraction that stops at zero", tier="1 - Numbers and times",
        title="Tablets left in the pack", kind="function",
        func="tablets_left",
        cases=[(30, 2, 5), (30, 2, 15), (30, 2, 20), (10, 3, 0), (28, 1, 28), (5, 4, 2)],
        prompt=(
            "A pack holds a number of tablets and the pet takes the"
            " same number every day. Write a function"
            " `tablets_left(pack, per_day, days)` that returns how"
            " many tablets are left after that many days. When the"
            " pack has run out the answer is 0: there is no such"
            " thing as minus ten tablets. max returns the larger of"
            " two numbers, which is one way to say 'but never below"
            " zero'.\n\n"
            "  tablets_left(30, 2, 5) -> 20\n"
            "  tablets_left(30, 2, 20) -> 0\n\n"
            "Return: an int."
        ),
        solution=("def tablets_left(pack, per_day, days):\n"
                  "    return max(0, pack - per_day * days)\n"),
        trap=("def tablets_left(pack, per_day, days):\n"
              "    return pack - per_day * days\n"),
        note="pack - per_day * days is right until the pack is"
             " empty, and after that it goes on counting down into"
             " numbers that mean nothing: the trap reports -10"
             " tablets after twenty days. max(0, ...) returns the"
             " subtraction while it is positive and 0 once it is"
             " not, so the floor is built into the expression and"
             " needs no if. min does the same job for a ceiling. A"
             " sum is only finished when you have asked what the"
             " answer is allowed to be -- a count, a price, a length"
             " cannot be negative -- and what happens at the edge."
             " Multiplication is done before subtraction without"
             " brackets, as on paper.",
    ),
    dict(
        id=5, ledger="P705", concept="PY3 text with a unit to a whole number", tier="1 - Numbers and times",
        title="Kilos typed in, grams stored", kind="function",
        func="to_grams",
        cases=[("4.25 kg",), ("4.35kg",), (" 12 kg ",), ("0.3 kg",), ("1.005 kg",), ("27.58 kg",)],
        prompt=(
            "Staff type a weight in kilos, with 'kg' after it and"
            " spaces wherever they fall; the database stores whole"
            " grams. Write a function `to_grams(text)` that returns"
            " the weight in grams as an int. Take the 'kg' off,"
            " turn what is left into a float, and multiply by 1000."
            " A float is not exact: the product can land a hair"
            " below the whole number, and int cuts DOWN. round goes"
            " to the nearest whole number, which is the one"
            " meant.\n\n"
            "  to_grams('4.25 kg') -> 4250\n"
            "  to_grams(' 12 kg ') -> 12000\n\n"
            "Return: an int."
        ),
        solution=("def to_grams(text):\n"
                  "    number = float(text.replace(\"kg\", \"\"))\n"
                  "    return round(number * 1000)\n"),
        trap=("def to_grams(text):\n"
              "    number = float(text.replace(\"kg\", \"\"))\n"
              "    return int(number * 1000)\n"),
        note="replace takes the unit away and float copes with the"
             " spaces left over. The number that comes back is the"
             " nearest one a computer can hold, which for most"
             " decimals is not exactly the one typed: 1.005 * 1000"
             " is 1004.9999999999999. int() simply drops what is"
             " after the point, so the trap stores 1004 grams, a"
             " gram that was never lost on the scales. round() goes"
             " to the nearest whole number and gives 1005; with no"
             " second argument it returns an int. The trap passes every"
             " weight that happens to multiply exactly, which is"
             " most of them. Whenever a float has to become a whole"
             " number, the choice between cutting and rounding is"
             " yours to make on purpose.",
    ),
    # ============================================================ 2 Words
    dict(
        id=6, ledger="P706", concept="PY3 an initial and the last word", tier="2 - Words",
        title="P. Chandra on the door", kind="function",
        func="door_name",
        cases=[("Priya Chandra",), ("ruth mary jessop",), ("  Owen   Driscoll ",), ("Cher",),
               ("ana de la cruz",)],
        prompt=(
            "The plate on a consulting-room door shows a vet's first"
            " initial and surname. Write a function"
            " `door_name(name)` that returns the first letter of the"
            " FIRST word as a capital, a full stop, a space, and the"
            " LAST word with its first letter made a capital and the"
            " rest left as typed. Middle names are dropped. A name"
            " of one word is returned as that word, first letter"
            " capital. split with no argument gives the words.\n\n"
            "  door_name('Priya Chandra') -> 'P. Chandra'\n"
            "  door_name('ruth mary jessop') -> 'R. Jessop'\n"
            "  door_name('Cher') -> 'Cher'\n\n"
            "Return: a string."
        ),
        solution=("def door_name(name):\n"
                  "    words = name.split()\n"
                  "    last = words[-1][0].upper() + words[-1][1:]\n"
                  "    if len(words) == 1:\n"
                  "        return last\n"
                  "    return words[0][0].upper() + \". \" + last\n"),
        trap=("def door_name(name):\n"
              "    words = name.split()\n"
              "    return words[0][0].upper() + \". \" + words[1].capitalize()\n"),
        note="words[0] is the first word and words[-1] the last,"
             " however many lie between, and each [0] after that is"
             " a first LETTER: two levels of indexing, a word and"
             " then a character. The surname's capital is put on by"
             " hand so that the rest of it is untouched. The trap"
             " asks for words[1], the second word, which is the"
             " surname only when there are exactly two: Ruth Mary"
             " Jessop gets 'R. Mary' on her door, 'de la Cruz'"
             " becomes 'A. De', and a single name is an IndexError."
             " It is right for most people, which is what makes it"
             " dangerous. The one-word case needs its own line"
             " because there is no initial to put in front.",
    ),
    dict(
        id=7, ledger="P707", concept="PY3 the first few words of a text", tier="2 - Words",
        title="The start of a long note", kind="function",
        func="first_words",
        cases=[("Bella was sick twice in the night", 3), ("Recheck in May", 5), ("", 2),
               ("  limping   on left  hind leg ", 2), ("vaccinated", 1), ("no change at all", 0)],
        prompt=(
            "The appointment list has room for only the start of"
            " each note. Write a function `first_words(note, n)`"
            " that returns the first n words of the note, joined by"
            " single spaces. A note with fewer than n words is"
            " returned whole, tidied the same way; n of 0, or an"
            " empty note, gives ''. split gives the words, a slice"
            " takes the first n, and join puts them back.\n\n"
            "  first_words('Bella was sick twice in the night', 3) -> 'Bella was sick'\n"
            "  first_words('Recheck in May', 5) -> 'Recheck in May'\n\n"
            "Return: a string."
        ),
        solution=("def first_words(note, n):\n"
                  "    return \" \".join(note.split()[:n])\n"),
        trap=("def first_words(note, n):\n"
              "    return note[:n]\n"),
        note="Three steps on one line: split() turns the text into"
             " a list of words, [:n] keeps the first n of them, and"
             " \" \".join(...) makes a text again with one space"
             " between each. A slice that asks for more than there"
             " is gives what there is, so the short note needs no"
             " if. The trap slices the STRING: note[:3] is the first"
             " three characters, 'Bel'. Slicing works on anything"
             " with positions, and which things it counts depends"
             " on what it is given -- characters in a string, items"
             " in a list. To count in words, the text has to be made"
             " into a list of words first.",
    ),
    dict(
        id=8, ledger="P708", concept="PY4 replace a whole word only", tier="2 - Words",
        title="The pet has a new name", kind="function",
        func="rename_pet",
        cases=[("Max ate well. Maximum dose given to Max", "Max", "Rex"),
               ("Pip is fine", "Pip", "Pippa"), ("no name here", "Max", "Rex"), ("", "Max", "Rex"),
               ("Rolo and Rolo2 and rolo", "Rolo", "Teddy")],
        prompt=(
            "An owner has renamed their pet and the old notes should"
            " follow. Write a function `rename_pet(note, old, new)`"
            " that returns the note with every word that is EXACTLY"
            " the old name replaced by the new one. A longer word"
            " that merely contains the old name is left alone, and"
            " so is the same name in different capitals or with"
            " punctuation stuck to it. The words of the result are"
            " joined by single spaces. Split, change the words that"
            " match, join.\n\n"
            "  rename_pet('Pip is fine', 'Pip', 'Pippa') -> 'Pippa is fine'\n"
            "  rename_pet('no name here', 'Max', 'Rex') -> 'no name here'\n\n"
            "Return: a string."
        ),
        solution=("def rename_pet(note, old, new):\n"
                  "    out = []\n"
                  "    for word in note.split():\n"
                  "        if word == old:\n"
                  "            out.append(new)\n"
                  "        else:\n"
                  "            out.append(word)\n"
                  "    return \" \".join(out)\n"),
        trap=("def rename_pet(note, old, new):\n"
              "    return note.replace(old, new)\n"),
        note="The note is taken apart into words, each word is"
             " either swapped or kept, and the list is joined again:"
             " the new list has exactly as many items as the old,"
             " which is why BOTH branches append. == compares whole"
             " words, so 'Maximum' is not 'Max'. The trap uses the"
             " string's replace, which works on characters and knows"
             " nothing of words: it finds M-a-x inside 'Maximum' and"
             " writes 'Reximum dose given to Rex'. It is the count"
             " of 'bed' that found the bedroom, now doing damage"
             " instead of miscounting. A name with a full stop stuck"
             " to it, 'Max.', does not match under the rule given;"
             " a kinder version would strip the punctuation before"
             " comparing.",
    ),
    dict(
        id=9, ledger="P709", concept="PY3 does the text end with a mark", tier="2 - Words",
        title="Is the owner asking something?", kind="function",
        func="is_question",
        cases=[("Is Bella eating?",), ("Is Bella eating?  ",), ("She is eating.",), ("",), ("?",),
               ("What? No.",), ("   ",)],
        prompt=(
            "Messages from owners are sorted into questions and the"
            " rest. Write a function `is_question(text)` that"
            " returns True when the message ends with a question"
            " mark, ignoring any spaces after it, and False"
            " otherwise, the empty message included. A question mark"
            " in the middle does not count. strip removes spaces"
            " from the ends, and a string's endswith method tests"
            " how it finishes.\n\n"
            "  is_question('Is Bella eating?  ') -> True\n"
            "  is_question('What? No.') -> False\n\n"
            "Return: a bool."
        ),
        solution=("def is_question(text):\n"
                  "    return text.strip().endswith(\"?\")\n"),
        trap=("def is_question(text):\n"
              "    return \"?\" in text\n"),
        note="strip() first, so that spaces typed after the mark do"
             " not hide it, and then endswith(\"?\") looks at the"
             " last character only. endswith is safe on an empty"
             " string, where it is simply False; text[-1] == \"?\","
             " the same test by position, is an IndexError for an"
             " empty message. The trap asks whether a question mark"
             " appears ANYWHERE, and files 'What? No.' as a"
             " question. `in` means somewhere inside; a thing that"
             " has to be at the start or at the end has its own"
             " methods, startswith and endswith. It is the same"
             " distinction as the doctor and Andrew.",
    ),
    dict(
        id=10, ledger="P710", concept="PY4 count the lines that say something", tier="2 - Words",
        title="How many lines are in the note?", kind="function",
        func="count_lines",
        cases=[("Ate well.\nSlept badly.\n",), ("one line",), ("",), ("first\n\n\nsecond\n   \nthird",),
               ("\n\n",), ("a\nb\nc\nd",)],
        prompt=(
            "A clinical note is typed over several lines, with blank"
            " lines wherever the vet pressed Return twice. Write a"
            " function `count_lines(note)` that returns how many"
            " lines have something on them: a line that is empty, or"
            " holds only spaces, does not count. splitlines cuts a"
            " text at its line breaks, and strip shows whether"
            " anything is left of a line.\n\n"
            "  count_lines('Ate well.\\nSlept badly.\\n') -> 2\n"
            "  count_lines('first\\n\\n\\nsecond\\n   \\nthird') -> 3\n\n"
            "Return: an int."
        ),
        solution=("def count_lines(note):\n"
                  "    n = 0\n"
                  "    for line in note.splitlines():\n"
                  "        if line.strip() != \"\":\n"
                  "            n += 1\n"
                  "    return n\n"),
        trap=("def count_lines(note):\n"
              "    return note.count(\"\\n\") + 1\n"),
        note="splitlines() gives the lines as a list, and each one"
             " is counted only if strip() leaves something of it."
             " That is the counter with an if, and the blank test"
             " from the note form. The trap counts line BREAKS and"
             " adds one, on the theory that n breaks separate n + 1"
             " lines. It is right for 'a\\nb\\nc\\nd'. A break at the"
             " very end makes it one too many, blank lines are all"
             " counted, and the empty note has one line. Counting"
             " the separators is counting something next door to"
             " what was asked; count the things themselves, after"
             " deciding which of them qualify.",
    ),
    # ============================================================ 3 Lists
    dict(
        id=11, ledger="P711", concept="PY3 a list without one position", tier="3 - Lists",
        title="One appointment drops out", kind="function",
        func="without",
        cases=[(["Bella", "Milo", "Pip", "Rex"], 1), (["Bella", "Milo", "Pip", "Rex"], 0),
               (["Bella", "Milo", "Pip", "Rex"], 3), (["Bella"], 0), (["a", "b", "c"], 2)],
        prompt=(
            "The day's list is in order, and the appointment at one"
            " position is cancelled. Write a function"
            " `without(names, i)` that returns a NEW list holding"
            " everything except the item at position i, counted"
            " from 0, in the same order. i is always a real"
            " position. Two slices, the part before i and the part"
            " after it, joined with +.\n\n"
            "  without(['Bella', 'Milo', 'Pip', 'Rex'], 1) -> ['Bella', 'Pip', 'Rex']\n"
            "  without(['Bella'], 0) -> []\n\n"
            "Return: a list of strings."
        ),
        solution=("def without(names, i):\n"
                  "    return names[:i] + names[i + 1:]\n"),
        trap=("def without(names, i):\n"
              "    return names.pop(i)\n"),
        note="names[:i] is everything before position i and"
             " names[i + 1:] everything after it; + joins two lists"
             " into a new one, and the item at i is in neither"
             " half. At the ends a slice is simply empty, so the"
             " first and the last position need no special case."
             " The trap reaches for pop, the method that removes by"
             " position, and returns what pop returns -- which is"
             " the item that was REMOVED, 'Milo', not the list that"
             " is left. It also changes the caller's list. Methods"
             " that alter a list in place hand back something else"
             " or nothing: pop the item, sort and append None."
             " Returning their result is hardly ever what was"
             " meant.",
    ),
    dict(
        id=12, ledger="P712", concept="PY3 sorted by a key, ties by the alphabet", tier="3 - Lists",
        title="Short names first", kind="function",
        func="by_length",
        cases=[(["Bramble", "Pip", "Rex", "Coco"],), (["Milo", "Luna", "Fern"],), ([],), (["Ziggy"],),
               (["Winston", "Al", "Biscuit", "Bo"],)],
        prompt=(
            "Name tags are printed shortest first to save tape."
            " Write a function `by_length(names)` that returns a NEW"
            " list of the names in order of length, shortest first,"
            " and names of the same length in alphabetical order."
            " sorted returns a new list and can be told what to"
            " sort by with key. It also keeps items that tie in the"
            " order they arrived, so sorting twice -- first by the"
            " alphabet, then by length -- settles both.\n\n"
            "  by_length(['Bramble', 'Pip', 'Rex', 'Coco']) -> ['Pip', 'Rex', 'Coco', 'Bramble']\n"
            "  by_length(['Milo', 'Luna', 'Fern']) -> ['Fern', 'Luna', 'Milo']\n\n"
            "Return: a list of strings."
        ),
        solution=("def by_length(names):\n"
                  "    return sorted(sorted(names), key=len)\n"),
        trap=("def by_length(names):\n"
              "    return sorted(names, key=len)\n"),
        note="sorted(names, key=len) measures each name with len and"
             " orders by the measurement. Names of equal length"
             " compare as equal, and sorted leaves equals in the"
             " order they came in -- it is a stable sort. So the"
             " inner sorted puts everything in alphabetical order"
             " first, and the outer one then arranges by length"
             " without disturbing that order among the ties. The"
             " trap sorts once, by length, and the ties stay in"
             " whatever order the list happened to have: 'Milo',"
             " 'Luna', 'Fern' come back unchanged. The rule is to"
             " sort by the LEAST important thing first. In SQL it"
             " is one line the other way round: ORDER BY"
             " length(name), name.",
    ),
    dict(
        id=13, ledger="P713", concept="PY4 pick a column from the rows that match", tier="3 - Lists",
        title="Just the cats, please", kind="function",
        func="names_of",
        cases=[([["Bella", "dog"], ["Milo", "cat"], ["Pip", "rabbit"], ["Luna", "cat"]], "cat"),
               ([["Bella", "dog"]], "cat"), ([], "dog"),
               ([["Rex", "dog"], ["Coco", "dog"], ["Fern", "bird"]], "dog"),
               ([["Olive", "Cat"], ["Ziggy", "cat"]], "cat")],
        prompt=(
            "The register is a list of rows, each a pet's name and"
            " its species. Write a function `names_of(pets,"
            " species)` that returns a list of the NAMES of the pets"
            " of that species, in the order of the register; an"
            " empty list if there are none. The species must match"
            " exactly, capitals included. Unpack each row into two"
            " names in the for: one is tested, the other is"
            " kept.\n\n"
            "  names_of([['Bella', 'dog'], ['Milo', 'cat'], ['Pip', 'rabbit'], ['Luna', 'cat']], 'cat') -> ['Milo', 'Luna']\n"
            "  names_of([['Bella', 'dog']], 'cat') -> []\n\n"
            "Return: a list of strings."
        ),
        solution=("def names_of(pets, species):\n"
                  "    out = []\n"
                  "    for name, kind in pets:\n"
                  "        if kind == species:\n"
                  "            out.append(name)\n"
                  "    return out\n"),
        trap=("def names_of(pets, species):\n"
              "    out = []\n"
              "    for row in pets:\n"
              "        if species in row:\n"
              "            out.append(row)\n"
              "    return out\n"),
        note="Each row is unpacked into a name and a kind; the if"
             " tests the kind and the append keeps the name. That is"
             " a filter and a choice of column in one loop, which is"
             " SELECT name FROM pets WHERE species = 'cat' written"
             " out by hand. The trap gets the filter nearly right"
             " and keeps the wrong thing: it appends the whole row,"
             " so the answer is [['Milo', 'cat'], ['Luna', 'cat']],"
             " a list of lists where a list of names was asked for."
             " Its test is looser too -- `species in row` would also"
             " match a pet whose NAME was 'cat'. Decide separately"
             " which rows pass and what is taken from each one that"
             " does.",
    ),
    dict(
        id=14, ledger="P714", concept="PY3 the slots that fit, by range with a step", tier="3 - Lists",
        title="How many slots fit in the morning?", kind="function",
        func="slots",
        cases=[(540, 600, 20), (540, 590, 20), (540, 750, 30), (540, 550, 15), (600, 600, 20), (540, 585, 15)],
        prompt=(
            "Times are minutes since midnight. A vet is free from"
            " `start` until `end`, and appointments of `length`"
            " minutes are laid end to end from the start. Write a"
            " function `slots(start, end, length)` that returns the"
            " list of the START times of the appointments that fit"
            " completely: one that would run past `end` is not"
            " offered. range can count in steps; the question is"
            " where it has to stop.\n\n"
            "  slots(540, 600, 20) -> [540, 560, 580]\n"
            "  slots(540, 590, 20) -> [540, 560]\n\n"
            "Return: a list of ints."
        ),
        solution=("def slots(start, end, length):\n"
                  "    return list(range(start, end - length + 1, length))\n"),
        trap=("def slots(start, end, length):\n"
              "    return list(range(start, end, length))\n"),
        note="range(start, stop, step) hands out start, start +"
             " step, and so on while the number is below stop. An"
             " appointment beginning at s fits when s + length <="
             " end, that is when s <= end - length, and since range"
             " stops BEFORE its second argument that argument is end"
             " - length + 1. The trap stops at end, which lets"
             " through any appointment that merely BEGINS before the"
             " vet leaves: from 540 to 590 it offers 580, an"
             " appointment that would finish at 600. It is right"
             " whenever the free time divides evenly. The condition"
             " is on where a slot ends and the list is of where"
             " slots start, and the length is the difference"
             " between the two.",
    ),
    dict(
        id=15, ledger="P715", concept="PY4 does any item start before the last one ended", tier="3 - Lists",
        title="Is the vet double-booked?", kind="function",
        func="double_booked",
        cases=[([[540, 560], [560, 580], [600, 630]],), ([[540, 570], [560, 580]],), ([],), ([[540, 560]],),
               ([[540, 560], [570, 600], [590, 620]],), ([[540, 600], [600, 660]],)],
        prompt=(
            "A vet's day is a list of appointments in order of start"
            " time, each a pair: start and end, in minutes since"
            " midnight. Write a function `double_booked(appts)` that"
            " returns True if any appointment starts BEFORE the one"
            " before it has ended, and False otherwise. An"
            " appointment that starts at the very minute the"
            " previous one ends is fine. Compare each appointment"
            " with its neighbour, starting from the second.\n\n"
            "  double_booked([[540, 560], [560, 580], [600, 630]]) -> False\n"
            "  double_booked([[540, 570], [560, 580]]) -> True\n\n"
            "Return: a bool."
        ),
        solution=("def double_booked(appts):\n"
                  "    for i in range(1, len(appts)):\n"
                  "        if appts[i][0] < appts[i - 1][1]:\n"
                  "            return True\n"
                  "    return False\n"),
        trap=("def double_booked(appts):\n"
              "    for i in range(1, len(appts)):\n"
              "        if appts[i][0] <= appts[i - 1][1]:\n"
              "            return True\n"
              "    return False\n"),
        note="appts[i][0] is this appointment's start and appts[i -"
             " 1][1] the previous one's end: a position in the list,"
             " then a position in the pair. The loop starts at 1"
             " because the first appointment has nothing before it,"
             " returns True at the first clash, and says False only"
             " after the last pair. The whole question is < against"
             " <=. A day is a row of half-open ranges, and one that"
             " begins as another ends does not overlap it; the trap"
             " writes <= and reports every back-to-back pair as a"
             " double booking, which in a busy diary is most of"
             " them. This is the SQL overlap test with the list"
             " already in order, so that only neighbours need"
             " comparing.",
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
