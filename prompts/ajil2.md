# Ажил 2 — Prompt ба AI-ийн түүхий гаралт

- **Огноо:** 2026-12-14
- **Хэрэгсэл / модель:** Claude Code, Claude Fable 5.2 (`claude-fable-5-2`)
- Хоёр prompt-ийг тус тусдаа, шинэ хоосон context-той сесст өгсөн (нэг нь нөгөөгийнхөө оролт, гаралтыг хараагүй; репогийн файл уншаагүй; тест ажиллуулаагүй).
- Оролдлогын тоо: тус бүр 1. Гаралтыг засалгүйгээр файлд хадгалсан.

| | Prompt A — спецификаци + код | Prompt B — зөвхөн код |
|---|---|---|
| AI-д өгсөн оролт | `validators.py` бүтнээр (docstring + код) | `validators.py`-ийн хоёр функц, docstring-гүй |
| AI-ийн түүхий гаралт | [`tests_ai/test_validators.py`](../tests_ai/test_validators.py) — засахаас өмнөх commit дэх хувилбар | [`tests_ai_code_only/test_validators.py`](../tests_ai_code_only/test_validators.py) |
| Тестийн тоо | 48 | 40 |
| Анхны код дээрх үр дүн | 9 унасан, 39 тэнцсэн — [`results/pytest-ai-before.txt`](../results/pytest-ai-before.txt) | 0 унасан, 40 тэнцсэн — [`results/pytest-ai-code-only.txt`](../results/pytest-ai-code-only.txt) |

---

## Prompt A — файл бүтнээр (спецификаци + код)

````text
Чи туршлагатай Python QA инженер. Доор `validators.py` файлыг БҮТНЭЭР нь өгөв. Файлын эхэн дэх docstring нь СПЕЦИФИКАЦИ (бизнесийн шаардлага), доорх функцууд нь ХЭРЭГЖҮҮЛЭЛТ.

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

Даалгавар: энэ модульд pytest нэгжийн тестүүд бич.

Заавар:
1. Үнэний эх сурвалж нь СПЕЦИФИКАЦИ. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич — кодын одоогийн үр дүнд тестийн хүлээлтийг БҮҮ тааруул. Ийм тест одоогийн код дээр унах нь зөв.
2. Спецификацийн дүрэм бүрийг (is_valid_email 1–4, password_strength-ийн 3 түвшин) эерэг, сөрөг, хилийн утгаар шалга.
3. Тест бүр нэг л зүйл шалгадаг, нэр нь юу шалгаж байгааг хэлдэг байг. Тест бүрийн дээр аль дүрмийг шалгаж байгааг тайлбараар бич.
4. Спецификаци хариу өгдөггүй (тодорхойгүй) оролт байвал тестийг бичээд, тайлбарт `# ТОДОРХОЙГҮЙ:` гэж эхлүүлэн ямар тайлбарыг сонгосноо бич.
5. Тестийн файл `tests_ai/test_validators.py`-д хадгалагдана. `from validators import is_valid_email, password_strength` гэж импортлоно (pytest-ийн pythonpath тохируулагдсан). Зөвхөн pytest ашигла, өөр сан бүү нэм.
````

**Гаралт:** `tests_ai/test_validators.py` (48 тест). AI 8 оролтыг `# ТОДОРХОЙГҮЙ:` гэж тэмдэглэсэн.

---

## Prompt B — зөвхөн код (docstring-гүй)

````text
Чи туршлагатай Python QA инженер. Доор `validators.py` модулийн кодыг өгөв.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

Даалгавар: энэ модульд pytest нэгжийн тестүүд бич.

Заавар:
1. Функц бүрийг эерэг, сөрөг, хилийн утгаар шалга.
2. Тест бүр нэг л зүйл шалгадаг, нэр нь юу шалгаж байгааг хэлдэг байг. Тест бүрийн дээр юу шалгаж байгааг тайлбараар бич.
3. Тестийн файл `tests_ai_code_only/test_validators.py`-д хадгалагдана. `from validators import is_valid_email, password_strength` гэж импортлоно (pytest-ийн pythonpath тохируулагдсан). Зөвхөн pytest ашигла, өөр сан бүү нэм.
````

**Гаралт:** `tests_ai_code_only/test_validators.py` (40 тест).
