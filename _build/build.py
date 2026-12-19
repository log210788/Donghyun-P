"""Builds Donghyun's Sanctuary page (index.html) from the shared Preply template.

Template: D:/Documents/Tony b/template/index_template.html  (rules: TEMPLATE_INSTRUCTIONS_FOR_AI.md / GEMINI.md)
Run:      python -I "D:/Documents/Donghyun P/_build/build.py"

Deliberate bends of the template rules for Donghyun:
  * vocabulary is A2–C1 (he is ~B1, basic conversation), not only B2–C2
  * L1 line shows Korean
  * 12 gentle polishes and 8 quiz questions
  * private family/health parts of the conversation are REDACTED (he called it "my private side")
  * extra "Next lesson, Melbourne prep & homework" card in the Practice tab
"""
import json, re, html as htmllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = ROOT.parent / "Tony b" / "template" / "index_template.html"
LOCAL_COPY = HERE / "index_template.html"   # copy kept with the build

TRANSCRIPT = ROOT / "transcripts" / "12-19-2026.txt"
REDACT = [("13:27", "15:55"), ("19:22", "20:29")]
REDACT_TEXT = "(A personal part of our conversation is not included here.)"
TEACHER, STUDENT = "Louie", "Donghyun"
TEACHER_RAW = ("Louis", "Lewis")

CHAPTERS = [
    ("00:00", "Chapter I • Hello from Korea & Vietnam"),
    ("01:05", "Chapter II • Why Real Conversation?"),
    ("02:26", "Chapter III • How Our Lessons Work"),
    ("05:40", "Chapter IV • Your Year: Glasses & Golf"),
    ("09:35", "Chapter V • Karaoke Culture"),
    ("13:27", "Chapter VI • Family & Travel in Asia"),
    ("19:00", "Chapter VII • A Quiet Christmas & New Films"),
    ("23:16", "Chapter VIII • Chicken Rice, Nha Trang & Vietnam"),
    ("26:03", "Chapter IX • Getting Ready for Melbourne"),
]

OVERRIDES = {
    ("16:02", "Lewis"): "Next year, my nieces and nephews are coming to Japan. So every year we go to Japan on holiday.",
    ("19:00", "Dong Heng"): "Oh, yes. We usually celebrate the end of the year and Christmas, but this year we will just take a rest at home.",
    ("20:49", "Dong Heng"): "Yeah, my parents live in Busan, in Korea, so Busan is very far from Seoul. So, yeah, I think won't come here. So I think we can't meet this year.",
    ("24:26", "Dong Heng"): "Nha Trang, yeah, Nha Trang. I met my wife in Nha Trang.",
    ("24:40", "Dong Heng"): "I went to Nha Trang with my brother, and my wife went to Nha Trang with her friend, and we met. Yeah, so.",
    ("29:52", "Lewis"): "Oh, no, it's your time. Thank you very much. I will send the transcript over to you later, so you'll get your link as well. If you have any questions at all, just let me know, and I hope you and your family have an easy, relaxing Christmas period. But yeah, thank you very much for your time, and I hope to see you soon. I hope to see you soon.",
}

# Note-taker (ASR) fixes: (raw text, actual, time, speaker, note)
ASR = [
    ("Dong Heng", "Donghyun", "00:00", TEACHER, "The note-taker wrote your name as 'Dong Heng'."),
    ("60 to 8 weeks", "6 to 8 weeks", "02:48", TEACHER, "Louie said six to eight weeks, not sixty!"),
    ("Natron Natron", "Nha Trang", "24:14", STUDENT, "The note-taker heard the Vietnamese beach city Nha Trang as 'Natron'."),
    ("Choy oy, Choy oy", "Trời ơi, trời ơi", "24:52", TEACHER, "Vietnamese for 'Oh my goodness!'"),
    ("Lunch-O", "newly released", "21:33", STUDENT, "Probably 'newly released' (new release) movies."),
    ("Dom,", "Donghyun,", "29:37", TEACHER, "Louie said your name; the note-taker heard 'Dom'."),
]

