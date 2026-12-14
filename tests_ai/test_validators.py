"""
validators.py модулийн pytest нэгжийн тестүүд.

Үнэний эх сурвалж нь модулийн docstring дэх СПЕЦИФИКАЦИ.
Хэрэгжүүлэлт спецификациас зөрсөн газар тест УНАХ ёстой — энэ нь зөв үр дүн.

Спецификаци хариу өгдөггүй оролтыг `# ТОДОРХОЙГҮЙ:` гэсэн тайлбартай тестээр
тэмдэглэж, ямар тайлбарыг сонгосноо бичсэн.
"""

from validators import is_valid_email, password_strength


# ===========================================================================
# is_valid_email — бүх дүрэм биелсэн (эерэг) тохиолдол
# ===========================================================================

# Дүрэм 1–4 бүгд биелсэн: спецификацид жишээ болгосон хамгийн богино домэйн (b.co).
def test_email_minimal_valid_address_is_accepted():
    assert is_valid_email("a@b.co") is True


# Дүрэм 1–4 бүгд биелсэн: ердийн, өргөн хэрэглэгддэг хэлбэрийн хаяг.
def test_email_typical_valid_address_is_accepted():
    assert is_valid_email("user@example.com") is True


# ===========================================================================
# is_valid_email — Дүрэм 1: '@' тэмдэгт яг НЭГ байх ёстой
# ===========================================================================

# Дүрэм 1 (сөрөг): '@' огт байхгүй.
def test_email_without_at_sign_is_rejected():
    assert is_valid_email("userexample.com") is False


# Дүрэм 1 (хил, 0 ширхэг '@'): хоосон мөрөнд '@' байхгүй.
def test_email_empty_string_is_rejected():
    assert is_valid_email("") is False


# Дүрэм 1 (хил, 2 ширхэг '@'): хоёр '@' дараалсан.
def test_email_with_two_consecutive_at_signs_is_rejected():
    assert is_valid_email("a@@b.co") is False


# Дүрэм 1 (сөрөг): хоёр '@' өөр өөр байрлалд.
def test_email_with_two_separated_at_signs_is_rejected():
    assert is_valid_email("a@b@c.co") is False


# Дүрэм 1 (сөрөг): гурван '@' — "яг нэг"-ээс олон.
def test_email_with_three_at_signs_is_rejected():
    assert is_valid_email("a@b@c@d.co") is False


# ===========================================================================
# is_valid_email — Дүрэм 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой
# ===========================================================================

# Дүрэм 2 (сөрөг): домэйн хэсэгт цэг огт байхгүй.
def test_email_domain_without_dot_is_rejected():
    assert is_valid_email("a@bco") is False


# Дүрэм 2 (сөрөг): цэг зөвхөн '@'-ийн ӨМНӨ байгаа нь тооцогдохгүй.
def test_email_dot_only_before_at_sign_is_rejected():
    assert is_valid_email("a.b@co") is False


# Дүрэм 2 (сөрөг, хил): '@'-ийн дараах хэсэг бүр хоосон тул цэг байхгүй.
def test_email_with_empty_domain_is_rejected():
    assert is_valid_email("a@") is False


# Дүрэм 2 (эерэг, хил): домэйнд яг нэг цэг байхад хангалттай.
def test_email_domain_with_exactly_one_dot_is_accepted():
    assert is_valid_email("user@example.org") is True


# Дүрэм 2 (эерэг): домэйнд олон цэг байж болно ("дор хаяж нэг").
def test_email_domain_with_multiple_dots_is_accepted():
    assert is_valid_email("user@mail.example.co.uk") is True


# Дүрэм 2 (эерэг): '@'-ийн өмнө цэг байх нь домэйний цэгийг үгүйсгэхгүй.
def test_email_with_dot_in_local_part_and_in_domain_is_accepted():
    assert is_valid_email("first.last@example.com") is True


# ТОДОРХОЙГҮЙ: домэйн цэгээр ЭХЭЛСЭН ("a@.co") тохиолдлыг спецификаци хэлээгүй.
# Дүрэм 2-ыг үгчлэн уншвал ("дор хаяж нэг '.' байх") биелж байгаа тул True гэж сонгов.
def test_email_domain_starting_with_dot_is_accepted_by_literal_rule():
    assert is_valid_email("a@.co") is True


