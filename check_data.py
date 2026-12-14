#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]

Шалгах зүйлс:
  1. Мөрийн тоо        — өгөгдлийн мөр яг хүлээгдэх тоотой (анхдагч 20) тэнцүү эсэх
  2. Хоосон талбар     — хоосон эсвэл зөвхөн зайтай утга
  3. И-мэйлийн формат  — локал@домэйн.tld (яг нэг '@', зайгүй, домэйн цэгтэй)
  4. И-мэйлийн давхардал — том/жижиг үсэг, захын зайг үл харгалзан
  5. Насны муж         — бүхэл тоо, 0 < age < 120

Мөрийн дугаар нь файлын мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2
(Ажил 5-ын DATA_DICTIONARY.md-тэй ижил тохиролцоо).

Формат, мужийн шалгалтыг утга БАЙГАА үед л хийнэ — хоосон утгыг зөвхөн
«хоосон талбар» гэж нэг удаа мэдээлнэ.

Гарах код: асуудалгүй бол 0, асуудал олдвол 1.
Зөвхөн Python стандарт сан хэрэглэсэн.
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
AGE_MIN, AGE_MAX = 0, 120  # хоёр хил хоёулаа ОРОХГҮЙ: 0 < age < 120

# локал хэсэг: '@', зайгүй, хоосон биш. Домэйн: цэгээр тусгаарлагдсан 2+ хоосон биш хэсэг.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")


def load(path):
    """CSV-г (толгой, [(мөрийн_дугаар, [утгууд]), ...]) болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        rows = [(reader.line_num, values) for values in reader]
    return header, rows


def check_structure(header, rows):
    """Толгой болон мөр бүрийн баганын тоо. Асуудал: [(мөрүүд, тайлбар), ...]"""
    found = []
    if header is None:
        return [((1,), "файл хоосон — толгой мөр алга")]
    if [h.strip() for h in header] != COLUMNS:
        found.append(((1,), f"толгой {header} — хүлээгдсэн {COLUMNS}"))
    for n, values in rows:
        if not values:
            found.append(((n,), "хоосон мөр"))
        elif len(values) != len(COLUMNS):
            found.append(((n,), f"баганын тоо {len(values)} — хүлээгдсэн {len(COLUMNS)}"))
    return found


def to_records(rows):
    """Хоосон биш мөрийг [(мөрийн_дугаар, dict), ...] болгоно. Дутуу баганыг '' гэж үзнэ."""
    records = []
    for n, values in rows:
        if not values:
            continue
        padded = list(values) + [""] * (len(COLUMNS) - len(values))
        records.append((n, dict(zip(COLUMNS, padded))))
    return records


def check_row_count(records, expected=EXPECTED_ROWS):
    if len(records) != expected:
        return [((), f"Мөрийн тоо: {len(records)} — хүлээгдсэн {expected}")]
    return []


def check_empty(records):
    found = []
    for n, r in records:
        for col in COLUMNS:
            if r[col].strip() == "":
                found.append(((n,), f"{col} хоосон"))
    return found


def check_email_format(records):
    found = []
    for n, r in records:
        email = r["email"].strip()
        if email and not EMAIL_RE.match(email):
            found.append(((n,), f"email={email} — формат буруу"))
    return found


def check_email_duplicates(records):
    lines_by_email = defaultdict(list)
    for n, r in records:
        email = r["email"].strip().lower()
        if email:
            lines_by_email[email].append(n)
    return [
        (tuple(lines), f"{email} давхардсан")
        for email, lines in lines_by_email.items()
        if len(lines) > 1
    ]


def check_age(records):
    found = []
    for n, r in records:
        raw = r["age"].strip()
        if raw == "":
            continue
        try:
            age = int(raw)
        except ValueError:
            found.append(((n,), f"age={raw} — бүхэл тоо биш"))
            continue
        if not AGE_MIN < age < AGE_MAX:
            found.append(((n,), f"age={age} — мужаас гадуур"))
    return found


def run(path, expected=EXPECTED_ROWS):
    header, rows = load(path)
    records = to_records(rows)
    sections = [
        ("Бүтэц", check_structure(header, rows)),
        ("Мөрийн тоо", check_row_count(records, expected)),
        ("Хоосон талбар", check_empty(records)),
        ("И-мэйлийн формат", check_email_format(records)),
        ("И-мэйлийн давхардал", check_email_duplicates(records)),
        ("Насны муж", check_age(records)),
    ]
    print(f"Файл: {path} — өгөгдлийн {len(records)} мөр (толгой = 1-р мөр)")
    total = 0
    for title, found in sections:
        print(f"\n== {title} ==")
        if not found:
            print("  OK")
        for lines, why in found:
            where = f"Мөр {', '.join(map(str, lines))}: " if lines else ""
            print(f"  {where}{why}")
        total += len(found)
    print(f"\nДҮГНЭЛТ: {total} асуудал" if total else "\nДҮГНЭЛТ: асуудал олдсонгүй")
    return total


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]")
    expected_rows = int(sys.argv[2]) if len(sys.argv) == 3 else EXPECTED_ROWS
    sys.exit(1 if run(sys.argv[1], expected_rows) else 0)
