"""Builds Donghyun's Lesson 02 Sanctuary page (index.html) from the shared Preply template.

Run:      python -I "D:/Documents/Donghyun P/_build/build_lesson02.py"
Lesson 01 is kept at lesson-01.html (built by build.py).

Same bends as lesson 1: A2–C1 vocab, Korean L1 line, extra practice card.
Lesson 2 focus: lots of NEW vocabulary (Aussie slang, work idioms, Christmas words),
so every new word/idiom is highlighted in the transcript.
"""
import json, re, html as htmllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = ROOT.parent / "Tony b" / "template" / "index_template.html"
LOCAL_COPY = HERE / "index_template.html"

TRANSCRIPT = ROOT / "transcripts" / "12-20-2026.txt"
REDACT = []
REDACT_TEXT = "(A personal part of our conversation is not included here.)"
TEACHER, STUDENT = "Louie", "Donghyun"
TEACHER_RAW = ("Speaker 1", "Lewis", "Louis")
SPEAKER_MAP = {"Speaker 3": "🎬 Video clip"}

CHAPTERS = [
    ("00:00", "Chapter I • Networking at the Australian Open"),
    ("02:47", "Chapter II • Aussie Slang: G'day, Mate!"),
    ("07:16", "Chapter III • Relaxed Australians & the Trades"),
    ("09:44", "Chapter IV • Vegemite & 'Not My Cup of Tea'"),
    ("12:07", "Chapter V • A Cycling Race in Hanoi"),
    ("14:51", "Chapter VI • A Christmas Market: Bits and Bobs"),
    ("18:06", "Chapter VII • Work Idioms Match-Up"),
    ("29:35", "Chapter VIII • Christmas Crackers & Bad Jokes"),
]

OVERRIDES = {}

# Note-taker (ASR) fixes: (raw text, actual, time, speaker, note)
ASR = [
    ("golf competitions", "big events", "00:11", TEACHER, "Louie was asking about big sporting events, not golf."),
    ("Pure, yeah", "Sure, yeah", "05:25", STUDENT, "You said 'Sure', not 'Pure'."),
    ("bit and bobs", "bits and bobs", "16:17", TEACHER, "The phrase is always plural: bits and bobs."),
    ("Christmas crackdown", "Christmas cracker", "29:35", TEACHER, "A 'crackdown' is when police get strict. We meant a cracker!"),
    ("reborn", "a ribbon", "29:35", STUDENT, "You said 'ribbon'; the note-taker heard 'reborn'."),
    ("Reborn.", "Ribbon.", "30:07", TEACHER, "'Ribbon', not 'reborn'."),
]

