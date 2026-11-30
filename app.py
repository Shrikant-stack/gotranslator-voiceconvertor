from flask import Flask, render_template, request, jsonify
import re
import random

app = Flask(__name__)

# Format: (bengali, malayalam, english, category)
PHRASES = [
    # --- 1. GREETINGS ---
    ("nomoskar", "namaskaram", "hello", "greeting"),
    ("kemon acho", "sukhamano", "how are you", "greeting"),
    ("bhalo achi", "sukham aanu", "i am fine", "greeting"),
    ("dhonnobad", "nanni", "thank you", "greeting"),
    ("biday", "yathra parayunnu", "goodbye", "greeting"),
    ("amar naam", "ente peru", "my name is", "greeting"),

    # --- 2. FOOD & WATER ---
    ("ami ekta daab khabo", "enikku oru karikku vellam venam", "i want one tender coconut", "food"),
    ("jol dao", "vellam tharumo", "give water", "food"),
    ("bhat dao", "choru tharumo", "give rice", "food"),
    ("khabar kothay", "bhakshanam evide", "where is food", "food"),
    ("khub khide peyeche", "enikku vishakkunnu", "i am very hungry", "food"),
    ("eta jhal", "ithu erivanu", "this is spicy", "food"),
    ("bil dao", "bill tharumo", "give bill", "food"),

    # --- 3. MARKET / SHOPPING / MONEY ---
    ("eta koto", "ithu ethra rupaya", "how much is this", "market"),
    ("koto taka", "ethra rupaya", "how much", "market"),
    ("20 taka", "20 rupaya", "20 rupees", "market"),
    ("daam komao", "vila kurakku", "reduce price", "market"),
    ("thik ache dao", "ok tharumo", "ok give it", "market"),
    ("ami kinbo na", "njan vangilla", "i will not buy", "market"),
    ("bazar kothay", "chantha evide", "where is market", "market"),

    # --- 4. TRAVEL / BUS / ROAD ---
    ("bus kothay", "bus evide", "where is bus", "travel"),
    ("station kothay", "station evide", "where is station", "travel"),
    ("ekhane thamun", "ivide niruthu", "stop here", "travel"),
    ("koto dur", "ethra dooram", "how far", "travel"),
    ("rasta dekhao", "vazhi kanikku", "show road", "travel"),
    ("ami jabo", "njan pokum", "i will go", "travel"),
    ("tara tari", "pettennu", "quickly", "travel"),

    # --- 5. WORK / EMERGENCY / HELP ---
    ("amar kaj ache", "ente joli undu", "i have work", "work"),
    ("amake sahajjo koro", "enne sahayikku", "help me", "help"),
    ("doctor dorkar", "doctor venam", "need doctor", "help"),
    ("police dako", "police vilikku", "call police", "help"),
    ("ami harie gechi", "njan vazhi thettipoyi", "i am lost", "help"),
    ("hospital kothay", "hospital evide", "where is hospital", "help"),
    ("phone charge dao", "phone charge cheyyamo", "charge phone", "work"),

    # --- 6. GENERAL DAILY ---
    ("bhalo", "nallathu", "good", "general"),
    ("kharap", "mosham", "bad", "general"),
    ("boro", "valuthu", "big", "general"),
    ("choto", "cheruthu", "small", "general"),
    ("thanda", "thanuppu", "cold", "general"),
    ("gorom", "choodu", "hot", "general"),
    ("ha", "athe", "yes", "general"),
    ("na", "alla", "no", "general"),
]