# key, word, ipa, pos, level, cat, definition, korean, patterns
VOCAB = [
    ("international", "international company", "/ˌɪn.təˈnæʃ.ən.əl/", "adjective", "B1", "work", "A company that works in many countries.", "국제적인 회사 / 외국계 기업", ["international companies"]),
    ("tutor", "tutor", "/ˈtjuː.tər/", "noun", "B1", "learning", "A private teacher.", "과외 선생님 / 튜터", ["tutors"]),
    ("react", "react", "/riˈækt/", "verb", "B1", "learning", "To answer or do something because of what someone said.", "반응하다", ["react"]),
    ("cadence", "cadence", "/ˈkeɪ.dəns/", "noun", "C1", "learning", "The rhythm and rise and fall of your voice when you speak.", "말의 리듬 / 억양", ["cadence"]),
    ("mimic", "mimic", "/ˈmɪm.ɪk/", "verb", "B2", "learning", "To copy how someone speaks or moves.", "흉내 내다 / 따라 하다", ["mimic"]),
    ("comprehension", "comprehension", "/ˌkɒm.prɪˈhen.ʃən/", "noun", "B2", "learning", "How well you understand what you hear or read.", "이해력", ["comprehension"]),
    ("fluidity", "fluidity / flow", "/fluˈɪd.ə.ti/", "noun", "C1", "learning", "Speaking smoothly, without stopping. Also: fluency.", "유창함 / 말의 흐름", ["fluidity"]),
    ("transcript", "transcript", "/ˈtræn.skrɪpt/", "noun", "B2", "learning", "A written copy of everything that was said.", "녹취록 / 대화 기록", ["transcript"]),
    ("translation", "translation", "/trænsˈleɪ.ʃən/", "noun", "B1", "learning", "Words changed from one language into another.", "번역", ["translation"]),
    ("useful", "useful", "/ˈjuːs.fəl/", "adjective", "A2", "everyday", "Helping you to do something.", "유용한 / 쓸모 있는", ["useful"]),
    ("glasses", "glasses", "/ˈɡlɑː.sɪz/", "noun", "A2", "everyday", "You wear them to see better. Always plural: a pair of glasses.", "안경", ["glasses"]),
    ("worth-it", "worth it", "/ˈwɜːθ ɪt/", "phrase", "B1", "everyday", "Good enough for the money or time you spent.", "그만한 가치가 있는", ["worth it"]),
    ("sight", "(good) eyesight", "/ˈaɪ.saɪt/", "noun", "B1", "everyday", "How well you can see. Say: I have very good eyesight.", "시력", ["sight"]),
    ("hobby", "hobby", "/ˈhɒb.i/", "noun", "A2", "everyday", "Something you enjoy doing in your free time.", "취미", ["hobby"]),
    ("client", "client", "/ˈklaɪ.ənt/", "noun", "B1", "work", "A person or company that pays for your services.", "고객 / 거래처", ["client"]),
    ("golf-course", "golf course", "/ˈɡɒlf ˌkɔːs/", "noun", "B1", "everyday", "A big outdoor area where you play golf.", "골프장", ["golf courses", "golf course"]),
    ("countryside", "countryside", "/ˈkʌn.tri.saɪd/", "noun", "B1", "travel", "Land with fields and farms, away from cities.", "시골 / 전원", ["countryside"]),
    ("driving-range", "golf range (driving range)", "/ˈdraɪ.vɪŋ ˌreɪndʒ/", "noun", "B1", "everyday", "A place to practise hitting golf balls. Natives usually say 'driving range'.", "골프 연습장", ["golf range"]),
    ("swing", "swing", "/swɪŋ/", "noun", "B1", "everyday", "The movement when you hit the golf ball.", "스윙", ["Swings"]),
    ("karaoke", "karaoke", "/ˌkær.iˈəʊ.ki/", "noun", "A2", "everyday", "Singing songs with music and words on a screen.", "노래방 / 가라오케", ["Karaoke"]),
    ("spare-time", "spare time", "/ˌspeə ˈtaɪm/", "noun", "A2", "everyday", "Free time, when you are not working.", "여가 시간", ["spare time"]),
    ("culture", "karaoke culture", "/ˈkʌl.tʃər/", "noun", "B1", "travel", "The habits and traditions of a group of people.", "문화", ["karaoke culture"]),
    ("curious", "curious", "/ˈkjʊə.ri.əs/", "adjective", "B1", "everyday", "Wanting to know more about something.", "궁금한 / 호기심 있는", ["curious"]),
    ("nieces-nephews", "nieces and nephews", "/ˈniː.sɪz ən ˈnef.juːz/", "noun", "B1", "family", "Your brother's or sister's daughters (nieces) and sons (nephews).", "조카들", ["nieces and nephews"]),
    ("transit", "transit", "/ˈtræn.zɪt/", "noun", "B1", "travel", "A stop in a country on the way to another country.", "경유 / 환승", ["transit"]),
    ("brother-in-law", "brother-in-law", "/ˈbrʌð.ər.ɪn.lɔː/", "noun", "B1", "family", "Your sister's husband, or your husband's/wife's brother.", "매형 / 처남 / 시아주버니", ["brother-in-law"]),
    ("in-laws", "in-laws", "/ˈɪn.lɔːz/", "noun", "B2", "family", "The family of your husband or wife.", "사돈 / 처가 / 시댁", ["in-laws"]),
    ("cruise-ship", "cruise ship", "/ˈkruːz ˌʃɪp/", "noun", "B1", "travel", "A big ship for holidays at sea.", "크루즈선 / 유람선", ["cruise ship"]),
    ("celebrations", "celebrations", "/ˌsel.əˈbreɪ.ʃənz/", "noun", "B1", "everyday", "Special events or parties for a happy occasion.", "축하 행사 / 기념", ["celebrations"]),
    ("cinema", "cinema", "/ˈsɪn.ə.mə/", "noun", "A2", "everyday", "UK word for movie theater.", "영화관", ["cinema"]),
    ("regret", "regret", "/rɪˈɡret/", "verb", "B1", "everyday", "To feel sorry about something you did. Say: I regret going…", "후회하다", ["regret"]),
    ("traditional-dish", "traditional dish", "/trəˈdɪʃ.ən.əl dɪʃ/", "noun phrase", "B1", "travel", "A famous food from a country's history.", "전통 음식", ["traditional dish"]),
    ("business-trip", "business trip", "/ˈbɪz.nɪs ˌtrɪp/", "noun", "B1", "work", "Travel for your job.", "출장", ["business trip"]),
    ("stressful", "stressful", "/ˈstres.fəl/", "adjective", "B1", "work", "Making you feel worried or nervous.", "스트레스가 많은", ["stressful"]),
    ("unfamiliar", "unfamiliar (with)", "/ˌʌn.fəˈmɪl.i.ər/", "adjective", "B2", "work", "Not known to you; not used to something. Opposite: familiar with.", "익숙하지 않은 / 낯선", ["unfamiliar"]),
    ("hospitable", "hospitable", "/hɒsˈpɪt.ə.bəl/", "adjective", "B2", "travel", "Friendly and welcoming to guests.", "손님을 환대하는 / 친절한", ["hospitable"]),
    ("recommendation", "recommendation", "/ˌrek.ə.menˈdeɪ.ʃən/", "noun", "B1", "travel", "Telling someone something is good to try.", "추천", ["recommendation"]),
    ("accent", "accent", "/ˈæk.sənt/", "noun", "B1", "travel", "The way people from one place pronounce words.", "억양 / 말투", ["accent"]),
    ("patient", "patient", "/ˈpeɪ.ʃənt/", "adjective", "B1", "travel", "Calm, and happy to wait or explain again.", "인내심 있는", ["patient"]),
    ("whereabouts", "whereabouts", "/ˌweə.rəˈbaʊts/", "adverb", "B2", "travel", "Where, approximately. 'Whereabouts in Australia?'", "어디쯤", ["whereabouts"]),
]