# key, word, ipa, pos, level, cat, definition, korean, patterns
VOCAB = [
    ("networking", "networking", "/ˈnet.wɜː.kɪŋ/", "noun", "B2", "work", "Meeting people at events to build useful work relationships.", "인맥 쌓기 / 네트워킹", ["networking"]),
    ("sponsor", "sponsor", "/ˈspɒn.sər/", "noun", "B2", "work", "A company that pays for an event and puts its name on it.", "후원사 / 스폰서", ["sponsors"]),
    ("slang", "slang", "/slæŋ/", "noun", "B1", "aussie", "Very informal words used by a group or country.", "속어 / 은어", ["slang"]),
    ("gday-mate", "G'day, mate!", "/ɡəˈdeɪ meɪt/", "phrase", "B1", "aussie", "Australian for 'Hello, friend!'", "안녕, 친구! (호주식 인사)", ["G'day, mate", "G'day"]),
    ("how-you-going", "How you going?", "/haʊ jə ˈɡəʊ.ɪŋ/", "phrase", "B1", "aussie", "Australian for 'How are you?'. Answer: 'Good thanks, mate, you?'", "잘 지내? (호주식 인사)", ["How you going"]),
    ("bubbly", "bubbly", "/ˈbʌb.li/", "adjective", "B2", "people", "Happy, lively and full of energy.", "활발한 / 명랑한", ["bubbly"]),
    ("brighten-the-room", "brighten (up) the room", "/ˈbraɪ.tən ðə ruːm/", "idiom", "B2", "people", "To make everyone in a place feel happier just by arriving.", "분위기를 밝게 하다", ["brighten the room"]),
    ("part-and-parcel", "part and parcel (of)", "/ˌpɑːt ən ˈpɑː.səl/", "idiom", "C1", "aussie", "A normal, expected part of something. 'Drinking is part and parcel of sport in Australia.'", "~의 일부 / 당연한 부분", ["part of the par"]),
    ("expectations", "expectations", "/ˌek.spekˈteɪ.ʃənz/", "noun", "B1", "work", "What you think will happen. 'What are your expectations for the trip?'", "기대 / 예상", ["expectations"]),
    ("judgmental", "judgmental", "/dʒʌdʒˈmen.təl/", "adjective", "B2", "people", "Quick to criticise other people. Australians are NOT judgmental.", "남을 쉽게 판단하는 / 비판적인", ["judgmental"]),
    ("easygoing", "easygoing", "/ˌiː.ziˈɡəʊ.ɪŋ/", "adjective", "B2", "people", "Relaxed and not easily worried or annoyed.", "느긋한 / 태평한", ["easygoing"]),
    ("electrician", "electrician", "/ɪˌlekˈtrɪʃ.ən/", "noun", "B1", "work", "A person whose job is to fit and repair electrical wires.", "전기 기사", ["electrician"]),
    ("wiring", "wiring", "/ˈwaɪə.rɪŋ/", "noun", "B2", "work", "The electric wires inside a building.", "배선 / 전선", ["wiring"]),
    ("trades", "the trades", "/treɪdz/", "noun", "B2", "work", "Skilled hands-on jobs: electrician, plumber, carpenter.", "기술직 / 숙련 기능직", ["trades"]),
    ("plumber", "plumber", "/ˈplʌm.ər/", "noun", "B1", "work", "A person who fixes water pipes, toilets and sinks. (The 'b' is silent!)", "배관공", ["plumber"]),
    ("carpenter", "carpenter", "/ˈkɑː.pɪn.tər/", "noun", "B1", "work", "A person who makes and repairs things made of wood.", "목수", ["carpenter"]),
    ("high-demand", "in high demand", "/haɪ dɪˈmɑːnd/", "phrase", "B2", "work", "Wanted by a lot of people or companies.", "수요가 많은", ["high demand"]),
    ("vegemite", "Vegemite", "/ˈvedʒ.i.maɪt/", "noun", "B1", "aussie", "A salty, dark-brown spread Australians love on toast. Use a tiny bit!", "베지마이트 (호주식 짭짤한 스프레드)", ["Vegemite"]),
    ("cup-of-tea", "(not) my cup of tea", "/ˌkʌp əv ˈtiː/", "idiom", "B2", "idioms", "A polite way to say you (don't) like something.", "내 취향이 (아니)다", ["not my cup of tea", "my cup of tea"]),
    ("not-so-long-ago", "not so long ago", "/nɒt səʊ lɒŋ əˈɡəʊ/", "phrase", "B1", "everyday", "Recently; a short time ago. 'I woke up not so long ago.'", "얼마 전에 / 방금 전에", ["not so long ago"]),
    ("cycling-race", "cycling race", "/ˈsaɪ.klɪŋ reɪs/", "noun", "A2", "everyday", "A competition on bicycles.", "자전거 경주", ["cycling race"]),
    ("cross-country", "cross-country", "/ˌkrɒsˈkʌn.tri/", "adverb", "B2", "everyday", "Across a whole country, or across fields instead of roads.", "국토를 횡단하여 / 크로스컨트리", ["cross country"]),
    ("finishing-line", "finishing line", "/ˈfɪn.ɪ.ʃɪŋ laɪn/", "noun", "B1", "everyday", "The line at the end of a race. (US: finish line)", "결승선", ["finishing line"]),
    ("muddy", "muddy", "/ˈmʌd.i/", "adjective", "B1", "everyday", "Covered in mud (wet dirt).", "진흙투성이의", ["muddy"]),
    ("stationery", "stationery", "/ˈsteɪ.ʃən.ər.i/", "noun", "B2", "everyday", "Pens, pencils, erasers, paper. Spelling tip: stationERy = pEns, stationAry = not moving.", "문구류", ["stationary"]),
    ("bits-and-bobs", "bits and bobs", "/ˌbɪts ən ˈbɒbz/", "idiom", "B2", "idioms", "Small, different things. Very common in the UK & Australia.", "자잘한 것들 / 잡동사니", ["bits and bobs"]),
    ("idiom", "idiom", "/ˈɪd.i.əm/", "noun", "B2", "idioms", "A phrase whose meaning is different from its single words.", "관용구 / 숙어", ["idiom"]),
    ("wind-down", "wind down", "/waɪnd daʊn/", "phrasal verb", "B2", "idioms", "To slow down and relax, e.g. at the end of the year.", "서서히 마무리하다 / 긴장을 풀다", ["Wind down"]),
    ("take-turns", "take turns", "/teɪk tɜːnz/", "phrase", "B1", "idioms", "To do something one after the other. 'Let's take turns asking questions.'", "번갈아 하다 / 차례로 하다", ["take turns", "Take your turns"]),
    ("rule-out", "rule out", "/ruːl aʊt/", "phrasal verb", "B2", "idioms", "To decide something is not possible or not an option.", "배제하다 / 제외하다", ["rule out", "rule that out"]),
    ("settle-in", "settle in", "/ˈset.əl ɪn/", "phrasal verb", "B2", "idioms", "To get comfortable in a new home or job. 'It took me a year to settle in.'", "자리를 잡다 / 적응하다", ["settle in", "settle into"]),
    ("put-my-money-on", "put my money on", "/pʊt maɪ ˈmʌn.i ɒn/", "idiom", "B2", "idioms", "To be sure something will succeed. 'I'd put my money on plan A.'", "~에 걸다 / ~가 성공할 거라 확신하다", ["put my money on"]),
    ("get-ahead-of", "get ahead of", "/ɡet əˈhed əv/", "phrase", "B2", "idioms", "To do something early, before it becomes a problem.", "미리 앞서 처리하다", ["get ahead of", "Get ahead of"]),
    ("preemptively", "preemptively", "/priˈemp.tɪv.li/", "adverb", "C1", "work", "Doing something before a problem can happen.", "선제적으로 / 미리", ["preemptively"]),
    ("meet-a-deadline", "meet a deadline", "/miːt ə ˈded.laɪn/", "collocation", "B1", "work", "To finish work on time.", "마감 기한을 지키다", ["meet a deadline", "Meet a deadline"]),
    ("grass-is-greener", "the grass is (always) greener", "/ðə ɡrɑːs ɪz ˈɡriː.nər/", "idiom", "B2", "idioms", "Other people's lives or jobs always seem better than yours (but they aren't!).", "남의 떡이 더 커 보인다", ["grass is greener", "grass is always greener"]),
    ("christmas-cracker", "Christmas cracker", "/ˈkrɪs.məs ˌkræk.ər/", "noun", "B1", "culture", "A paper tube two people pull at Christmas. Bang! Inside: a paper hat, a toy and a joke.", "크리스마스 크래커", ["Christmas cracker"]),
    ("punchline", "punchline", "/ˈpʌntʃ.laɪn/", "noun", "B2", "culture", "The last, funny part of a joke.", "(농담의) 핵심 구절 / 펀치라인", ["punchline"]),
    ("bad-joke", "a bad joke", "/bæd dʒəʊk/", "noun", "A2", "culture", "A joke that is so silly it's funny. Christmas cracker jokes are famous for this!", "썰렁한 농담 / 아재 개그", ["bad joke"]),
    ("convenience", "at your convenience", "/kənˈviː.ni.əns/", "phrase", "B2", "work", "Whenever is good for you. Polite business English.", "편하실 때", ["at your convenience"]),
]