BN_TO_EN = {
    "ami":"i", "tumi":"you", "amra":"we", "amar":"my", "tomar":"your",
    "ekta":"one", "duita":"two", "tin":"three",
    "daab":"coconut", "khabo":"want to eat", "khabar":"food", "jol":"water", "bhat":"rice",
    "dao":"give", "nibo":"will take", "kinbo":"will buy",
    "thik":"ok", "ache":"is", "koto":"how much", "taka":"rupees", "daam":"price",
    "bhalo":"good", "kharap":"bad", "boro":"big", "choto":"small",
    "bazar":"market", "rasta":"road", "bus":"bus", "station":"station", "bari":"house",
    "bhai":"brother", "bon":"sister", "ma":"mother", "baba":"father",
    "aagun":"fire", "dhowa":"smoke", "gach":"tree",
    "nomoskar":"hello", "dhonnobad":"thank you", "sahajjo":"help", "doctor":"doctor",
    "hospital":"hospital", "police":"police", "kaj":"work", "kothay":"where",
    "ekhane":"here", "okhane":"there", "ajke":"today", "kalke":"tomorrow",
    "tara":"quick", "dheere":"slow", "thanda":"cold", "gorom":"hot",
    "lal":"red", "sada":"white", "kalo":"black", "nil":"blue",
    "naam":"name", "khub":"very", "khide":"hungry", "peyeche":"is",
    "jhal":"spicy", "amake":"me", "koro":"do", "harie":"lost",
    "gechi":"have", "phone":"phone", "charge":"charge", "kemon":"how",
    "acho":"are", "achi":"am", "biday":"goodbye", "bil":"bill",
    "komao":"reduce", "thamun":"stop", "dur":"far", "dekhao":"show",
    "jabo":"will go", "tari":"quickly", "dorkar":"need", "dako":"call",
    "aar":"and", "ei":"this", "shei":"that",
}

EN_TO_ML = {
    "i":"enikku", "you":"ningal", "we":"njangal", "my":"ente", "your":"ninte",
    "one":"oru", "two":"randu", "three":"moonnu",
    "coconut":"karikku", "food":"bhakshanam", "water":"vellam", "rice":"choru",
    "give":"tharumo", "will":"cheyyum", "buy":"vangum",
    "ok":"ok", "is":"aanu", "how much":"ethra", "rupees":"rupaya", "price":"vila",
    "good":"nallathu", "bad":"mosham", "big":"valuthu", "small":"cheruthu",
    "market":"chantha", "road":"vazhi", "bus":"bus", "station":"station", "house":"veedu",
    "brother":"chettan", "sister":"chechi", "mother":"amma", "father":"achan",
    "fire":"thee", "smoke":"puka", "tree":"maram",
    "hello":"namaskaram", "thank you":"nanni", "help":"sahayam", "doctor":"doctor",
    "hospital":"hospital", "police":"police", "work":"joli", "where":"evide",
    "here":"ivide", "there":"avide", "today":"innu", "tomorrow":"nale",
    "quick":"pettennu", "slow":"patheru", "cold":"thanuppu", "hot":"choodu",
    "red":"chuvappu", "white":"velluthu", "black":"karuppu", "blue":"neela",
    "name":"peru", "very":"valare", "hungry":"vishakkunnu", "spicy":"erivanu",
    "me":"enne", "do":"cheyyu", "lost":"vazhi thettipoyi", "have":"undu",
    "phone":"phone", "charge":"charge", "how":"engane", "are":"aanu",
    "am":"aanu", "goodbye":"yathra parayunnu", "bill":"bill", "reduce":"kurakku",
    "stop":"niruthu", "far":"dooram", "show":"kanikku", "will go":"pokum",
    "quickly":"pettennu", "need":"venam", "call":"vilikku", "and":"um",
    "this":"ithu", "that":"athu", "want to eat":"venam",
}

EN_TO_BN = {v:k for k,v in BN_TO_EN.items()}
ML_TO_EN = {v:k for k,v in EN_TO_ML.items()}

BACKCHANNEL = {
    "bengali": ["Hmm... haan...", "Hmm... sunche...", "Acha..."],
    "malayalam": ["Hmm... athe...", "Hmm... kettunnu...", "Acha..."],
    "english": ["Hmm... yes...", "Hmm... listening..."],
}

