#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Дүрмийн кодууд (дэлгэрэнгүй: README.md, Ажил 5):
  U1 яг ижил мөр                      U2 staff_id өөр хүнд олгогдсон
  C1 заавал талбар хоосон             C2 орлуулагч утга (-, 0, мэдээлэл байхгүй, зөвхөн зай)
  V1 staff_id формат                  V2 email формат            V3 нэг нүдэнд олон email
  V4 ext_phone формат                 V5 room формат             V6 hire_date формат/огноо
  V7 hire_date as-of-оос хойш         V8 updated_at формат/огноо
  K1 нэрэнд кирилл биш тэмдэгт        K2 нэрэнд илүү зай
  K3 job_title жагсаалтаас гадуур     K4 education жагсаалтаас гадуур
  A1 unit_id лавлахад байхгүй         A2 unit_name лавлахтай таарахгүй
  T1 updated_at хуучирсан

Нэг утгыг хоёр хэмжүүрт давхар тоолохгүй: хоосон/орлуулагч утга зөвхөн
Completeness-д орно, бусад хэмжүүрийн шалгалтыг утга БАЙГАА үед л хийнэ.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)  # updated_at үүнээс ӨМНӨ бол хуучирсан (зааг өдөр өөрөө хуучраагүй)

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")

JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATIONS = {"Бакалавр", "Магистр", "Доктор"}

# Монгол кирилл цагаан толгой. Латин "o", "p", "a", "T" зэрэг нь нүдэнд ижил ч энд ОРОХГҮЙ.
CYRILLIC = "А-Яа-яЁёӨөҮү"
RE_NOT_NAME_CHAR = re.compile(rf"[^{CYRILLIC}\- ]")
RE_STAFF_ID = re.compile(r"S[0-9]{5}")
RE_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")
RE_EMAIL_SEPARATOR = re.compile(r"[;,\s]+")
RE_EXT_PHONE = re.compile(r"[0-9]{4}")
RE_ROOM = re.compile(r"[0-9]{3}[а-яёөү]?")
RE_ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

# "мэдээлэл байхгүй"-г гарнаас буруу үсгээр бичсэн хувилбаруудыг таних:
# латин ижил төстэй үсгийг кирилл рүү буулгаж, "ү"-ийн оронд бичсэн "у", "v"-г зөвшөөрнө.
LATIN_TO_CYRILLIC = str.maketrans("aeopcxyv", "аеорсхуү")
RE_NO_INFO = re.compile(r"мэдээлэл\s+байхг[үу]й")


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ туслах функцууд
def value(r, col):
    """Талбарын утга (багана дутуу мөрөнд None биш '' буцаана)."""
    return r.get(col) or ""


def is_blank(v):
    """Хоосон эсвэл зөвхөн зайтай."""
    return v.strip() == ""


def is_placeholder(v):
    """Орлуулагч утга: '-', '0', 'мэдээлэл байхгүй' (буруу үсгээр бичсэнийг оролцуулан)."""
    s = v.strip().lower()
    if s in ("-", "0"):
        return True
    return RE_NO_INFO.fullmatch(s.translate(LATIN_TO_CYRILLIC)) is not None


def has_value(v):
    """Жинхэнэ утга байгаа эсэх. Формат/жагсаалтын шалгалтыг зөвхөн ийм утгад хийнэ."""
    return not is_blank(v) and not is_placeholder(v)


def parse_date(v):
    """'YYYY-MM-DD' хэлбэртэй БА бодит огноо бол date, үгүй бол None."""
    if not RE_ISO_DATE.fullmatch(v):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