STRENGTHS = [
    {"time": "02:02", "phrase": "\"Can you say that again?\"", "note": "Perfect! You asked for a repeat instead of guessing. This will save you in Melbourne."},
    {"time": "05:14", "phrase": "\"Almost all the Aussies say 'How you going?'\"", "note": "You already knew some real Aussie slang from your friend."},
    {"time": "05:25", "phrase": "\"There are a lot of opportunities to drink alcohol every day in Korea.\"", "note": "A long, correct sentence with 'there are… opportunities to…'. Great!"},
    {"time": "08:08", "phrase": "\"What does 'electrician' mean?\"", "note": "Asking about new words straight away is exactly how to learn fast."},
    {"time": "23:22", "phrase": "\"Settle in means get comfortable in a new place.\"", "note": "You matched the idiom AND explained it in your own words."},
    {"time": "26:38", "phrase": "\"Sometimes I get ahead of Monday. I work Sunday night.\"", "note": "You used the new phrase about your real life straight away. Brilliant!"},
    {"time": "32:31", "phrase": "\"No eyes… It's just deer.\"", "note": "You almost solved the Christmas cracker joke — most English people can't!"},
]

POLISHES = [
    {"time": "00:51", "topic": "my very first…", "said": "It's very first event.", "natural": "It's my very first event.", "why": "Use 'my' or 'the' before 'very first'."},
    {"time": "00:51", "topic": "attend + place (no 'them')", "said": "Our CEO and my client's CEO are going to attend them the event.", "natural": "Our CEO and my client's CEO are going to attend the event.", "why": "attend + the event. No extra 'them'."},
    {"time": "02:27", "topic": "sponsor of", "said": "Our company is one of the sponsors to Australia Open.", "natural": "Our company is one of the sponsors of the Australian Open.", "why": "sponsor OF something; 'the Australian Open' needs 'the' and '-n'."},
    {"time": "05:53", "topic": "Saying how you feel about a trip", "said": "That is not positive thing.", "natural": "I'm not really looking forward to it, to be honest.", "why": "'Look forward to' is the natural way to talk about future feelings."},
    {"time": "05:53", "topic": "They're / There", "said": "There are going to talk using English.", "natural": "They're going to talk in English.", "why": "they're = they are. We speak IN a language."},
    {"time": "05:53", "topic": "Talking about your level kindly", "said": "I don't want to expose my English skill.", "natural": "I'm worried my English isn't good enough yet.", "why": "'Expose' sounds like a secret. And remember: Australians are not judgmental!"},
    {"time": "11:53", "topic": "not long ago", "said": "I woke up very short, short time.", "natural": "I woke up not so long ago.", "why": "Use the new phrase: not (so) long ago = recently."},
    {"time": "14:51", "topic": "she / he", "said": "My wife is running her own academy now, so he's teaching kids about art.", "natural": "My wife is running her own art academy now, so she teaches kids art.", "why": "wife → she. Easy to mix up when speaking fast!"},
    {"time": "14:51", "topic": "hold a market for", "said": "She want to hold some very small market to their kids.", "natural": "She wants to hold a small market for the kids.", "why": "she wants (+s); a market FOR someone."},
    {"time": "21:47", "topic": "take turns + -ing", "said": "Take turns question and answer.", "natural": "We take turns asking and answering questions.", "why": "take turns + verb-ing."},
    {"time": "23:53", "topic": "It took me…", "said": "It's about seven years… just about one year.", "natural": "It took me about a year to settle in.", "why": "For time to do something: It took me + time + to + verb."},
    {"time": "26:38", "topic": "get ahead of Monday", "said": "Sometimes I get ahead of the Monday. So I work Sunday night.", "natural": "Sometimes I get ahead of Monday by working on Sunday night.", "why": "No 'the' before days; 'by + -ing' explains how."},
]