STRENGTHS = [
    {"time": "01:05", "phrase": "\"I realized that I don't have enough experience to meet real foreign people.\"", "note": "You explained your goal clearly and honestly. That's exactly what a tutor needs to hear!"},
    {"time": "08:28", "phrase": "\"It might be a very big course.\"", "note": "Great use of 'might' to guess. Natives do this all the time."},
    {"time": "11:51", "phrase": "\"I am very curious about that… when your friends come to Vietnam, after dinner…\"", "note": "You asked a real follow-up question. This is the #1 skill for small talk."},
    {"time": "17:19", "phrase": "\"Ah, okay. Your brother-in-law is not Japanese.\"", "note": "You checked that you understood a complicated family story. Very natural!"},
    {"time": "23:16", "phrase": "\"When I went to Singapore last month for my business trip, I ate chicken rice.\"", "note": "A perfect past-tense story: when + went + ate."},
    {"time": "27:06", "phrase": "\"They always told me recommendations of their restaurants and dishes.\"", "note": "You shared a real experience with Australians. Great for your trip."},
]

POLISHES = [
    {"time": "05:45", "topic": "Eyes and eyesight", "said": "I have very good eye.", "natural": "I have very good eyesight.", "why": "'Good eye' sounds like you only have one eye (a pirate! 🏴‍☠️). Use 'eyesight'."},
    {"time": "05:45", "topic": "look + adjective", "said": "You are very looks like smart.", "natural": "You look very smart.", "why": "look + adjective (look smart, look tired). 'Look like' + noun (look like a teacher)."},
    {"time": "01:05", "topic": "Still true now: present perfect", "said": "I had been studying English for a long time.", "natural": "I have been studying English for a long time.", "why": "You are still studying, so use 'have been' (not 'had been')."},
    {"time": "01:05", "topic": "Experience (uncountable)", "said": "I don't have enough experiences to meet real foreign people.", "natural": "I haven't had much experience talking with people from other countries.", "why": "'Experience' (skill) is uncountable. 'Foreign people' can sound cold; 'people from other countries' is friendlier."},
    {"time": "26:20", "topic": "familiar vs unfamiliar", "said": "They very unfamiliar with speaking English, but I'm not.", "natural": "They're very used to speaking English, but I'm not.", "why": "'Unfamiliar' means NOT used to. You meant the opposite: they are used to it."},
    {"time": "21:33", "topic": "New films", "said": "I saw very new Lunch-O movies like Avengers and Dune.", "natural": "I saw some new releases, like Avengers and Dune.", "why": "'New release' = a film that has just come out."},
    {"time": "22:07", "topic": "regret + -ing", "said": "I'm very regret to go to the theater.", "natural": "I really regret going to the cinema.", "why": "'Regret' is a verb: I regret + -ing. No 'am'."},
    {"time": "11:51", "topic": "Plural agreement", "said": "When your friend come to Vietnam…", "natural": "When your friends come to Vietnam…", "why": "friends (plural) + come; one friend + comes."},
    {"time": "27:06", "topic": "Diplomatic English for business", "said": "They don't want to work hard.", "natural": "They have a really good work-life balance.", "why": "In Melbourne, say it this way. Australians will laugh and agree!"},
    {"time": "29:22", "topic": "Accompany", "said": "I wear a company, my client CEO.", "natural": "I'll be accompanying my client's CEO.", "why": "accompany = go with someone. Possessive: my client's CEO."},
    {"time": "20:49", "topic": "Negative 'think'", "said": "I think won't come here.", "natural": "I don't think they'll come here.", "why": "English puts the 'not' on 'think': I don't think they will…"},
    {"time": "08:46", "topic": "Golf range", "said": "I go to golf range because I wanted to see my real ball.", "natural": "I go to the driving range because I want to see where my ball really goes.", "why": "the + place; present tense for habits; 'see where my ball goes'."},
]

