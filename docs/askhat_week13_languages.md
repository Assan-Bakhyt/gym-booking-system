# Week 13 · Askhat · Two more languages: Kazakh and Chinese (FR-16)

Teacher's task: "2 add languages". The site now has 4: **EN · RU · KZ · 中文** (switch in the header, saved in the session).

## How it works (same system as Russian in week 12)
Pages are written in English. `TranslateMiddleware` takes the ready HTML and replaces every English text with the text of the chosen language.
| File | What |
|---|---|
| `booking/i18n.py` | RU dictionary + the engine (now for any language: `LANGS`) |
| `booking/i18n_kk.py` | KK: 449 texts, 69 rules for texts with numbers ("3 of 12 visits left"), week days |
| `booking/i18n_zh.py` | ZH: the same |
| exercise names | in `booking/data/exercises.json` (name.en / ru / kk / zh), the Workouts page takes the current language |

Search also works in every language: "йога" or "瑜伽" finds Yoga (`search_words()`).
Brand words stay in English on purpose: QUAT, Kaspi.kz, Visa, Mastercard, CVC, email.

## Rule for the team
New text on a page -> add one line to RU, KK and ZH. The test `test_askhat_FR16_all_dictionaries_have_the_same_texts` fails if a language misses a text, and `test_askhat_FR16_no_english_left_on_main_pages` checks 13 pages in all 3 languages.

## Where it is stored
The chosen language: in the session (cookie), key `lang`. Texts: in code files, not in the database (they change with the code, and the translation works without database queries).

## Tests
`test_askhat_FR16_kazakh_and_chinese`, `test_askhat_FR16_search_in_kazakh_and_chinese`, `test_askhat_FR16_all_dictionaries_have_the_same_texts`, `test_askhat_FR16_no_english_left_on_main_pages` (now RU + KK + ZH).