PLACES = [
    {"meta": "00:00 – 02:47", "badge": "Business Trip", "title": "1. Networking at the Australian Open",
     "desc": "Your company is a sponsor, and you'll walk around with your CEO and your client's CEO. Lunches and dinners with your Australian Asia president will be in English.",
     "quote": "\"I have to go around and walk around there.\"", "tags": ["networking", "sponsor", "expectations"]},
    {"meta": "02:47 – 07:16", "badge": "Aussie English", "title": "2. G'day, mate! How you going?",
     "desc": "Australians are bubbly and warm: they brighten the room. 'How you going?' just means 'How are you?'. A cold beer at the sport is part and parcel of the day.",
     "quote": "\"My Australian friend told me that doesn't have any meaning.\"", "tags": ["gday-mate", "how-you-going", "bubbly"]},
    {"meta": "07:16 – 09:44", "badge": "Work", "title": "3. The trades in Australia",
     "desc": "Louie's cousin is an electrician in Australia. Skilled trades (electrician, plumber, carpenter) are in high demand and well paid.",
     "quote": "\"An electrician is someone who wires the electricity.\"", "tags": ["electrician", "trades", "high-demand"]},
    {"meta": "09:44 – 12:07", "badge": "Food", "title": "4. Vegemite",
     "desc": "America loves ketchup, England loves mayonnaise, and Australia and New Zealand love Vegemite. If someone offers you some, try a tiny bit, and if you don't like it: 'It's not my cup of tea!'",
     "quote": "\"It's not my cup of tea.\"", "tags": ["vegemite", "cup-of-tea"]},
    {"meta": "29:35 – 34:12", "badge": "Christmas", "title": "5. Christmas crackers",
     "desc": "In the UK, Australia and New Zealand, two people pull a cracker before Christmas dinner. The winner gets a paper hat, a toy and a terrible joke.",
     "quote": "\"What do you call a reindeer with no eyes? No idea! (no-eye deer)\"", "tags": ["christmas-cracker", "punchline", "bad-joke"]},
]