# ТОДОРХОЙГҮЙ: домэйн цэгээр ТӨГССӨН ("a@b.") тохиолдлыг спецификаци хэлээгүй.
# Дүрэм 2-ыг үгчлэн уншвал цэг байгаа тул True гэж сонгов.
def test_email_domain_ending_with_dot_is_accepted_by_literal_rule():
    assert is_valid_email("a@b.") is True


# ===========================================================================
# is_valid_email — Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
# ===========================================================================

# Дүрэм 3 (сөрөг): '@'-ийн өмнөх хэсэг хоосон.
def test_email_with_empty_local_part_is_rejected():
    assert is_valid_email("@b.co") is False


# Дүрэм 3 (сөрөг): хоосон локал хэсэг, бусад талаараа ердийн домэйн.
def test_email_with_empty_local_part_and_normal_domain_is_rejected():
    assert is_valid_email("@example.com") is False


# Дүрэм 3 (эерэг, хил): локал хэсэг яг нэг тэмдэгт байхад хангалттай.
def test_email_with_single_character_local_part_is_accepted():
    assert is_valid_email("x@example.com") is True


# ТОДОРХОЙГҮЙ: локал хэсэг зөвхөн хоосон зайнаас тогтвол "хоосон" гэж үзэх эсэхийг
# спецификаци хэлээгүй. Үгчлэн уншвал урт нь 0 биш тул "хоосон биш" → True гэж сонгов.
def test_email_with_whitespace_only_local_part_is_accepted_by_literal_rule():
    assert is_valid_email(" @b.co") is True


# ===========================================================================
# is_valid_email — Дүрэм 4: test.com домэйныг хүлээж авахгүй
# ===========================================================================

# Дүрэм 4 (сөрөг): домэйн нь яг test.com.
def test_email_at_test_com_domain_is_rejected():
    assert is_valid_email("user@test.com") is False


# Дүрэм 4 (сөрөг): локал хэсэг ямар ч байсан test.com домэйн татгалзагдана.
def test_email_at_test_com_with_dotted_local_part_is_rejected():
    assert is_valid_email("first.last@test.com") is False


# Дүрэм 4 (эерэг, хил): нэр нь адил ч төгсгөл (TLD) өөр домэйн зөвшөөрөгдөнө.
def test_email_at_test_org_domain_is_accepted():
    assert is_valid_email("user@test.org") is True


# Дүрэм 4 (эерэг, хил): "test.com"-оор төгсдөг ч өөр домэйн (mytest.com) зөвшөөрөгдөнө.
def test_email_at_domain_merely_ending_with_test_com_is_accepted():
    assert is_valid_email("user@mytest.com") is True


# Дүрэм 4 (эерэг, хил): "test.com"-оор эхэлдэг ч өөр домэйн (test.com.mn) зөвшөөрөгдөнө.
def test_email_at_domain_merely_starting_with_test_com_is_accepted():
    assert is_valid_email("user@test.com.mn") is True


# Дүрэм 4 (эерэг): "test.com" нь локал хэсэгт байх нь домэйнд нөлөөлөхгүй.
def test_email_with_test_com_in_local_part_is_accepted():
    assert is_valid_email("test.com@example.org") is True


# ТОДОРХОЙГҮЙ: том үсгээр бичсэн TEST.COM-ыг спецификаци хэлээгүй.
# Домэйн нэр том/жижиг үсэг ялгадаггүй тул ижил домэйн гэж үзэж False гэж сонгов.
def test_email_at_uppercase_test_com_domain_is_rejected():
    assert is_valid_email("user@TEST.COM") is False


# ТОДОРХОЙГҮЙ: test.com-ын дэд домэйн (mail.test.com) хориотой эсэхийг спецификаци
# хэлээгүй. "test.com домэйн" гэснийг яг тэр домэйн гэж үгчлэн ойлгож True гэж сонгов.
def test_email_at_subdomain_of_test_com_is_accepted_by_literal_rule():
    assert is_valid_email("user@mail.test.com") is True


# ===========================================================================
# password_strength — 'weak': урт < 8
# ===========================================================================

# 'weak' (хил, урт = 0): хоосон нууц үгийн урт 8-аас бага.
def test_password_empty_string_is_weak():
    assert password_strength("") == "weak"


# 'weak' (хил, урт = 1): нэг тэмдэгт.
def test_password_single_character_is_weak():
    assert password_strength("a") == "weak"


# 'weak' (хил, урт = 7): тоо, үсэг хоёулаа байсан ч урт дутуу бол weak.
def test_password_seven_chars_with_digit_and_letter_is_weak():
    assert password_strength("abc1234") == "weak"


