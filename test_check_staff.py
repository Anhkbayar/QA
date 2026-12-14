"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(мөр, "U1 яг ижил мөр"), ...] -> [(мөр, "U1"), ...]"""
    return [(n, why.split()[0]) for n, why in found]


def test_clean_row_passes_every_dimension():
    rows = rows_of(row())
    assert check_uniqueness(rows) == []
    assert check_completeness(rows) == []
    assert check_validity(rows) == []
    assert check_consistency(rows) == []
    assert check_accuracy(rows, UNITS) == []
    assert check_timeliness(rows) == []


# ------------------------------------------------------------------ Uniqueness
def test_u1_only_the_lower_copy_is_reported():
    rows = rows_of(row(), row(staff_id="S10002", email="x.y@example.edu"), row())
    assert codes(check_uniqueness(rows)) == [(4, "U1")]


def test_u2_same_staff_id_for_different_person_is_found_on_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_with_other_fields_changed_is_not_a_violation():
    # ижил ID, ижил овог нэр, өөр өрөө: толиор "өөр хүн" биш, бүтэн давхардал ч биш
    rows = rows_of(row(), row(room="305"))
    assert check_uniqueness(rows) == []


def test_u2_different_staff_ids_are_not_a_violation():
    rows = rows_of(row(), row(staff_id="S10002", lastname="Дорж"))
    assert check_uniqueness(rows) == []