QUIZ = [
    {"q": "1. An Australian says “How you going?”. You answer:", "options": ["Good thanks, mate. You?", "By taxi.", "I'm going to Melbourne."], "correct": 0, "explain": "It just means 'How are you?'."},
    {"q": "2. Someone offers you Vegemite and you don't like it. Politely:", "options": ["It's not my cup of tea.", "It's my cup of tea.", "It's a bad joke."], "correct": 0, "explain": "not my cup of tea = politely, I don't like it."},
    {"q": "3. That idea won't work. Let's ______ it ______.", "options": ["rule / out", "settle / in", "wind / down"], "correct": 0, "explain": "rule out = decide it's not an option."},
    {"q": "4. I'm busy on Mondays, so I ______ the work on Sunday night.", "options": ["get ahead of", "take turns", "put my money on"], "correct": 0, "explain": "get ahead of = do it early."},
    {"q": "5. Three ideas? I'd ______ plan B. I'm sure it will work.", "options": ["put my money on", "meet a deadline for", "brighten"], "correct": 0, "explain": "put my money on = I'm sure it will succeed."},
    {"q": "6. It took me about a year to ______ my new apartment.", "options": ["settle into", "rule out", "get ahead of"], "correct": 0, "explain": "settle in(to) = get comfortable in a new place."},
    {"q": "7. Pens, pencils and erasers are ______.", "options": ["stationery", "stationary", "trades"], "correct": 0, "explain": "stationERy = pEns and papEr."},
    {"q": "8. He always thinks other jobs are better. The grass is always ______.", "options": ["greener", "muddier", "bubblier"], "correct": 0, "explain": "The grass is always greener (on the other side)."},
]