ERRORS = {
    "noise_bn": "Thik se sunai nahi diya, dobara bol sakte ho?",
    "noise_en": "Not heard properly, can you repeat?",
    "slow_bn": "Hmm... thoda dheere bol sakte ho?",
    "slow_ml": "Hmm... kurachu pathukke parayamo?",
}

# --- FIX: NATIVE SCRIPT -> ROMAN MAP ---

BN_SCRIPT = {
    "আমি": "ami", "একটা": "ekta", "ডাব": "daab", "খাবো": "khabo", "খাব": "khabo",
    "জল": "jol", "ভাত": "bhat", "দাও": "dao", "কত": "koto", "টাকা": "taka",
    "এটা": "eta", "ভালো": "bhalo", "খারাপ": "kharap", "বাজার": "bazar",
    "কোথায়": "kothay", "কোথায়": "kothay", "বাস": "bus", "স্টেশন": "station",
    "নমস্কার": "nomoskar", "ধন্যবাদ": "dhonnobad", "ডাক্তার": "doctor",
    "হাসপাতাল": "hospital", "সাহায্য": "sahajjo", "ঠিক": "thik", "আছে": "ache",
    "দরকার": "dorkar", "কাজ": "kaj", "খাবার": "khabar", "বিল": "bil",
    "দাম": "daam", "কমাও": "komao", "থামুন": "thamun", "দূর": "dur",
    "রাস্তা": "rasta", "দেখাও": "dekhao", "যাবো": "jabo", "যাব": "jabo",
    "তাড়াতাড়ি": "tara tari", "পুলিশ": "police", "ডাকো": "dako",
    "হারিয়ে": "harie", "গেছি": "gechi", "ফোন": "phone", "চার্জ": "charge",
    "বড়": "boro", "ছোট": "choto", "ঠান্ডা": "thanda", "গরম": "gorom",
    "কেমন": "kemon", "আছো": "acho", "আছি": "achi", "বিদায়": "biday",
    "আমার": "amar", "নাম": "naam", "খুব": "khub", "খিদে": "khide",
    "পেয়েছে": "peyeche", "ঝাল": "jhal", "আমাকে": "amake", "করো": "koro",
    "এখানে": "ekhane", "আজকে": "ajke", "কালকে": "kalke", "ধীরে": "dheere",
    "লাল": "lal", "সাদা": "sada", "কালো": "kalo", "নীল": "nil",
}

ML_SCRIPT = {
    "എനിക്ക്": "enikku", "ഒരു": "oru", "കരിക്ക്": "karikku",
    "വെള്ളം": "vellam", "വേണം": "venam", "തരുമോ": "tharumo",
    "എത്ര": "ethra", "രൂപ": "rupaya", "രൂപയ": "rupaya",
    "ചോറ്": "choru", "നല്ലത്": "nallathu", "മോശം": "mosham",
    "നമസ്കാരം": "namaskaram", "നന്ദി": "nanni",
    "ഡോക്ടർ": "doctor", "ആശുപത്രി": "hospital",
    "ബസ്": "bus", "എവിടെ": "evide", "ഇവിടെ": "ivide",
    "സുഖമാണോ": "sukhamano", "സുഖമാണ്": "sukham aanu",
    "ഭക്ഷണം": "bhakshanam", "വിശക്കുന്നു": "vishakkunnu",
    "എരിവാണ്": "erivanu", "ബിൽ": "bill", "വില": "vila",
    "കുറയ്ക്കൂ": "kurakku", "ശരി": "ok", "ഞാൻ": "njan",
    "വാങ്ങില്ല": "vangilla", "ചന്ത": "chantha",
    "സ്റ്റേഷൻ": "station", "നിർത്തൂ": "niruthu", "ദൂരം": "dooram",
    "വഴി": "vazhi", "കാണിക്കൂ": "kanikku", "പോകും": "pokum",
    "പെട്ടെന്ന്": "pettennu", "എന്റെ": "ente", "ജോലി": "joli",
    "ഉണ്ട്": "undu", "എന്നെ": "enne", "സഹായിക്കൂ": "sahayikku",
    "പോലീസ്": "police", "വിളിക്കൂ": "vilikku", "വഴി തെറ്റി": "vazhi thettipoyi",
    "ഫോൺ": "phone", "ചാർജ്": "charge", "ചെയ്യാമോ": "cheyyamo",
    "വലുത്": "valuthu", "ചെറുത്": "cheruthu", "തണുപ്പ്": "thanuppu",
    "ചൂട്": "choodu", "അതെ": "athe", "അല്ല": "alla",
}

