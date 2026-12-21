"""Builds Donghyun's Lesson 03 Sanctuary page (index.html) from the shared Preply template.

Run:      python -I "D:/Documents/Donghyun P/_build/build_lesson03.py"
Lesson 01 → lesson-01.html (build.py), Lesson 02 → lesson-02.html (build_lesson02.py).
Lesson 3 transcript came from Lewis's own recording (Krisp was off) via Whisper, speaker-labelled by hand.
A "Jeopardy so far" card with the two facts Dom won sits at the top of the transcript.
The personal health remark at the end of the lesson is left out of the transcript on purpose.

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

TRANSCRIPT = ROOT / "transcripts" / "12-21-2026.txt"
REDACT = []
REDACT_TEXT = "(A personal part of our conversation is not included here.)"
TEACHER, STUDENT = "Louie", "Donghyun"
TEACHER_RAW = ("Speaker 1", "Lewis", "Louis")
SPEAKER_MAP = {}

CHAPTERS = [
    ("00:00", "Chapter I • Relaxing Sundays, Hot Chocolate & Whisky"),
    ("04:21", "Chapter II • Irish Coffee: The Perfect After-Dinner Drink"),
    ("10:04", "Chapter III • Helicopters, Seafood & Australian Wine"),
    ("14:40", "Chapter IV • Wining and Dining"),
    ("18:46", "Chapter V • Your Job in Australia: Liaising"),
    ("24:08", "Chapter VI • Office Life: Hybrid or Office?"),
    ("29:48", "Chapter VII • Referrals, Clients & Competitors"),
    ("37:43", "Chapter VIII • Canary Wharf & Gwanghwamun"),
    ("41:15", "Chapter IX • Merchant Services & Reconciliation"),
    ("44:00", "Chapter X • Jeopardy Time!"),
]

OVERRIDES = {}

# Note-taker (ASR) fixes: (raw text, actual, time, speaker, note)
ASR = [
    ("Melanin", "melatonin", "00:22", TEACHER, "The 'sleepy' hormone is melatonin. Melanin is the colour of your skin!"),
    ("single mort", "single malt", "02:15", STUDENT, "Single malt = whisky made from malted barley at one distillery."),
    ("Berry Berry", "Baileys", "08:58", STUDENT, "Baileys Irish Cream: whiskey, cream and a little coffee/chocolate flavour."),
    ("solving your belongs", "Sauvignon Blancs", "12:52", TEACHER, "Sauvignon Blanc is a fresh white wine."),
    ("Reforest", "Referrals", "30:07", STUDENT, "You said 'referrals'; the note-taker heard 'reforest'."),
    ("Guanghamunin", "Gwanghwamun", "40:41", STUDENT, "Gwanghwamun (광화문), Seoul's business district."),
    ("not our ocean", "not our option", "46:23", STUDENT, "You said 'option' — a great way to explain 'rule out'!"),
    ("Work ADMs", "Work Idioms", "45:50", STUDENT, "The category was 'Work Idioms'."),
    ("hips good", "heaps good", "48:15", STUDENT, "heaps (a lot) — not hips! 😄"),
]

# key, word, ipa, pos, level, cat, definition, korean, patterns
VOCAB = [
    ("hot-chocolate", "hot chocolate", "/ˌhɒt ˈtʃɒk.lət/", "noun", "A2", "everyday", "A warm drink made with chocolate and milk. In England, people drink it before bed.", "핫초코", ["hot chocolate"]),
    ("peaty", "peaty", "/ˈpiː.ti/", "adjective", "C1", "food", "A smoky, earthy smell or taste, typical of some Scotch whiskies.", "피트 향이 나는 (스모키한)", ["peaty"]),
    ("i-take-it", "I take it (that)…", "/aɪ ˈteɪk ɪt/", "phrase", "B2", "everyday", "I guess / I suppose. A polite way to check something you think is true.", "~인 것 같은데요 / ~라고 생각해요", ["I take it"]),
    ("networked", "network (verb)", "/ˈnet.wɜːk/", "verb", "B2", "work", "To meet people at events to build useful work relationships.", "인맥을 쌓다", ["networked"]),
    ("appropriate", "appropriate", "/əˈprəʊ.pri.ət/", "adjective", "B2", "work", "Right or suitable for the situation. 'It's an appropriate drink for clients.'", "적절한", ["appropriate"]),
    ("irish-coffee", "Irish coffee", "/ˌaɪ.rɪʃ ˈkɒf.i/", "noun", "B1", "food", "Hot coffee with Irish whiskey and sugar, with cream on top. A classic after-dinner drink.", "아이리시 커피 (위스키를 넣은 커피)", ["Irish coffee"]),
    ("after-dinner", "after-dinner drink / coffee", "/ˌɑːf.tə ˈdɪn.ər/", "phrase", "B1", "food", "A drink you have at the end of a meal, often to say goodbye.", "식후주 / 식후 커피", ["after-dinner"]),
    ("trendy", "trendy", "/ˈtren.di/", "adjective", "B1", "everyday", "Fashionable and popular right now.", "유행하는", ["trendy"]),
    ("optimal", "optimal", "/ˈɒp.tɪ.məl/", "adjective", "C1", "work", "The best possible. 'The optimal temperature.'", "최적의", ["optimal"]),
    ("liqueur", "liqueur", "/lɪˈkjʊər/", "noun", "B2", "food", "A strong, sweet alcoholic drink, usually drunk in small glasses after a meal.", "리큐어 (달콤한 술)", ["liqueur"]),
    ("helicopter", "helicopter", "/ˈhel.ɪ.kɒp.tər/", "noun", "A2", "travel", "An aircraft with spinning blades on top. Your CEO wants a helicopter ride along the coast!", "헬리콥터", ["helicopter"]),
    ("wild", "wild", "/waɪld/", "adjective", "B1", "everyday", "Informal: crazy, exciting, a bit scary.", "아찔한 / 신나는", ["wild"]),
    ("competent", "competent", "/ˈkɒm.pɪ.tənt/", "adjective", "B2", "work", "Able to do something well and safely.", "유능한 / 능숙한", ["competent"]),
    ("seafood", "seafood", "/ˈsiː.fuːd/", "noun", "A2", "food", "Fish and shellfish (prawns, oysters, crab) as food.", "해산물", ["seafood"]),
    ("breeze", "breeze", "/briːz/", "noun", "B1", "travel", "A light, gentle wind.", "산들바람", ["breeze"]),
    ("sauvignon-blanc", "Sauvignon Blanc / Chardonnay", "/ˌsəʊ.vɪ.njɒ̃ ˈblɒŋk/", "noun", "B2", "food", "Two famous kinds of white wine. Australia and New Zealand make great ones.", "소비뇽 블랑 / 샤르도네 (화이트 와인)", ["Sauvignon Blancs", "Chardonnays"]),
    ("winery", "winery", "/ˈwaɪ.nər.i/", "noun", "B1", "travel", "A place where wine is made. You can often visit and taste the wine.", "와이너리 / 양조장", ["wineries"]),
    ("potent", "potent", "/ˈpəʊ.tənt/", "adjective", "C1", "food", "Very strong (a flavour, a drink, a medicine).", "강한 / 독한", ["potent"]),
    ("soil", "soil", "/sɔɪl/", "noun", "B1", "everyday", "The earth that plants grow in.", "토양 / 흙", ["soil"]),
    ("cellar", "cellar", "/ˈsel.ər/", "noun", "B2", "food", "A room under a house, often used to keep wine.", "(와인) 저장고 / 지하실", ["cellar"]),
    ("wine-and-dine", "wine and dine (someone)", "/ˌwaɪn ən ˈdaɪn/", "idiom", "B2", "work", "To take someone (often a client) out for nice food and drinks to build a relationship. Past: wined and dined.", "접대하다 (좋은 식사와 술로)", ["wine and dine", "wined and dined", "wining and dining"]),
    ("hospitality", "hospitality", "/ˌhɒs.pɪˈtæl.ə.ti/", "noun", "B2", "work", "Being friendly and generous to guests: food, drinks, looking after them.", "환대 / 접대", ["hospitality"]),
    ("accomplish", "accomplish", "/əˈkʌm.plɪʃ/", "verb", "B2", "work", "To succeed in doing something.", "성취하다 / 해내다", ["accomplish"]),
    ("accompany", "accompany", "/əˈkʌm.pə.ni/", "verb", "B2", "work", "To go somewhere with someone. 'I'm going to accompany our CEO.'", "동행하다 / 수행하다", ["accompany"]),
    ("venue", "venue", "/ˈven.juː/", "noun", "B2", "work", "The place where an event happens.", "행사장 / 장소", ["venue"]),
    ("liaise", "liaise (with)", "/liˈeɪz/", "verb", "C1", "work", "To work closely with people you already know: communicate, plan and organise together. 'I'm liaising with the Australian office.'", "(업무상) 연락·협력하다 / 조율하다", ["liaising", "liaise"]),
    ("get-back-to-you", "I'll get back to you", "/ɡet ˈbæk tə juː/", "phrase", "B1", "work", "I'll reply to you later (after I check).", "나중에 다시 연락드릴게요", ["get back to you"]),
    ("headquarters", "headquarters (HQ)", "/ˌhedˈkwɔː.təz/", "noun", "B2", "work", "A company's main office.", "본사", ["headquarters"]),
    ("hybrid-working", "hybrid / remote working", "/ˈhaɪ.brɪd ˈwɜː.kɪŋ/", "noun", "B2", "work", "Hybrid = some days at the office, some at home. Remote = always from home.", "하이브리드 근무 / 재택근무", ["hybrid working", "remote working"]),
    ("productivity", "productivity", "/ˌprɒd.ʌkˈtɪv.ə.ti/", "noun", "B2", "work", "How much work people get done.", "생산성", ["Productivity"]),
    ("flexibility", "flexibility", "/ˌflek.səˈbɪl.ə.ti/", "noun", "B2", "work", "Being able to change when and where you work.", "유연성", ["flexibility"]),
    ("downside", "downside", "/ˈdaʊn.saɪd/", "noun", "B2", "everyday", "The bad part of something that is mostly good.", "단점 / 불리한 면", ["downside"]),
    ("workforce", "workforce", "/ˈwɜːk.fɔːs/", "noun", "C1", "work", "All the people who work in a country or company. 'The workforce is shrinking.'", "노동력 / 인력", ["workforce"]),
    ("referral", "referral / refer", "/rɪˈfɜː.rəl/", "noun", "B2", "work", "When you recommend a person or company to someone else. Verb: to refer someone.", "추천 / 소개 (refer = 추천하다)", ["referral program", "referrals", "referral"]),
    ("outreach", "client outreach", "/ˈaʊt.riːtʃ/", "noun", "C1", "work", "Contacting new people or companies to find new clients.", "신규 고객 발굴 활동", ["outreach"]),
    ("conservative", "conservative", "/kənˈsɜː.və.tɪv/", "adjective", "B2", "work", "Slow to change; prefers traditional ways.", "보수적인", ["conservative"]),
    ("regulations", "regulations / regulatory", "/ˌreɡ.jəˈleɪ.ʃənz/", "noun", "C1", "work", "Official rules made by the government.", "규제 / 규정", ["regulations", "regulatory"]),
    ("struggle", "struggle", "/ˈstrʌɡ.əl/", "verb", "B1", "work", "To find something very difficult.", "고군분투하다 / 어려움을 겪다", ["struggle"]),
    ("competitors", "competitor", "/kəmˈpet.ɪ.tər/", "noun", "B1", "work", "A company that sells the same things as you.", "경쟁사 / 경쟁자", ["competitors"]),
    ("product-offerings", "product offerings", "/ˈɒf.ər.ɪŋz/", "noun", "C1", "work", "The products or services a company sells.", "제공 상품 / 서비스 구성", ["product offerings", "offerings"]),
    ("internal-policy", "internal rules / internal policy", "/ɪnˈtɜː.nəl ˈpɒl.ə.si/", "noun", "B2", "work", "A company's own rules for its staff.", "사내 규정", ["internal rules", "internal policy"]),
    ("socialise", "socialise", "/ˈsəʊ.ʃəl.aɪz/", "verb", "B2", "work", "To meet people and spend friendly time with them.", "어울리다 / 교류하다", ["socialise"]),
    ("forbidden", "forbidden", "/fəˈbɪd.ən/", "adjective", "B2", "work", "Not allowed.", "금지된", ["Forbidden"]),
    ("wharf", "wharf", "/wɔːf/", "noun", "C1", "culture", "A place on a river or the sea where boats stop to load and unload goods.", "부두", ["wharf"]),
    ("industrial-revolution", "the Industrial Revolution", "/ɪnˈdʌs.tri.əl ˌrev.əˈluː.ʃən/", "noun", "B2", "culture", "The time (1760–1840) when factories and machines changed Britain.", "산업 혁명", ["Industrial Revolution"]),
    ("merchant-services", "merchant services", "/ˈmɜː.tʃənt ˈsɜː.vɪsɪz/", "noun", "C1", "work", "Services that let shops accept card payments.", "가맹점 결제 서비스", ["merchant services"]),
    ("card-holders", "cardholder", "/ˈkɑːdˌhəʊl.dər/", "noun", "B2", "work", "A person who has a credit or debit card.", "카드 소지자", ["card holders"]),
    ("reconciliation", "reconciliation", "/ˌrek.ənˌsɪl.iˈeɪ.ʃən/", "noun", "C1", "work", "Checking that two sets of records (e.g. bank and card payments) match.", "대사 / 정산 확인", ["reconciliation"]),
    ("glitch", "glitch", "/ɡlɪtʃ/", "noun", "B2", "work", "A small technical problem.", "작은 오류 / 결함", ["glitch"]),
    ("recap", "recap", "/ˈriː.kæp/", "noun", "B2", "everyday", "A short review of what you learned before.", "요약 / 복습", ["recap"]),
    ("rule-out", "rule out", "/ruːl aʊt/", "phrasal verb", "B2", "idioms", "To decide not to consider an option. 'I want to rule out the helicopter!'", "(가능성을) 배제하다", ["rule out"]),
    ("no-worries", "No worries!", "/nəʊ ˈwʌr.iz/", "phrase", "A2", "aussie", "Australian for 'No problem! / You're welcome!'", "괜찮아요 / 천만에요", ["No worries"]),
    ("heaps-good", "heaps (good)", "/hiːps/", "adverb", "B1", "aussie", "Australian for 'a lot / very'. A heap = a big pile.", "엄청 (좋은) / 아주 많이", ["heaps good"]),
    ("fair-enough", "Fair enough", "/ˌfeər ɪˈnʌf/", "phrase", "B1", "everyday", "I understand / that's reasonable.", "그럴 만하네요 / 일리 있네요", ["fair enough"]),
]

STRENGTHS = [
    {"time": "01:25", "phrase": "\"It's different day by day.\"", "note": "Very natural! Native speakers say exactly this."},
    {"time": "08:58", "phrase": "\"There is a coffee whiskey brand that is very famous.\"", "note": "You brought your own knowledge (Baileys!) into the conversation."},
    {"time": "18:58", "phrase": "\"I'm arranging the meetings in Australia.\"", "note": "Clear present continuous for a future plan."},
    {"time": "23:38", "phrase": "\"Oh, we can liaise. We can work together.\"", "note": "You used the new word straight away and explained it. Brilliant!"},
    {"time": "24:31", "phrase": "\"Seoul is the capital of Korea, so the headquarters of a lot of companies are in Seoul.\"", "note": "A long, perfect sentence with 'so' and 'headquarters'."},
    {"time": "25:47", "phrase": "\"After COVID a lot of companies accepted working from home. However, as time goes on…\"", "note": "'However' and 'as time goes on' make you sound fluent and organised."},
    {"time": "40:16", "phrase": "\"That means a long time ago there were a lot of works in there.\"", "note": "You guessed the history of Canary Wharf from the word 'wharf'. Smart!"},
    {"time": "46:23", "phrase": "\"Not possible, or not our option. So, excluded something.\"", "note": "You corrected yourself (impossible → not possible). That's what fluent speakers do!"},
    {"time": "50:56", "phrase": "\"I want to rule out the helicopter!\"", "note": "Perfect use of 'rule out' — and very funny. 😄"},
]

POLISHES = [
    {"time": "01:25", "topic": "really helps", "said": "I think it very helps me sleep.", "natural": "I think it really helps me sleep.", "why": "'Very' can't go before a verb. Use 'really'."},
    {"time": "01:25", "topic": "a glass of", "said": "I just drink very little cup of wine or a cup of whiskey.", "natural": "I just have a small glass of wine or whisky.", "why": "Wine and whisky come in a glass, not a cup. 'Have' sounds more natural than 'drink'."},
    {"time": "03:13", "topic": "every + noun", "said": "In every my business trip, I was drunk every day.", "natural": "On every business trip, I was drunk every day!", "why": "every + noun (no 'my'); ON a trip."},
    {"time": "03:59", "topic": "like + -ing", "said": "My client CEO doesn't like drink much.", "natural": "My client's CEO doesn't drink much. / doesn't like drinking much.", "why": "like + verb-ing; client's (possessive)."},
    {"time": "06:40", "topic": "recommend it TO someone", "said": "I want to recommend my client's CEO.", "natural": "I want to recommend it to my client's CEO.", "why": "recommend + thing + TO + person."},
    {"time": "10:27", "topic": "he/she wants", "said": "Our CEO want to go to the coast.", "natural": "Our CEO wants to go to the coast.", "why": "he / she / our CEO → wants (+s)."},
    {"time": "10:27", "topic": "die / death", "said": "I don't want to death!", "natural": "I don't want to die!", "why": "die = verb; death = noun."},
    {"time": "17:55", "topic": "wined and dined", "said": "They wind and dine to me?", "natural": "They wined and dined me.", "why": "wine and dine + person (no 'to'). Past: wined and dined."},
    {"time": "18:23", "topic": "book a restaurant", "said": "Our CEO's secretary is making a reservation about the restaurant.", "natural": "Our CEO's secretary is booking the restaurants.", "why": "a reservation AT a restaurant, or simply 'book'."},
    {"time": "18:58", "topic": "liaise, not connect", "said": "I'm connecting my co-workers in Australia.", "natural": "I'm liaising with my co-workers in Australia.", "why": "You already know them, so liaise (with). Connect = first contact."},
    {"time": "18:58", "topic": "he doesn't", "said": "He don't know the way to our office.", "natural": "He doesn't know the way to our office.", "why": "he / she / it → doesn't."},
    {"time": "24:31", "topic": "much smaller", "said": "Our office is very smaller than others.", "natural": "Our office is much smaller than the others.", "why": "much + comparative (much smaller, much bigger)."},
    {"time": "25:36", "topic": "always in the office", "said": "We go to the office, not remote, and work from home.", "natural": "We always work from the office. No remote work.", "why": "Say the main idea first, clearly."},
    {"time": "27:06", "topic": "doesn't allow + decision", "said": "Our office don't allow our flexibility. Every employee go to our office. It's our CEO's direction.", "natural": "Our office doesn't allow flexible working. Every employee goes to the office. It's our CEO's decision.", "why": "office / every employee → doesn't / goes. 'Decision' = what the CEO decided."},
    {"time": "29:06", "topic": "still have", "said": "European companies still remain remote working culture.", "natural": "European companies still have a remote working culture.", "why": "remain doesn't take an object here. Use 'still have'."},
    {"time": "31:27", "topic": "refer (verb)", "said": "Our employees can referral their ex-co-workers.", "natural": "Our employees can refer their ex-co-workers.", "why": "refer = verb; referral = noun. The person who refers = the referrer."},
    {"time": "33:40", "topic": "find new clients", "said": "I can't make a new partners or new client.", "natural": "I can't find new partners or new clients.", "why": "No 'a' with plurals; we FIND (or win) clients."},
    {"time": "35:38", "topic": "not allowed to socialise", "said": "We cannot meet competitors' employees.", "natural": "We're not allowed to socialise with our competitors' employees.", "why": "'Not allowed to' explains a rule."},
    {"time": "41:48", "topic": "need", "said": "We must need banks or credit card companies.", "natural": "We need banks or credit card companies.", "why": "Don't use 'must' and 'need' together."},
]

PLACES = [
    {"meta": "04:21 – 10:04", "badge": "After Dinner", "title": "1. Irish coffee",
     "desc": "Hot coffee, Irish whiskey and sugar, with cream on top. A classic, client-friendly way to end a business dinner in Australia, England or New York. Jamaican coffee uses Tia Maria; Baileys is the famous creamy whiskey liqueur.",
     "quote": "\"Would you like any after-dinner coffees?\"", "tags": ["irish-coffee", "after-dinner", "liqueur"]},
    {"meta": "12:52 – 14:40", "badge": "Wine", "title": "2. Australian coastal wine",
     "desc": "The sea breeze gives Australian and New Zealand white wines a fresh taste. Try a Sauvignon Blanc or Chardonnay with seafood on the coast. French wines are more potent because of the tougher soil.",
     "quote": "\"You can taste the difference.\"", "tags": ["sauvignon-blanc", "winery", "potent"]},
    {"meta": "14:40 – 18:46", "badge": "Business", "title": "3. Wining and dining",
     "desc": "Taking clients out for good food and drink to build the relationship. In Melbourne, you will be wining and dining your client's CEO.",
     "quote": "\"They wined and dined me.\"", "tags": ["wine-and-dine", "hospitality"]},
    {"meta": "37:43 – 41:15", "badge": "London", "title": "4. Canary Wharf",
     "desc": "London's financial district (HSBC, Barclays). A wharf is where boats load and unload goods. The money from the Industrial Revolution is why the banks are there. Your Gwanghwamun is Seoul's version!",
     "quote": "\"That is very similar to this Canary Wharf.\"", "tags": ["wharf", "industrial-revolution", "headquarters"]},
]

QUIZ = [
    {"q": "1. Your Australian co-worker asks for a plan. You answer: \"I'm ______ with our CEO's secretary.\"", "options": ["liaising", "connecting", "socialising"], "correct": 0, "explain": "liaise (with) = work and plan with people you already know."},
    {"q": "2. Taking a client out for great food and drinks is called:", "options": ["wining and dining", "ruling out", "settling in"], "correct": 0, "explain": "wine and dine = give hospitality to a client."},
    {"q": "3. A good drink to end a business dinner:", "options": ["an Irish coffee", "a hot chocolate", "a glass of milk"], "correct": 0, "explain": "Irish coffee: coffee + Irish whiskey + cream."},
    {"q": "4. Our office ______ allow flexible working.", "options": ["doesn't", "don't", "isn't"], "correct": 0, "explain": "our office (it) → doesn't."},
    {"q": "5. Our employees can ______ their ex-co-workers.", "options": ["refer", "referral", "reference"], "correct": 0, "explain": "refer = verb; referral = noun."},
    {"q": "6. An Aussie says \"It's heaps good!\" It means:", "options": ["It's really good.", "It's a bit bad.", "It's on your hips."], "correct": 0, "explain": "heaps = a lot / very."},
    {"q": "7. I don't want to take the helicopter. I want to ______ it ______.", "options": ["rule / out", "liaise / with", "get / back"], "correct": 0, "explain": "rule out = decide not to consider it."},
    {"q": "8. Shops need ______ to accept card payments.", "options": ["merchant services", "a wharf", "a cellar"], "correct": 0, "explain": "merchant services = card-payment services for shops."},
]

JEOPARDY_CARD = """
      <div class="sanctuary-card rounded-3xl p-5 sm:p-6 space-y-3" style="border:2px solid #d4a72c;">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h3 class="font-serif text-2xl font-bold text-slatewarm-900">🏆 Jeopardy so far: you have $400!</h3>
          <span class="text-xs font-mono uppercase tracking-widest text-sage-700 font-semibold">We finish the board next lesson</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-stone-700 leading-relaxed">
          <div class="sanctuary-subcard rounded-2xl p-4">
            <p class="font-semibold text-sage-800 mb-1">💼 Work Idioms · $200 ✅</p>
            <p><b>rule out</b> = decide not to consider an option. It's not <i>impossible</i>, we just won't go that way.</p>
            <p class="mt-1 italic">"I'm going to rule that out. Let's go in a different direction." · "I want to rule out the helicopter!" 🚁</p>
            <p class="mt-1 text-stone-500">🇰🇷 (가능성을) 배제하다</p>
          </div>
          <div class="sanctuary-subcard rounded-2xl p-4">
            <p class="font-semibold text-sage-800 mb-1">🇦🇺 Aussie Slang · $200 ✅</p>
            <p><b>No worries!</b> = No problem! / You're welcome!<br><b>It's heaps good!</b> = It's really good! (a <b>heap</b> = a big pile, so <i>heaps</i> = a lot)</p>
            <p class="mt-1 italic">"Thanks, mate!" → "No worries!" · "This seafood is heaps good!"</p>
            <p class="mt-1 text-stone-500">🇰🇷 괜찮아요 · 엄청 좋아요</p>
          </div>
        </div>
      </div>