EXTRA_PRACTICE_CARD = """
      <div class="sanctuary-card rounded-3xl p-6 sm:p-8 space-y-4">
        <h3 class="font-serif text-2xl font-bold text-slatewarm-900">Your New Words &amp; Homework</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-stone-700 leading-relaxed">
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🇦🇺 Aussie English</p>
            <p><b>G'day, mate!</b> = Hello, friend!<br><b>How you going?</b> = How are you?<br><b>part and parcel</b> = a normal part<br><b>(not) my cup of tea</b> = I (don't) like it<br><b>bits and bobs</b> = small things</p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">💼 Work idioms</p>
            <p><b>wind down</b> · <b>take turns</b> · <b>rule out</b> · <b>settle in</b> · <b>put my money on</b> · <b>get ahead of</b> · <b>meet a deadline</b> · <b>the grass is greener</b></p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🏠 Homework (10 min)</p>
            <p>1. Write one sentence about YOUR work with each idiom.<br>2. Practise: “G'day! How you going?” → “Good thanks, mate, you?”<br>3. Tell a bad Christmas joke to your wife! 🎄</p></div>
        </div>
        <p class="text-sm text-stone-600">📚 Earlier lessons: <a class="underline text-sage-800" href="lesson-01.html">Lesson 01 · 19 Dec · Real Conversation &amp; Your Year</a></p>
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
    out = []
    for spk, t, txt in turns:
        if (t, spk) in OVERRIDES:
            if OVERRIDES[(t, spk)] is None:
                continue
            txt = OVERRIDES[(t, spk)]
        name = TEACHER if spk in TEACHER_RAW else SPEAKER_MAP.get(spk, STUDENT)
        out.append({"speaker": name, "time": t, "text": txt})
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
        tokens = {}
        for j, (raw, actual, *_r) in enumerate(ASR):
            if raw in h:
                tok = f"@@FIX{j}@@"
                h = h.replace(raw, tok)
                tokens[tok] = (actual, raw)
                fixes_used.add(j)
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
        "studentName": STUDENT, "lessonNumber": "Lesson 02", "lessonDate": "20 December 2026",
        "lessonSubtitle": "Aussie Slang, Work Idioms & Christmas Crackers",
        "l1FlagAndLabel": "🇰🇷 한국어:",
        "heroHeadingHtml": 'Welcome back, Donghyun — Your <span class="text-autumn-700 italic font-semibold">Peaceful Sanctuary</span> for English',
        "heroIntroText": f"We learned a lot of new words today, so all {len(vocab_db)} of them are highlighted in your transcript. Hover over (or tap) a highlighted word to see its meaning, level and pronunciation, plus the word in Korean. Then try the flashcards and quiz in the Practice tab.",
        "defaultSpotlightKey": "rule-out",
    }
    flash = ['gday-mate', 'how-you-going', 'cup-of-tea', 'bits-and-bobs', 'wind-down', 'take-turns', 'rule-out', 'settle-in',
             'put-my-money-on', 'get-ahead-of', 'meet-a-deadline', 'grass-is-greener', 'networking', 'easygoing', 'judgmental', 'punchline']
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

    const FLASHCARD_KEYS = {json.dumps(flash)}.filter(k => VOCAB_DB[k]);
    const QUIZ_QUESTIONS = {J(QUIZ)};

    """
    src = TEMPLATE if TEMPLATE.exists() else LOCAL_COPY
    tpl = src.read_text(encoding="utf-8")
    a = tpl.index("const LESSON_CONFIG = {")
    b = tpl.index("// =========================================================================\n    // CORE APPLICATION ENGINE")
    out = tpl[:a] + data_block + tpl[b:]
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
    (ROOT / "lesson-02.html").write_text(out, encoding="utf-8")  # archived when lesson 3 became index.html

    assert not [x for x in ("â€", "ðŸ", "Ã¤") if x in out], "mojibake"
    keys = set(re.findall(r'data-vkey=\\?"([\w-]+)', out)) - {"${key}"}
    assert keys <= set(vocab_db), keys - set(vocab_db)
    assert all(x in out for x in ("</html>", "</body>", "</script>"))
    assert not [w for w in ("pregnan", "fertility", "hormone") if w in out.lower()], "private content leaked"
    print(f"OK: {len(turn_js)} turns, {len(vocab_db)} vocab, {len(asr_js)} ASR fixes, {len(out)} bytes")


if __name__ == "__main__":
    build()