def person_key(r):
    """Хүнийг таних түлхүүр: овог, нэр (зай, ижил төстэй латин үсгийн ялгааг арилгасан)."""
    def norm(s):
        return " ".join(s.split()).lower().translate(LATIN_TO_CYRILLIC)
    return norm(value(r, "lastname")), norm(value(r, "firstname"))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: яг ижил мөр. U2: нэг staff_id өөр хүнд олгогдсон. Доод талын мөр нь зөрчил."""
    found = []
    seen = set()
    owner = {}  # staff_id -> (анх гарсан мөр, хүний түлхүүр)
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)

        staff_id = value(r, "staff_id")
        if not has_value(staff_id):
            continue
        if staff_id not in owner:
            owner[staff_id] = (n, person_key(r))
        elif owner[staff_id][1] != person_key(r):
            found.append((n, f"U2 staff_id={staff_id} өөр хүнд олгогдсон (анх: мөр {owner[staff_id][0]})"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/зөвхөн зайтай. C2: орлуулагч утга.

    Заавал биш талбар (ext_phone, room) бүрэн хоосон байж болно; харин зөвхөн зайтай
    эсвэл '-', '0', 'мэдээлэл байхгүй' бол утга мэт харагдах орлуулагч тул C2.
    """
    found = []
    for n, r in rows:
        for col in REQUIRED + OPTIONAL:
            v = value(r, col)
            if is_blank(v):
                if col in REQUIRED:
                    found.append((n, f"C1 {col} хоосон"))
                elif v != "":
                    found.append((n, f"C2 {col} зөвхөн зайтай"))
            elif is_placeholder(v):
                found.append((n, f"C2 {col}={v!r} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат, төрөл, муж. Утга байгаа үед л шалгана (хоосон/орлуулагч нь Completeness)."""
    found = []
    for n, r in rows:
        staff_id = value(r, "staff_id")
        if has_value(staff_id) and not RE_STAFF_ID.fullmatch(staff_id):
            found.append((n, f"V1 staff_id={staff_id!r} нь 'S' + 5 орон биш"))

        email = value(r, "email")
        if has_value(email):
            parts = [p for p in RE_EMAIL_SEPARATOR.split(email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V3 email={email!r} нэг нүдэнд {len(parts)} хаяг"))
            elif not RE_EMAIL.fullmatch(email):
                found.append((n, f"V2 email={email!r} нь локал@домэйн.tld биш"))

        ext_phone = value(r, "ext_phone")
        if has_value(ext_phone) and not RE_EXT_PHONE.fullmatch(ext_phone):
            found.append((n, f"V4 ext_phone={ext_phone!r} нь яг 4 орон биш"))

        room = value(r, "room")
        if has_value(room) and not RE_ROOM.fullmatch(room):
            found.append((n, f"V5 room={room!r} нь 3 орон (+ кирилл жижиг үсэг) биш"))

        hire_date = value(r, "hire_date")
        if has_value(hire_date):
            parsed = parse_date(hire_date)
            if parsed is None:
                found.append((n, f"V6 hire_date={hire_date!r} нь YYYY-MM-DD огноо биш"))
            elif parsed > AS_OF:
                found.append((n, f"V7 hire_date={hire_date} нь as-of ({AS_OF}) огнооноос хойш"))

        updated_at = value(r, "updated_at")
        if has_value(updated_at) and parse_date(updated_at) is None:
            found.append((n, f"V8 updated_at={updated_at!r} нь YYYY-MM-DD огноо биш"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Бичиг үсэг (K1), зай (K2), хяналттай жагсаалт (K3, K4). Утга байгаа үед л шалгана."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            name = value(r, col)
            if not has_value(name):
                continue
            odd = sorted(set(RE_NOT_NAME_CHAR.findall(name)))
            if odd:
                shown = ", ".join(f"{ch!r} (U+{ord(ch):04X})" for ch in odd)
                found.append((n, f"K1 {col}={name!r} кирилл биш тэмдэгт: {shown}"))
            if name != " ".join(name.split()):
                found.append((n, f"K2 {col}={name!r} илүү зай"))

        job_title = value(r, "job_title")
        if has_value(job_title) and job_title not in JOB_TITLES:
            found.append((n, f"K3 job_title={job_title!r} жагсаалтад байхгүй"))

        education = value(r, "education")
        if has_value(education) and education not in EDUCATIONS:
            found.append((n, f"K4 education={education!r} жагсаалтад байхгүй"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """Лавлах (units.csv)-тай тулгана. units = {"U01": "Компьютерийн ухааны тэнхим", ...}"""
    found = []
    for n, r in rows:
        unit_id = value(r, "unit_id")
        if not has_value(unit_id):
            continue
        if unit_id not in units:
            found.append((n, f"A1 unit_id={unit_id!r} units.csv-д байхгүй"))
            continue
        unit_name = value(r, "unit_name")
        if has_value(unit_name) and unit_name != units[unit_id]:
            found.append((n, f"A2 unit_name={unit_name!r}, гэтэл {unit_id} = {units[unit_id]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 бол хуучирсан. Огноо биш утга нь Validity (V8)."""
    found = []
    for n, r in rows:
        updated = parse_date(value(r, "updated_at"))
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, f"T1 updated_at={updated} хуучирсан (< {STALE_BEFORE})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(value(r, col) for col in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(value(r, col) for col in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