def test_u2_spacing_difference_in_name_is_not_a_different_person():
    # илүү зай нь Consistency (K2)-ийн зөрчил; U2-т давхар тоолохгүй
    rows = rows_of(row(), row(firstname="Болд ", room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_field_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


def test_c1_whitespace_only_required_field_is_found():
    assert codes(check_completeness(rows_of(row(education="   ")))) == [(2, "C1")]


def test_c1_empty_optional_fields_are_not_a_violation():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


@pytest.mark.parametrize("placeholder", [
    "-", "0", "мэдээлэл байхгүй", "Мэдээлэл байхгүй", " мэдээлэл байхгүй ",
    "мэдээлэл байхгvй",   # латин v
    "мэдээлэл байхгуй",   # ү-ийн оронд у
    " ",                  # заавал биш талбарт зөвхөн зай
])
def test_c2_placeholder_in_optional_field_is_found(placeholder):
    assert codes(check_completeness(rows_of(row(room=placeholder)))) == [(2, "C2")]


def test_c2_placeholder_in_required_field_is_found():
    assert codes(check_completeness(rows_of(row(hire_date="-")))) == [(2, "C2")]


@pytest.mark.parametrize("field, real_value", [
    ("ext_phone", "0000"),   # '0' биш, жинхэнэ 4 оронтой дугаар
    ("ext_phone", "0123"),
    ("room", "100"),
    ("lastname", "Бат-Эрдэнэ"),  # зураастай нэр нь '-' орлуулагч биш
])
def test_c2_real_values_are_not_placeholders(field, real_value):
    assert check_completeness(rows_of(row(**{field: real_value}))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("staff_id", ["S1001", "S100011", "s10001", "10001", "С10001"])  # сүүлийнх нь кирилл С
def test_v1_bad_staff_id_format_is_found(staff_id):
    assert codes(check_validity(rows_of(row(staff_id=staff_id)))) == [(2, "V1")]


@pytest.mark.parametrize("email", [
    "bold.bexample.edu",      # '@' байхгүй
    "bold.b@example",         # .tld байхгүй
    "bold.b@@example.edu",    # хоёр '@'
    "bold.b@example.edu.",    # төгсгөлд цэг
    "@example.edu",           # локал хэсэг хоосон
])
def test_v2_bad_email_format_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V2")]


@pytest.mark.parametrize("email", [
    "bold.b@example.edu; info@example.edu",
    "bold.b@example.edu, info@example.edu",
    "bold.b@example.edu;info@example.edu",
    "bold.b@example.edu info@example.edu",
])
def test_v3_multiple_emails_in_one_cell_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V3")]


@pytest.mark.parametrize("email", ["bold.b@example.edu", "b@mail.example.edu", "bold_b+tag@example-uni.mn"])
def test_v2_v3_valid_emails_are_not_violations(email):
    assert check_validity(rows_of(row(email=email))) == []


@pytest.mark.parametrize("ext_phone", ["123", "12345", "12a4", "12 34"])
def test_v4_bad_ext_phone_is_found(ext_phone):
    assert codes(check_validity(rows_of(row(ext_phone=ext_phone)))) == [(2, "V4")]


@pytest.mark.parametrize("room", ["30", "3045", "304аб", "304А", "304a"])  # сүүлийнх нь латин a
def test_v5_bad_room_is_found(room):
    assert codes(check_validity(rows_of(row(room=room)))) == [(2, "V5")]


@pytest.mark.parametrize("ext_phone, room", [("1234", "304"), ("0000", "321а"), ("", "")])
def test_v4_v5_valid_or_missing_optional_values_are_not_violations(ext_phone, room):
    assert check_validity(rows_of(row(ext_phone=ext_phone, room=room))) == []


@pytest.mark.parametrize("hire_date", ["2019/03/15", "15.03.2019", "2019-3-15", "2026-13-01", "2023-02-30"])
def test_v6_bad_hire_date_is_found(hire_date):
    assert codes(check_validity(rows_of(row(hire_date=hire_date)))) == [(2, "V6")]


def test_v7_hire_date_one_day_after_as_of_is_found():
    assert codes(check_validity(rows_of(row(hire_date="2026-09-02")))) == [(2, "V7")]


def test_v7_hire_date_equal_to_as_of_is_not_a_violation():
    # зааг: "as-of огнооноос ХОЙШ байж болохгүй" — as-of өдөр өөрөө зөвшөөрөгдөнө
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_v8_bad_updated_at_is_found():
    assert codes(check_validity(rows_of(row(updated_at="01.03.2026")))) == [(2, "V8")]


def test_validity_skips_missing_values_so_they_are_counted_once():
    # хоосон/орлуулагч утга нь Completeness-д л орно, Validity-д давхар тоологдохгүй
    rows = rows_of(row(email="", ext_phone="0", room="мэдээлэл байхгvй", hire_date="-"))
    assert check_validity(rows) == []
    assert len(check_completeness(rows)) == 4


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("field, name", [
    ("lastname", "Эpдэнэ"),    # латин p
    ("firstname", "Tэмүүлэн"),  # латин T
    ("firstname", "Жaргал"),    # латин a
    ("firstname", "Бoлд"),      # латин o
    ("lastname", "Бат1"),
])
def test_k1_non_cyrillic_character_in_name_is_found(field, name):
    assert codes(check_consistency(rows_of(row(**{field: name})))) == [(2, "K1")]


@pytest.mark.parametrize("name", ["Болд", "Өлзий", "Үүрээ", "Бат-Эрдэнэ", "Ёндон"])
def test_k1_pure_cyrillic_names_are_not_violations(name):
    assert check_consistency(rows_of(row(firstname=name))) == []


@pytest.mark.parametrize("name", [" Болд", "Болд ", "Болд  ", "Бат  Эрдэнэ"])
def test_k2_extra_whitespace_in_name_is_found(name):
    assert codes(check_consistency(rows_of(row(firstname=name)))) == [(2, "K2")]


def test_k1_k2_both_reported_but_row_counted_once():
    found = check_consistency(rows_of(row(firstname=" Бoлд")))
    assert sorted(code for _, code in codes(found)) == ["K1", "K2"]
    assert {n for n, _ in found} == {2}


@pytest.mark.parametrize("job_title", ["багш", "Багш ", "Проф.", "Захирал"])
def test_k3_job_title_outside_list_is_found(job_title):
    assert codes(check_consistency(rows_of(row(job_title=job_title)))) == [(2, "K3")]


@pytest.mark.parametrize("job_title", [
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
    "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер",
])
def test_k3_every_listed_job_title_is_accepted(job_title):
    assert check_consistency(rows_of(row(job_title=job_title))) == []


@pytest.mark.parametrize("education", ["магистр", "Магистр ", "Бакалавр.", "MSc", "Master", "Доктор (Ph.D)"])
def test_k4_education_outside_list_is_found(education):
    assert codes(check_consistency(rows_of(row(education=education)))) == [(2, "K4")]


@pytest.mark.parametrize("education", ["Бакалавр", "Магистр", "Доктор"])
def test_k4_every_listed_education_is_accepted(education):
    assert check_consistency(rows_of(row(education=education))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unit_id_missing_from_reference_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a2_unit_name_of_another_unit_is_found():
    rows = rows_of(row(unit_id="U01", unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a2_unit_name_must_match_exactly():
    rows = rows_of(row(unit_name="Компьютерийн ухааны тэнхим "))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_a2_matching_unit_is_not_a_violation():
    rows = rows_of(row(), row(staff_id="S10002", unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


def test_a1_unknown_unit_is_counted_once_not_also_as_a2():
    rows = rows_of(row(unit_id="U99", unit_name="Байхгүй нэгж"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A1")]


# ------------------------------------------------------------------ Timeliness
def test_t1_updated_at_one_day_before_threshold_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t1_updated_at_on_threshold_is_not_stale():
    # зааг: "< 2024-09-01" — 2024-09-01 өөрөө хуучраагүй
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_t1_old_record_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2019-11-13")))) == [(2, "T1")]


def test_t1_recent_record_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2026-03-01"))) == []


def test_t1_unparseable_date_is_validity_not_timeliness():
    rows = rows_of(row(updated_at="2019/11/13"))
    assert check_timeliness(rows) == []
    assert codes(check_validity(rows)) == [(2, "V8")]


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_returns_rows_whose_combination_is_unique():
    rows = rows_of(
        row(),                                         # 2: (U01, Багш, Магистр) — 3-р мөртэй ижил
        row(staff_id="S10002"),                        # 3
        row(staff_id="S10003", education="Доктор"),    # 4: ганц
        row(staff_id="S10004", unit_id="U02"),         # 5: ганц
    )
    assert k_anonymity(rows) == [4, 5]


def test_k_anonymity_is_empty_when_every_combination_repeats():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003"))
    assert k_anonymity(rows) == []


def test_k_anonymity_uses_the_given_quasi_identifiers():
    rows = rows_of(row(), row(staff_id="S10002", education="Доктор"))
    assert k_anonymity(rows, qi=("unit_id", "job_title")) == []
    assert k_anonymity(rows, qi=("education",)) == [2, 3]