"""

EXTRA_PRACTICE_CARD = """
      <div class="sanctuary-card rounded-3xl p-6 sm:p-8 space-y-4">
        <h3 class="font-serif text-2xl font-bold text-slatewarm-900">Your New Words &amp; Homework</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-stone-700 leading-relaxed">
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">💼 Business English</p>
            <p><b>liaise with</b> · <b>wine and dine</b> · <b>hospitality</b> · <b>accompany</b> · <b>venue</b> · <b>referral</b> · <b>product offerings</b> · <b>internal policy</b> · <b>I'll get back to you</b></p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🥂 After dinner</p>
            <p><b>Irish coffee</b> = coffee + Irish whiskey + cream<br><b>Would you like an after-dinner coffee?</b><br><b>single malt</b> · <b>peaty</b> · <b>liqueur</b></p></div>
          <div class="sanctuary-subcard rounded-2xl p-4"><p class="font-semibold text-sage-800 mb-1">🏠 Homework (10 min)</p>
            <p>1. Write 3 sentences about your Melbourne trip with <b>liaise with</b>.<br>2. Say: "Let me liaise with our Seoul office and I'll get back to you."<br>3. Practise offering an Irish coffee to your client's CEO. ☕</p></div>
        </div>
        <p class="text-sm text-stone-600">📚 Earlier lessons: <a class="underline text-sage-800" href="lesson-02.html">Lesson 02 · 20 Dec · Aussie Slang, Work Idioms &amp; Crackers</a> · <a class="underline text-sage-800" href="lesson-01.html">Lesson 01 · 19 Dec · Real Conversation &amp; Your Year</a></p>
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
        "studentName": STUDENT, "lessonNumber": "Lesson 03", "lessonDate": "21 December 2026",
        "lessonSubtitle": "Liaising, Wining & Dining, and Irish Coffee",
        "l1FlagAndLabel": "🇰🇷 한국어:",
        "heroHeadingHtml": 'Welcome back, Donghyun — Your <span class="text-autumn-700 italic font-semibold">Peaceful Sanctuary</span> for English',
        "heroIntroText": f"Today was all about your Melbourne trip: liaising, wining and dining, and the perfect after-dinner drink. All {len(vocab_db)} new words are highlighted in your transcript, and your Jeopardy facts are at the top. Hover over (or tap) a highlighted word to see its meaning, level and pronunciation, plus the word in Korean. Then try the flashcards and quiz in the Practice tab.",
        "defaultSpotlightKey": "liaise",
    }
    flash = ['liaise', 'wine-and-dine', 'hospitality', 'accompany', 'venue', 'irish-coffee', 'after-dinner', 'referral',
             'product-offerings', 'internal-policy', 'socialise', 'competitors', 'rule-out', 'no-worries', 'heaps-good', 'get-back-to-you']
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
    t = out.index('<section id="tab-panel-transcript" class="tab-panel space-y-6">')
    t = out.index(">", t) + 1
    out = out[:t] + JEOPARDY_CARD + out[t:]
    (ROOT / "index.html").write_text(out, encoding="utf-8")

    assert not [x for x in ("â€", "ðŸ", "Ã¤") if x in out], "mojibake"
    keys = set(re.findall(r'data-vkey=\\?"([\w-]+)', out)) - {"${key}"}
    assert keys <= set(vocab_db), keys - set(vocab_db)
    assert all(x in out for x in ("</html>", "</body>", "</script>"))
    assert not [w for w in ("pregnan", "fertility", "doctor", "treatment on my face") if w in out.lower()], "private content leaked"
    print(f"OK: {len(turn_js)} turns, {len(vocab_db)} vocab, {len(asr_js)} ASR fixes, {len(out)} bytes")


if __name__ == "__main__":
    build()
