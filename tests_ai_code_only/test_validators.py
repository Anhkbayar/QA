import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email — эерэг тохиолдлууд
# ---------------------------------------------------------------------------

# Энгийн зөв имэйл хаягийг хүчинтэй гэж үзэхийг шалгана.
def test_is_valid_email_returns_true_for_regular_address():
    assert is_valid_email("user@example.com") is True


# Дэд домэйнтэй имэйл хаягийг хүчинтэй гэж үзэхийг шалгана.
def test_is_valid_email_returns_true_for_subdomain_address():
    assert is_valid_email("user@mail.example.com") is True


# Нэр хэсэгтээ цэг, нэмэх тэмдэгтэй хаягийг хүчинтэй гэж үзэхийг шалгана.
def test_is_valid_email_returns_true_for_local_part_with_dot_and_plus():
    assert is_valid_email("first.last+tag@example.com") is True


# ---------------------------------------------------------------------------
# is_valid_email — сөрөг тохиолдлууд
# ---------------------------------------------------------------------------

# "@" тэмдэггүй мөрийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_when_at_sign_missing():
    assert is_valid_email("userexample.com") is False


# "@test.com"-оор төгссөн хаягийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_for_test_com_domain():
    assert is_valid_email("user@test.com") is False


# None дамжуулахад TypeError шидэхийг шалгана.
def test_is_valid_email_raises_type_error_for_none():
    with pytest.raises(TypeError):
        is_valid_email(None)


# Бүхэл тоо дамжуулахад TypeError шидэхийг шалгана.
def test_is_valid_email_raises_type_error_for_integer():
    with pytest.raises(TypeError):
        is_valid_email(12345)


# ---------------------------------------------------------------------------
# is_valid_email — хилийн утгууд
# ---------------------------------------------------------------------------

# Хоосон мөрийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_for_empty_string():
    assert is_valid_email("") is False


# Зөвхөн хоосон зайнаас бүрдсэн мөрийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_for_whitespace_only_string():
    assert is_valid_email("   ") is False


# Ганц "@" тэмдэгт одоогийн логикоор хүчинтэйд тооцогдохыг шалгана.
def test_is_valid_email_returns_true_for_single_at_sign():
    assert is_valid_email("@") is True


# Нэр хэсэггүй, яг "@test.com" мөрийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_for_bare_test_com_suffix():
    assert is_valid_email("@test.com") is False


# "@test.com"-ын ард нэмэлт төгсгөлтэй домэйн хүчинтэй хэвээр байхыг шалгана.
def test_is_valid_email_returns_true_when_test_com_is_not_the_ending():
    assert is_valid_email("user@test.com.mn") is True


# "test.com"-оор төгссөн боловч өөр домэйн (mytest.com) хүчинтэй байхыг шалгана.
def test_is_valid_email_returns_true_for_domain_merely_ending_in_test_com():
    assert is_valid_email("user@mytest.com") is True


# "test.com"-ын дэд домэйн хүчинтэй байхыг шалгана.
def test_is_valid_email_returns_true_for_subdomain_of_test_com():
    assert is_valid_email("user@mail.test.com") is True


# Том үсгээр бичсэн "@TEST.COM" хориглогдохгүй (том жижиг үсэг ялгадаг) болохыг шалгана.
def test_is_valid_email_returns_true_for_uppercase_test_com_domain():
    assert is_valid_email("user@TEST.COM") is True


# "@test.com"-ын ард хоосон зай байвал хориглогдохгүй болохыг шалгана.
def test_is_valid_email_returns_true_for_test_com_with_trailing_space():
    assert is_valid_email("user@test.com ") is True


# Олон "@" тэмдэгтэй ч "@test.com"-оор төгссөн хаягийг хүчингүй гэж үзэхийг шалгана.
def test_is_valid_email_returns_false_for_multiple_at_signs_ending_in_test_com():
    assert is_valid_email("a@b@test.com") is False


# ---------------------------------------------------------------------------
# password_strength — эерэг тохиолдлууд ("strong")
# ---------------------------------------------------------------------------

# Үсэг, цифр хоёуланг агуулсан 8-аас урт нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_letters_and_digits():
    assert password_strength("password123") == "strong"