def clean(text):
    t = str(text or "").strip()
    # 1. Pehle native script ko roman me badlo - lambi phrase pehle
    for k, v in sorted(BN_SCRIPT.items(), key=lambda x: -len(x[0])):
        if k in t:
            t = t.replace(k, v)
    for k, v in sorted(ML_SCRIPT.items(), key=lambda x: -len(x[0])):
        if k in t:
            t = t.replace(k, v)
    # 2. Ab clean karo
    t = t.lower()
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def translate_general(text, from_lang, to_lang):
    t = clean(text)
    words = t.split()

    # 1. PHRASE MATCH - Sabse pehle poora meaning dekho (longest first)
    best = None
    best_len = 0
    for bn, ml, en, cat in PHRASES:
        # from wali language ki phrase check karo
        check_phrase = bn if from_lang == "bengali" else ml
        if check_phrase in t and len(check_phrase) > best_len:
            best = (bn, ml, en, cat)
            best_len = len(check_phrase)
    if best:
        bn, ml, en, cat = best
        translated = ml if from_lang == "bengali" else bn
        return {"heard": text, "translated": translated, "english": en, "category": cat, "type": "phrase", "last_word": words[-1] if words else ""}

    # 2. WORD-BY-WORD FALLBACK
    out = []
    en_words = []
    for w in words:
        if from_lang == "bengali":
            en_w = BN_TO_EN.get(w, w)
            ml_w = EN_TO_ML.get(en_w, en_w)
            en_words.append(en_w)
            out.append(ml_w if to_lang == "malayalam" else en_w)
        else:
            en_w = ML_TO_EN.get(w, w)
            bn_w = EN_TO_BN.get(en_w, en_w)
            en_words.append(en_w)
            out.append(bn_w if to_lang == "bengali" else en_w)

    translated = " ".join(out)
    english = " ".join(en_words)

    # 3. MISHEARD - Agar koi word dictionary me nahi mila
    if translated == t or not t:
        return {"heard": text, "translated": "", "english": "", "category": "unknown", "type": "misheard", "last_word": words[-1] if words else text}

    return {"heard": text, "translated": translated, "english": english, "category": "word", "type": "word", "last_word": words[-1] if words else ""}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/translate_stream", methods=["POST"])
def translate_stream():
    d = request.get_json(silent=True) or {}
    text = d.get("text", "")
    from_lang = d.get("from", "bengali")
    to_lang = d.get("to", "malayalam")

    print(f"HEARD RAW: {text} | CLEAN: {clean(text)} | FROM: {from_lang}")

    # NOISE CASE - Sirf tab jab sach me kuch nahi suna
    if not text or not str(text).strip() or len(clean(text)) < 2:
        return jsonify({
            "type": "noise",
            "message": ERRORS["noise_en"],
            "message_bn": ERRORS["noise_bn"],
        })

    result = translate_general(text, from_lang, to_lang)
    result["backchannel"] = random.choice(BACKCHANNEL.get(to_lang, BACKCHANNEL["english"]))
    return jsonify(result)

@app.route("/categories")
def categories():
    cats = sorted(set(c for _,_,_,c in PHRASES))
    return jsonify({"categories": cats, "total_phrases": len(PHRASES), "total_words": len(BN_TO_EN)})

if __name__ == "__main__":
    # app.run(host="0.0.0.0", port=5000, debug=True)
    app.run()