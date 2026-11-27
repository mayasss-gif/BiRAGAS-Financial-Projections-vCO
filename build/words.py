"""Spell numbers and years into the words the narrator reads."""

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
        "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
        "seventeen", "eighteen", "nineteen"]
TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy",
        8: "eighty", 9: "ninety"}


def cardinal(n):
    n = int(n)
    assert 0 <= n < 1_000_000, n
    if n < 20:
        return ONES[n]
    if n < 100:
        t, o = divmod(n, 10)
        return TENS[t] + (f"-{ONES[o]}" if o else "")
    if n < 1000:
        h, r = divmod(n, 100)
        return f"{ONES[h]} hundred" + (f" {cardinal(r)}" if r else "")
    th, r = divmod(n, 1000)
    return f"{cardinal(th)} thousand" + (f" {cardinal(r)}" if r else "")


def decimal(x, places=1):
    """3.6 -> 'three point six'; 47.0 -> 'forty-seven'."""
    q = round(float(x), places)
    whole = int(abs(q))
    frac = round((abs(q) - whole) * 10 ** places)
    if frac == 10 ** places:          # rounding carried into the integer part
        whole, frac = whole + 1, 0
    sign = "negative " if q < 0 else ""
    if frac == 0:
        return sign + cardinal(whole)
    digits = str(frac).rjust(places, "0").rstrip("0")
    return sign + cardinal(whole) + " point " + " ".join(ONES[int(d)] for d in digits)


def year(y):
    """2027 -> 'twenty twenty-seven'; 2030 -> 'twenty thirty'."""
    y = int(y)
    assert 2000 <= y < 2100, y
    tail = y % 100
    if tail == 0:
        return "two thousand"
    if tail < 10:
        return f"twenty oh {ONES[tail]}"
    return "twenty " + cardinal(tail)


def money_m(x, places=1):
    """A $M figure, read aloud. Negatives read as 'negative'."""
    return decimal(x, places) + " million dollars"


def money_b(x, places=2):
    return decimal(x, places) + " billion dollars"


def pct(x, places=1):
    """0.47 -> 'forty-seven percent'."""
    return decimal(float(x) * 100, places) + " percent"