# Том үсэг, цифр агуулсан нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_uppercase_letters_and_digits():
    assert password_strength("ABCD1234") == "strong"


# Үсэг, цифр дээр тусгай тэмдэгт нэмэгдсэн нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_letters_digits_and_symbols():
    assert password_strength("abc123!@#") == "strong"


# Кирилл үсэг, цифр агуулсан нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_cyrillic_letters_and_digits():
    assert password_strength("нууцүг12") == "strong"


# ---------------------------------------------------------------------------
# password_strength — сөрөг тохиолдлууд ("medium", "weak", алдаа)
# ---------------------------------------------------------------------------

# Зөвхөн үсгээс бүрдсэн хангалттай урт нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_letters_only():
    assert password_strength("abcdefghij") == "medium"


# Зөвхөн цифрээс бүрдсэн хангалттай урт нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_digits_only():
    assert password_strength("1234567890") == "medium"


# Зөвхөн тусгай тэмдэгтээс бүрдсэн нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_symbols_only():
    assert password_strength("!@#$%^&*") == "medium"


# Цифр, тусгай тэмдэгттэй боловч үсэггүй нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_digits_and_symbols_without_letters():
    assert password_strength("1234!@#$") == "medium"


# Үсэг, тусгай тэмдэгттэй боловч цифргүй нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_letters_and_symbols_without_digits():
    assert password_strength("abcd!@#$") == "medium"


# Богино нууц үг "weak" болохыг шалгана.
def test_password_strength_returns_weak_for_short_password():
    assert password_strength("abc") == "weak"


# Үсэг, цифр хоёулаа байсан ч богино нууц үг "weak" болохыг шалгана.
def test_password_strength_returns_weak_for_short_password_with_letter_and_digit():
    assert password_strength("a1") == "weak"


# None дамжуулахад TypeError шидэхийг шалгана.
def test_password_strength_raises_type_error_for_none():
    with pytest.raises(TypeError):
        password_strength(None)


# Бүхэл тоо дамжуулахад TypeError шидэхийг шалгана.
def test_password_strength_raises_type_error_for_integer():
    with pytest.raises(TypeError):
        password_strength(12345678)


# ---------------------------------------------------------------------------
# password_strength — хилийн утгууд
# ---------------------------------------------------------------------------

# Хоосон мөр "weak" болохыг шалгана.
def test_password_strength_returns_weak_for_empty_string():
    assert password_strength("") == "weak"


# Яг 7 тэмдэгттэй (хилээс нэгээр дутуу) үсэг-цифртэй нууц үг "weak" болохыг шалгана.
def test_password_strength_returns_weak_for_seven_chars_with_letters_and_digits():
    assert password_strength("abc1234") == "weak"


# Яг 7 тэмдэгттэй зөвхөн цифрэн нууц үг "weak" болохыг шалгана.
def test_password_strength_returns_weak_for_seven_digits():
    assert password_strength("1234567") == "weak"


# Яг 8 тэмдэгттэй (хил дээр) үсэг-цифртэй нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_exactly_eight_chars_with_letters_and_digits():
    assert password_strength("abcd1234") == "strong"


# Яг 8 тэмдэгттэй зөвхөн үсгэн нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_exactly_eight_letters():
    assert password_strength("abcdefgh") == "medium"


# Яг 8 тэмдэгттэй зөвхөн цифрэн нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_exactly_eight_digits():
    assert password_strength("12345678") == "medium"


# Яг 9 тэмдэгттэй (хилээс нэгээр илүү) үсэг-цифртэй нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_nine_chars_with_letters_and_digits():
    assert password_strength("abcd12345") == "strong"


# Ганц үсэг, ганц цифртэй 8 тэмдэгт нууц үг "strong" болоход хангалттайг шалгана.
def test_password_strength_returns_strong_for_single_letter_and_single_digit_at_min_length():
    assert password_strength("a1!@#$%^") == "strong"


# 8 хоосон зайнаас бүрдсэн нууц үг "medium" болохыг шалгана.
def test_password_strength_returns_medium_for_eight_spaces():
    assert password_strength(" " * 8) == "medium"


# Маш урт үсэг-цифртэй нууц үг "strong" болохыг шалгана.
def test_password_strength_returns_strong_for_very_long_password():
    assert password_strength("a1" * 500) == "strong"