PLACES = [
    {"meta": "07:14 – 09:35", "badge": "Hobby", "title": "1. Golf: from Seoul to Oxford",
     "desc": "You started golf four years ago and now play with clients. In Oxford, some golf courses are so big they have train stations! In England there are more golf courses than driving ranges.",
     "quote": "\"From this year I go to golf club with my client… so it became my hobby.\"", "tags": ["golf-course", "driving-range"]},
    {"meta": "09:35 – 13:10", "badge": "Culture", "title": "2. Karaoke: Vietnam vs England",
     "desc": "In Vietnam everyone shares the mic. In England karaoke is rare: usually 3 a.m. and not very sober! Louie built his own karaoke system where guests choose songs from their phones.",
     "quote": "\"We don't have karaoke culture in England. It's very rare.\"", "tags": ["karaoke", "culture"]},
    {"meta": "23:16 – 23:55", "badge": "Food", "title": "3. Singapore: chicken rice",
     "desc": "On your business trip last month you tried Hainanese chicken rice, Singapore's national dish.",
     "quote": "\"I think it was kind of Singapore traditional dish. It was really delicious.\"", "tags": ["traditional-dish", "business-trip"]},
    {"meta": "24:14 – 25:06", "badge": "Travel Story", "title": "4. Nha Trang, Vietnam",
     "desc": "The beach city where you met your wife! A great story to tell at a business dinner.",
     "quote": "\"I went to Nha Trang with my brother, and my wife went with her friend, and we met.\"", "tags": []},
    {"meta": "26:09 – 29:37", "badge": "Business Trip", "title": "5. Melbourne & the Australian Open",
     "desc": "Last week of January, with your client's CEO. Australians are relaxed, hospitable and patient, and they love a joke. The accent is hard at first, but you will tune in quickly.",
     "quote": "\"They're very kind, hospitable. They love to joke.\"", "tags": ["hospitable", "accent", "patient"]},
]

