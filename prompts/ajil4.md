# Ажил 4 — Synthetic өгөгдлийн prompt-ын хувилбарууд

- **Огноо:** 2026-12-14
- **Хэрэгсэл / модель:** Claude Code, Claude Fable 5.2 (`claude-fable-5-2`) — шинэ, хоосон context-той сесс (репогийн файл, `check_data.py`-г хараагүй)
- **Хувилбарын тоо:** 1. Эхний өгөгдөл `check_data.py`-ийн бүх шалгалтыг давсан тул prompt-ыг сайжруулж дахин үүсгүүлэх шаардлага гараагүй.

| Хувилбар | Гаралт | Шалгалтын үр дүн |
|---|---|---|
| v1 | [`users.csv`](../users.csv) (AI-ийн гаралт, өөрчлөлтгүй) | [`results/check-v1.txt`](../results/check-v1.txt) — асуудал олдсонгүй |

---

## v1

### Prompt

```text
20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV форматаар үүсгэ. Баганууд: name,email,age,country,role. Эхний мөр нь толгой. Өгөгдөл PII агуулаагүй, бодит мэт боловч бүрэн зохиомол байх ёстой.
```

Prompt-д санаатайгаар нэмээгүй зүйлс: насны муж, и-мэйл давтагдахгүй байх, хоосон утга байхгүй байх, и-мэйлийн домэйн. Эдгээрийг AI өөрөө хэрхэн шийдэхийг харах зорилготой байсан.

### AI-ийн гаралт (түүхий, өөрчлөлтгүй)

```csv
name,email,age,country,role
Anar Boldbaatar,anar.boldbaatar@example.com,29,Mongolia,admin
Solongo Erdenechuluun,solongo.erdene@example.org,34,Mongolia,editor
Temuulen Gantulga,temuulen.gantulga@example.net,22,Mongolia,viewer
Mira Kovalenko,mira.kovalenko@example.com,41,Ukraine,manager
Jonas Lindqvist,jonas.lindqvist@example.org,37,Sweden,developer
Aiko Tanemura,aiko.tanemura@example.net,26,Japan,designer
Rafael Monteiro,rafael.monteiro@example.com,45,Brazil,analyst
Leila Haddadi,leila.haddadi@example.org,31,Morocco,editor
Tobias Brenner,tobias.brenner@example.net,52,Germany,manager
Nadia Petrescu,nadia.petrescu@example.com,28,Romania,developer
Owen Whitlock,owen.whitlock@example.org,39,Canada,support
Priya Venkataraman,priya.venkat@example.net,33,India,analyst
Mateo Carrizo,mateo.carrizo@example.com,24,Argentina,viewer
Hana Dvorakova,hana.dvorakova@example.org,47,Czechia,admin
Kwame Oseitutu,kwame.oseitutu@example.net,36,Ghana,developer
Elif Karadeniz,elif.karadeniz@example.com,30,Turkey,designer
Minjun Seo,minjun.seo@example.org,27,South Korea,support
Clara Fontaine,clara.fontaine@example.net,58,France,manager
Daniyar Sarsenov,daniyar.sarsenov@example.com,43,Kazakhstan,analyst
Isla Macrae,isla.macrae@example.org,19,New Zealand,viewer
```