# 'weak' (урт = 7): зөвхөн үсэг.
def test_password_seven_letters_is_weak():
    assert password_strength("abcdefg") == "weak"


# 'weak' (урт = 7): зөвхөн тоо.
def test_password_seven_digits_is_weak():
    assert password_strength("1234567") == "weak"


# ===========================================================================
# password_strength — 'medium': урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
# ===========================================================================

# 'medium' (хил, урт = 8): зөвхөн үсэг — тоо дутуу.
def test_password_eight_letters_without_digit_is_medium():
    assert password_strength("abcdefgh") == "medium"


# 'medium' (хил, урт = 8): зөвхөн тоо — үсэг дутуу.
def test_password_eight_digits_without_letter_is_medium():
    assert password_strength("12345678") == "medium"


# 'medium' (урт > 8): урт их байсан ч тоо дутуу бол strong болохгүй.
def test_password_long_letters_without_digit_is_medium():
    assert password_strength("abcdefghijklmnopqrst") == "medium"


# 'medium' (урт > 8): урт их байсан ч үсэг дутуу бол strong болохгүй.
def test_password_long_digits_without_letter_is_medium():
    assert password_strength("12345678901234567890") == "medium"


# 'medium': үсэг + тусгай тэмдэгт — тусгай тэмдэгт тоог орлохгүй.
def test_password_letters_and_symbols_without_digit_is_medium():
    assert password_strength("abcd!@#$") == "medium"


# 'medium': тоо + тусгай тэмдэгт — тусгай тэмдэгт үсгийг орлохгүй.
def test_password_digits_and_symbols_without_letter_is_medium():
    assert password_strength("1234!@#$") == "medium"


# ТОДОРХОЙГҮЙ: тоо БА үсэг ХОЁУЛАА дутуу (зөвхөн тусгай тэмдэгт) тохиолдлыг спецификаци
# шууд хэлээгүй. "ЭСВЭЛ"-ийг хамруулсан (inclusive) утгаар ойлгож medium гэж сонгов.
def test_password_eight_symbols_without_digit_and_letter_is_medium():
    assert password_strength("!@#$%^&*") == "medium"


# ТОДОРХОЙГҮЙ: хоосон зайг уртад тооцох эсэхийг спецификаци хэлээгүй. Тэмдэгт бүрийг
# (хоосон зайг оролцуулан) уртад тоолно гэж үзэв: 8 зай → урт 8, тоо/үсэг үгүй → medium.
def test_password_eight_spaces_is_medium():
    assert password_strength(" " * 8) == "medium"


# ===========================================================================
# password_strength — 'strong': урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй
# ===========================================================================

# 'strong' (хил, урт = 8): тоо, үсэг хоёулаа байгаа.
def test_password_eight_chars_with_digit_and_letter_is_strong():
    assert password_strength("abcd1234") == "strong"


# 'strong' (хил, урт = 9): хилээс нэгээр их урт.
def test_password_nine_chars_with_digit_and_letter_is_strong():
    assert password_strength("abcde1234") == "strong"


# 'strong' (хил, "дор хаяж нэг тоо"): 7 үсэг + яг нэг тоо хангалттай.
def test_password_with_exactly_one_digit_is_strong():
    assert password_strength("abcdefg1") == "strong"


# 'strong' (хил, "дор хаяж нэг үсэг"): 7 тоо + яг нэг үсэг хангалттай.
def test_password_with_exactly_one_letter_is_strong():
    assert password_strength("1234567a") == "strong"


# 'strong': том үсэг ч мөн "үсэг"-т тооцогдоно.
def test_password_with_uppercase_letters_and_digits_is_strong():
    assert password_strength("ABCD1234") == "strong"


# 'strong': тусгай тэмдэгт нэмэгдсэн ч тоо, үсэг байгаа тул strong хэвээр.
def test_password_with_digit_letter_and_symbols_is_strong():
    assert password_strength("ab12!@#$") == "strong"


# 'strong' (урт >> 8): маш урт, тоо үсэг холимог.
def test_password_long_with_digit_and_letter_is_strong():
    assert password_strength("a1" * 50) == "strong"


# ТОДОРХОЙГҮЙ: "үсэг" гэдэгт латин бус (кирилл) үсэг орох эсэхийг спецификаци хэлээгүй.
# Аливаа цагаан толгойн үсгийг үсэг гэж үзэв: 6 кирилл үсэг + 2 тоо → strong.
def test_password_with_cyrillic_letters_and_digits_is_strong():
    assert password_strength("нууцүг12") == "strong"