QUIZ = [
    {"q": "1. My eyes are fine. I have very good ______.", "options": ["eyesight", "eye", "eyes sight"], "correct": 0, "explain": "eyesight = how well you see."},
    {"q": "2. With your new glasses you ______ very smart.", "options": ["look", "look like", "are looks"], "correct": 0, "explain": "look + adjective."},
    {"q": "3. I ______ English for four years (and I still am).", "options": ["have been studying", "had been studying", "study"], "correct": 0, "explain": "Still true now → present perfect."},
    {"q": "4. I really regret ______ that movie.", "options": ["watching", "to watch", "watch"], "correct": 0, "explain": "regret + -ing."},
    {"q": "5. Australians are used to speaking English. They're not ______ with it.", "options": ["unfamiliar", "hospitable", "patient"], "correct": 0, "explain": "unfamiliar = not used to."},
    {"q": "6. I practise my golf swing at the ______.", "options": ["driving range", "golf train", "cinema"], "correct": 0, "explain": "driving range = golf practice place."},
    {"q": "7. I don't think my parents ______ this year.", "options": ["will come", "won't come", "not come"], "correct": 0, "explain": "The 'not' goes on 'think'."},
    {"q": "8. Next month I'll be ______ my client's CEO to Melbourne.", "options": ["accompanying", "wearing", "following up"], "correct": 0, "explain": "accompany = go with."},
]

EXTRA_PRACTICE_CARD = """
      <div class="sanctuary-card rounded-3xl p-6 sm:p-8 space-y-4">
        <h3 class="font-serif text-2xl font-bold text-slatewarm-900">Next Lesson, Melbourne Prep &amp; Homework</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-stone-700 leading-relaxed">
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">📅 Next lessons</p>
            <p>1. Small talk for Melbourne: greetings, natural reactions, follow-up questions.<br>2. Client dinners &amp; the Australian Open: the Aussie accent and keeping the chat flowing.</p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🇦🇺 Aussie English starter pack</p>
            <p><b>G'day!</b> = Hello!<br><b>How're you going?</b> = How are you?<br><b>No worries.</b> = No problem / you're welcome.<br><b>this arvo</b> = this afternoon<br><b>I reckon…</b> = I think…</p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🏠 Homework (10 min)</p>
            <p>1. Say your Nha Trang story out loud in 1 minute.<br>2. Write 3 questions you could ask an Australian at dinner.<br>3. Listen to 10 minutes of ABC Australia (abc.net.au/listen) for the accent.</p></div>
        </div>
      </div>
"""


def parse_transcript():
    lines = TRANSCRIPT.read_text(encoding="utf-8-sig").splitlines()[1:]
    turns, cur = [], None
    for ln in lines:
        m = re.match(r"^(\S[^|]*?)\s*\|\s*(\d\d:\d\d)\s*$", ln.strip())
        if m:
            cur = [m.group(1).strip(), m.group(2), ""]
            turns.append(cur)
        elif cur and ln.strip():
            cur[2] = (cur[2] + " " + ln.strip()).strip()
    out, redacted = [], set()
    for spk, t, txt in turns:
        if (t, spk) in OVERRIDES:
            if OVERRIDES[(t, spk)] is None:
                continue
            txt = OVERRIDES[(t, spk)]
        r = next((r for r in REDACT if r[0] <= t <= r[1]), None)
        if r:
            if r not in redacted:
                redacted.add(r)
                out.append({"speaker": "Note", "time": r[0], "text": REDACT_TEXT})
            continue
        out.append({"speaker": TEACHER if spk in TEACHER_RAW else STUDENT, "time": t, "text": txt})
    return out


def esc(s):
    return htmllib.escape(s, quote=False)


