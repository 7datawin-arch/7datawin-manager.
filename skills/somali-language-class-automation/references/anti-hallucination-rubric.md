# Anti-Hallucination Linguistic Rubric (English & Arabic for Somali Learners)

When teaching up to 200K students automatically, one hallucinated vowel, fake idiom, or mismatched quiz answer spreads at scale. Follow these hard rules before running `scripts/verify_lesson.py`.

## 1. Universal Grounding Rules

1. **Zero invented facts**: Never fabricate word origins (etymologies), fake grammar rules, fake idioms, or unverified dictionary/Quranic/Hadith citations. If uncertain about an Arabic broken plural, root (`جذر`), or English phrasal verb nuance, verify against a standard reference or omit the claim.
2. **Closed-syllabus quizzes**: Every quiz question MUST test one exact item taught in the current lesson (`vocabulary[].target` or `grammar_tip`). Never introduce an untaught exception inside a quiz question.
3. **One source of truth**: Author the `LessonSpec` JSON once, validate it with `scripts/verify_lesson.py`, then render every channel (Telegram, WhatsApp, Substack, Anki CSV) deterministically with `scripts/render_class_pack.py`. Never manually rewrite or re-prompt each channel separately.

## 2. Arabic (العربية) Verification Rules

1. **Always declare register (`dialect_tag`)**: Tag every lesson explicitly as `MSA (Fusha)` or a specific spoken dialect (`Egyptian`, `Gulf`, `Levantine`). Never mix MSA and dialect inside the same sentence without labeling it.
2. **Mandatory harakaat (`تشكيل`) on A1–B2**: Every target word, example sentence, and dialogue line must carry full, accurate vowel diacritics (`ـَ ـِ ـُ ـْ ـّ ـً ـٍ ـٌ`) so learners never guess pronunciation.
3. **Gender & number agreement check**:
   - Verify masculine/feminine agreement (`مُذَكَّر / مُؤَنَّث`) on nouns, adjectives, demonstratives (`هٰذَا / هٰذِهِ`), and verb prefixes (`يَكْتُبُ / تَكْتُبُ`).
   - Double-check broken plurals (`جَمْعُ التَّكْسِيرِ`) such as `كِتَابٌ -> كُتُبٌ` and `طَالِبٌ -> طُلَّابٌ`.
4. **Somali-friendly transliteration**:
   - Use consistent, readable phonetics tailored to Somali speakers (who already pronounce `c` for `ع`, `x` for `ح`, `q` for `ق`, `kh` for `خ`, `sh` for `ش`).
   - Example: `كَيْفَ حَالُكَ؟` -> `Kayfa xaaluka?` (explain both `x = ح` and `c = ع` naturally—Somali readers immediately get it!).
   - Never leave Latin characters inside Arabic fields or Arabic characters inside transliteration fields.

## 3. English Verification Rules

1. **Address Somali L1 interference traps explicitly**:
   - **`p` vs `b`**: Somali has no native `/p/`; highlight clear pronunciation cues (`park` vs `bark`, `pay` vs `bay`).
   - **Articles (`a / an / the`)**: Somali marks definiteness as a suffix (`-ka/-ta`); show concrete side-by-side pairs (`a job` = shaqo guud vs `the job` = shaqadaas gaarka ah).
   - **Auxiliary verbs (`do / does / did`) & continuous vs simple tenses**: Show exact `Sax` vs `Qalad badan` examples (`I am working now` vs `I work every day`).
2. **Natural collocations only**: Teach real everyday English (`make a decision`, `take a break`, `follow up`), never literal word-for-word translations from Somali (`do a decision` is wrong).
3. **Pronunciation clarity**: Pair simple Somali-readable syllable stress with IPA when helpful (e.g., `FOW-loh ap | /ˈfɒloʊ ʌp/`).
4. **Example grounding**: Every vocabulary `target` must appear naturally inside its own `example_target` sentence.