def build():
    turns = parse_transcript()
    vocab = {k: dict(word=w, ipa=i, pos=p, level=l, cat=c, def_=d, ko=g, pats=pats)
             for k, w, i, p, l, c, d, g, pats in VOCAB}
    fixes_used = set()
    for n, t in enumerate(turns, 1):
        t["id"] = f"turn-{n}"
        h = esc(t["text"])
        # Rule 10 phase 1: hide ASR fixes behind tokens
        tokens = {}
        for j, (raw, actual, *_r) in enumerate(ASR):
            if raw in h:
                tok = f"@@FIX{j}@@"
                h = h.replace(raw, tok)
                tokens[tok] = (actual, raw)
                fixes_used.add(j)
        # phase 2: vocabulary wrapping (first occurrence per turn, never inside an existing tag)
        for key, it in vocab.items():
            for pat in sorted(it["pats"], key=len, reverse=True):
                rx = re.compile(r"(?<![\w-])(" + re.escape(pat) + r")(?![\w])", re.I)
                m = next((m for m in rx.finditer(h)
                          if h.rfind("<", 0, m.start()) <= h.rfind(">", 0, m.start())), None)
                if not m:
                    continue
                h = h[:m.start()] + f'<span class="vocab-mark" data-vkey="{key}" onclick="inspectVocab(\'{key}\')">{m.group(1)}</span>' + h[m.end():]
                if "time" not in it:
                    it["time"], it["turnId"] = t["time"], t["id"]
                    plain = htmllib.unescape(re.sub(r"<[^>]+>|@@FIX\d+@@", "", h))
                    i = plain.lower().find(pat.lower())
                    snippet = plain[max(0, i - 60): i + len(pat) + 60].strip()
                    it["quote"] = f"{t['speaker']} ({t['time']}): \"…{snippet}…\""
                break
        # phase 3: expand tokens
        for tok, (actual, raw) in tokens.items():
            pill = (f'<span class="asr-fix-pill" title="Note-taker misheard \'{esc(actual)}\' as \'{esc(raw)}\'">✨ Fixed: '
                    f'"{esc(actual)}" <span class="text-stone-400">(note-taker wrote: "{esc(raw)}")</span></span>')
            h = h.replace(tok, f"{esc(actual)} {pill}")
        t["html"] = h
    for k in [k for k, it in vocab.items() if "time" not in it]:
        print("WARNING: vocab not found in transcript, dropped:", k)
        vocab.pop(k)
    for start, title in CHAPTERS:
        first = next(t for t in turns if t["time"] >= start)
        first["chapterId"], first["chapterTitle"] = "chap-" + start.replace(":", ""), title

    vocab_db = {k: {"word": it["word"], "ipa": it["ipa"], "pos": it["pos"], "level": it["level"], "time": it["time"],
                    "turnId": it["turnId"], "cat": it["cat"], "def": it["def_"], "quote": it["quote"],
                    "l1": f"🇰🇷 {it['ko']}"} for k, it in vocab.items()}
    turn_js = [{k: t[k] for k in ("id", "chapterId", "chapterTitle", "speaker", "time", "html") if k in t} for t in turns]
    asr_js = [{"time": a[2], "speaker": a[3], "wrong": a[0], "right": a[1], "note": a[4]} for j, a in enumerate(ASR) if j in fixes_used]
    J = lambda o: json.dumps(o, ensure_ascii=False, indent=1).replace("</", "<\\/")

    config = {
        "studentName": STUDENT, "lessonNumber": "Lesson 01", "lessonDate": "19 December 2026",
        "lessonSubtitle": "First Lesson (Trial) • Real Conversation & Your Year",
        "l1FlagAndLabel": "🇰🇷 한국어:",
        "heroHeadingHtml": 'Welcome, Donghyun — Your <span class="text-autumn-700 italic font-semibold">Peaceful Sanctuary</span> for English',
        "heroIntroText": "Here is your tidy transcript from our first lesson, with timestamps. Hover over (or tap) a highlighted word to see its meaning, level and pronunciation, plus the word in Korean. The note-taker's hearing mistakes are fixed for you.",
        "defaultSpotlightKey": "hospitable" if "hospitable" in vocab_db else next(iter(vocab_db)),
    }
    data_block = f"""const LESSON_CONFIG = {J(config)};

    const VOCAB_DB = {J(vocab_db)};

    // Rule 2: defensive helpers
    function v(key, displayWord) {{
      const item = (typeof VOCAB_DB !== 'undefined' && VOCAB_DB[key]) ? VOCAB_DB[key] : null;
      const label = displayWord || (item ? item.word : key);
      return '<span class="vocab-mark" data-vkey="' + key + '" onclick="inspectVocab(\\'' + key + '\\')">' + label + '</span>';
    }}
    function fixBadge(corrected, rawMistake) {{
      return '<span class="asr-fix-pill">✨ Fixed: "' + corrected + '" <span class="text-stone-400">(note-taker wrote: "' + rawMistake + '")</span></span>';
    }}

    const TRANSCRIPT_TURNS = {J(turn_js)};

    const STUDENT_STRENGTHS = {J(STRENGTHS)};

    const GENTLE_POLISHES = {J(POLISHES)};

    const ASR_FIXES = {J(asr_js)};

    const CULTURAL_PLACES = {J(PLACES)};

    const FLASHCARD_KEYS = ['hospitable','unfamiliar','accent','business-trip','stressful','regret','sight','worth-it','client','driving-range','in-laws','whereabouts'].filter(k => VOCAB_DB[k]);
    const QUIZ_QUESTIONS = {J(QUIZ)};

    """
    src = TEMPLATE if TEMPLATE.exists() else LOCAL_COPY
    tpl = src.read_text(encoding="utf-8")
    if src == TEMPLATE:
        LOCAL_COPY.write_text(tpl, encoding="utf-8")
    a = tpl.index("const LESSON_CONFIG = {")
    b = tpl.index("// =========================================================================\n    // CORE APPLICATION ENGINE")
    out = tpl[:a] + data_block + tpl[b:]
    # Rules 5 & 6: guarded libraries + isolated render boundaries
    s = out.index("window.addEventListener('DOMContentLoaded', () => {\n      initHeaderAndHero();")
    e = out.index("});", s) + 3
    out = out[:s] + """function safeRender(name, fn) { try { fn(); } catch (err) { console.error('Error rendering ' + name, err); } }
    window.addEventListener('DOMContentLoaded', () => {
      safeRender('Header', initHeaderAndHero);
      safeRender('Transcript', renderTranscript);
      safeRender('Vocabulary', renderVocabGrid);
      safeRender('Fixes & Places', renderFixesAndPlaces);
      safeRender('Flashcards', renderFlashcard);
      safeRender('Quiz', renderQuiz);
      safeRender('Spotlight', () => { if (LESSON_CONFIG.defaultSpotlightKey) inspectVocab(LESSON_CONFIG.defaultSpotlightKey); });
      safeRender('Leaves', () => { rebuildLeaves(); animateLeaves(); });
      safeRender('Icons', () => { if (typeof lucide !== 'undefined' && lucide.createIcons) lucide.createIcons(); });
    });""" + out[e:]
    out = out.replace("      lucide.createIcons();\n      initVocabTooltips();",
                      "      if (typeof lucide !== 'undefined' && lucide.createIcons) lucide.createIcons();\n      if (typeof tippy === 'function') initVocabTooltips();")
    out = out.replace("if (typeof lucide !== 'undefined' && lucide.createIcons) lucide.createIcons();", "@@LUC@@")
    out = out.replace("lucide.createIcons();", "if (typeof lucide !== 'undefined' && lucide.createIcons) lucide.createIcons();")
    out = out.replace("@@LUC@@", "if (typeof lucide !== 'undefined' && lucide.createIcons) lucide.createIcons();")
    p = out.index('id="tab-panel-practice"')
    end = out.index("</section>", p)
    out = out[:end] + EXTRA_PRACTICE_CARD + "    " + out[end:]
    (ROOT / "index.html").write_text(out, encoding="utf-8")

    # Rule 7: pre-flight checks
    assert not [x for x in ("â€", "ðŸ", "Ã¤") if x in out], "mojibake"
    keys = set(re.findall(r'data-vkey=\\?"([\w-]+)', out)) - {"${key}"}
    assert keys <= set(vocab_db), keys - set(vocab_db)
    assert all(x in out for x in ("</html>", "</body>", "</script>"))
    assert not [w for w in ("pregnan", "fertility", "hospital", "condition", "hormone", "we're trying", "softies") if w in out.lower()], "private content leaked"
    print(f"OK: {len(turn_js)} turns, {len(vocab_db)} vocab, {len(asr_js)} ASR fixes, {len(out)} bytes")


if __name__ == "__main__":
    build()
