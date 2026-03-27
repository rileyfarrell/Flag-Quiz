import random
import json
import os
from flask import Flask, render_template, session, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "flagquiz_secret_key_2026"
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024  # 8MB max upload

BASE_DIR = os.path.dirname(__file__)
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.json")
REPORTED_FILE = os.path.join(BASE_DIR, "reported_flags.json")
CUSTOM_FLAGS_DIR = os.path.join(BASE_DIR, "static", "flags")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}

# ── Common Countries (original 119) ──
COMMON_COUNTRIES = {
    "af": "Afghanistan", "al": "Albania", "dz": "Algeria", "ar": "Argentina",
    "am": "Armenia", "au": "Australia", "at": "Austria", "az": "Azerbaijan",
    "bs": "Bahamas", "bh": "Bahrain", "bd": "Bangladesh", "by": "Belarus",
    "be": "Belgium", "bz": "Belize", "bj": "Benin", "bt": "Bhutan",
    "bo": "Bolivia", "ba": "Bosnia and Herzegovina", "bw": "Botswana", "br": "Brazil",
    "bn": "Brunei", "bg": "Bulgaria", "bf": "Burkina Faso", "kh": "Cambodia",
    "cm": "Cameroon", "ca": "Canada", "cl": "Chile", "cn": "China",
    "co": "Colombia", "cr": "Costa Rica", "hr": "Croatia", "cu": "Cuba",
    "cy": "Cyprus", "cz": "Czech Republic", "dk": "Denmark", "do": "Dominican Republic",
    "ec": "Ecuador", "eg": "Egypt", "sv": "El Salvador", "ee": "Estonia",
    "et": "Ethiopia", "fi": "Finland", "fr": "France", "ge": "Georgia",
    "de": "Germany", "gh": "Ghana", "gr": "Greece", "gt": "Guatemala",
    "hn": "Honduras", "hu": "Hungary", "is": "Iceland", "in": "India",
    "id": "Indonesia", "ir": "Iran", "iq": "Iraq", "ie": "Ireland",
    "il": "Israel", "it": "Italy", "jm": "Jamaica", "jp": "Japan",
    "jo": "Jordan", "kz": "Kazakhstan", "ke": "Kenya", "kw": "Kuwait",
    "kg": "Kyrgyzstan", "la": "Laos", "lv": "Latvia", "lb": "Lebanon",
    "ly": "Libya", "lt": "Lithuania", "lu": "Luxembourg", "mg": "Madagascar",
    "my": "Malaysia", "mv": "Maldives", "ml": "Mali", "mx": "Mexico",
    "mn": "Mongolia", "me": "Montenegro", "ma": "Morocco", "mz": "Mozambique",
    "mm": "Myanmar", "na": "Namibia", "np": "Nepal", "nl": "Netherlands",
    "nz": "New Zealand", "ni": "Nicaragua", "ng": "Nigeria", "kp": "North Korea",
    "mk": "North Macedonia", "no": "Norway", "om": "Oman", "pk": "Pakistan",
    "pa": "Panama", "py": "Paraguay", "pe": "Peru", "ph": "Philippines",
    "pl": "Poland", "pt": "Portugal", "qa": "Qatar", "ro": "Romania",
    "ru": "Russia", "rw": "Rwanda", "sa": "Saudi Arabia", "sn": "Senegal",
    "rs": "Serbia", "sg": "Singapore", "sk": "Slovakia", "si": "Slovenia",
    "so": "Somalia", "za": "South Africa", "kr": "South Korea", "es": "Spain",
    "lk": "Sri Lanka", "sd": "Sudan", "se": "Sweden", "ch": "Switzerland",
    "sy": "Syria", "tw": "Taiwan", "tj": "Tajikistan", "tz": "Tanzania",
    "th": "Thailand", "tg": "Togo", "tn": "Tunisia", "tr": "Turkey",
    "tm": "Turkmenistan", "ug": "Uganda", "ua": "Ukraine", "ae": "United Arab Emirates",
    "gb": "United Kingdom", "us": "United States", "uy": "Uruguay", "uz": "Uzbekistan",
    "ve": "Venezuela", "vn": "Vietnam", "ye": "Yemen", "zm": "Zambia", "zw": "Zimbabwe",
}

# ── All Countries & Territories (flagcdn.com supported) ──
ALL_COUNTRIES = {
    **COMMON_COUNTRIES,
    "ad": "Andorra", "ag": "Antigua and Barbuda", "ai": "Anguilla", "ao": "Angola",
    "as": "American Samoa", "aw": "Aruba", "ax": "Åland Islands",
    "bb": "Barbados", "bi": "Burundi", "bl": "Saint Barthélemy", "bm": "Bermuda",
    "bq": "Bonaire", "cd": "DR Congo", "cf": "Central African Republic",
    "cg": "Congo", "ci": "Côte d'Ivoire", "ck": "Cook Islands", "cv": "Cape Verde",
    "cw": "Curaçao", "cx": "Christmas Island", "dj": "Djibouti", "dm": "Dominica",
    "eh": "Western Sahara", "er": "Eritrea", "fj": "Fiji", "fk": "Falkland Islands",
    "fm": "Micronesia", "fo": "Faroe Islands", "ga": "Gabon", "gd": "Grenada",
    "gf": "French Guiana", "gg": "Guernsey", "gi": "Gibraltar", "gl": "Greenland",
    "gm": "Gambia", "gn": "Guinea", "gp": "Guadeloupe", "gq": "Equatorial Guinea",
    "gs": "South Georgia", "gu": "Guam", "gw": "Guinea-Bissau", "gy": "Guyana",
    "hk": "Hong Kong", "ht": "Haiti", "im": "Isle of Man",
    "io": "British Indian Ocean Territory", "je": "Jersey", "ki": "Kiribati",
    "km": "Comoros", "kn": "Saint Kitts and Nevis", "ky": "Cayman Islands",
    "lc": "Saint Lucia", "li": "Liechtenstein", "lr": "Liberia", "ls": "Lesotho",
    "mc": "Monaco", "md": "Moldova", "mf": "Saint Martin", "mh": "Marshall Islands",
    "mo": "Macau", "mp": "Northern Mariana Islands", "mq": "Martinique",
    "mr": "Mauritania", "ms": "Montserrat", "mt": "Malta", "mu": "Mauritius",
    "mw": "Malawi", "nc": "New Caledonia", "ne": "Niger", "nf": "Norfolk Island",
    "nr": "Nauru", "nu": "Niue", "pf": "French Polynesia", "pg": "Papua New Guinea",
    "pm": "Saint Pierre and Miquelon", "pn": "Pitcairn Islands", "pr": "Puerto Rico",
    "ps": "Palestine", "pw": "Palau", "re": "Réunion", "sb": "Solomon Islands",
    "sc": "Seychelles", "sh": "Saint Helena", "sj": "Svalbard and Jan Mayen",
    "sl": "Sierra Leone", "sm": "San Marino", "sr": "Suriname", "ss": "South Sudan",
    "st": "São Tomé and Príncipe", "sx": "Sint Maarten", "sz": "Eswatini",
    "tc": "Turks and Caicos Islands", "td": "Chad", "tf": "French Southern Territories",
    "tk": "Tokelau", "tl": "Timor-Leste", "to": "Tonga", "tt": "Trinidad and Tobago",
    "tv": "Tuvalu", "va": "Vatican City", "vc": "Saint Vincent and the Grenadines",
    "vg": "British Virgin Islands", "vi": "US Virgin Islands", "vu": "Vanuatu",
    "wf": "Wallis and Futuna", "ws": "Samoa", "xk": "Kosovo", "yt": "Mayotte",
}

# ── US States (50) ──
US_STATES = {
    "us-al": "Alabama", "us-ak": "Alaska", "us-az": "Arizona", "us-ar": "Arkansas",
    "us-ca": "California", "us-co": "Colorado", "us-ct": "Connecticut", "us-de": "Delaware",
    "us-fl": "Florida", "us-ga": "Georgia (US)", "us-hi": "Hawaii", "us-id": "Idaho",
    "us-il": "Illinois", "us-in": "Indiana", "us-ia": "Iowa", "us-ks": "Kansas",
    "us-ky": "Kentucky", "us-la": "Louisiana", "us-me": "Maine", "us-md": "Maryland",
    "us-ma": "Massachusetts", "us-mi": "Michigan", "us-mn": "Minnesota",
    "us-ms": "Mississippi", "us-mo": "Missouri", "us-mt": "Montana", "us-ne": "Nebraska",
    "us-nv": "Nevada", "us-nh": "New Hampshire", "us-nj": "New Jersey",
    "us-nm": "New Mexico", "us-ny": "New York", "us-nc": "North Carolina",
    "us-nd": "North Dakota", "us-oh": "Ohio", "us-ok": "Oklahoma", "us-or": "Oregon",
    "us-pa": "Pennsylvania", "us-ri": "Rhode Island", "us-sc": "South Carolina",
    "us-sd": "South Dakota", "us-tn": "Tennessee", "us-tx": "Texas", "us-ut": "Utah",
    "us-vt": "Vermont", "us-va": "Virginia", "us-wa": "Washington",
    "us-wv": "West Virginia", "us-wi": "Wisconsin", "us-wy": "Wyoming",
}

# ── Indian States & Union Territories (36) ──
INDIA_STATES = {
    "in-ap": "Andhra Pradesh", "in-ar": "Arunachal Pradesh", "in-as": "Assam",
    "in-br": "Bihar", "in-cg": "Chhattisgarh", "in-ga": "Goa", "in-gj": "Gujarat",
    "in-hr": "Haryana", "in-hp": "Himachal Pradesh", "in-jh": "Jharkhand",
    "in-ka": "Karnataka", "in-kl": "Kerala", "in-mp": "Madhya Pradesh",
    "in-mh": "Maharashtra", "in-mn": "Manipur", "in-ml": "Meghalaya",
    "in-mz": "Mizoram", "in-nl": "Nagaland", "in-od": "Odisha", "in-pb": "Punjab",
    "in-rj": "Rajasthan", "in-sk": "Sikkim", "in-tn": "Tamil Nadu",
    "in-tg": "Telangana", "in-tr": "Tripura", "in-up": "Uttar Pradesh",
    "in-uk": "Uttarakhand", "in-wb": "West Bengal",
    "in-an": "Andaman and Nicobar Islands", "in-ch": "Chandigarh",
    "in-dn": "Dadra Nagar Haveli and Daman Diu", "in-dl": "Delhi",
    "in-jk": "Jammu and Kashmir", "in-la": "Ladakh", "in-ld": "Lakshadweep",
    "in-py": "Puducherry",
}

# ── Category registry ──
CATEGORIES = {
    "common": {"label": "Common Countries", "entries": COMMON_COUNTRIES},
    "all_countries": {"label": "All Countries & Territories", "entries": ALL_COUNTRIES},
    "us_states": {"label": "US States", "entries": US_STATES, "needs_upload": True},
    "india_states": {"label": "Indian States & UTs", "entries": INDIA_STATES, "needs_upload": True},
}

# Combined lookup for all possible entries
ALL_ENTRIES = {}
ALL_ENTRIES.update(ALL_COUNTRIES)
ALL_ENTRIES.update(US_STATES)
ALL_ENTRIES.update(INDIA_STATES)


def load_json(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return []


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_leaderboard():
    return load_json(LEADERBOARD_FILE)


def save_leaderboard(board):
    save_json(LEADERBOARD_FILE, board)


def load_reported():
    data = load_json(REPORTED_FILE)
    return data if isinstance(data, list) else []


def save_reported(reported):
    save_json(REPORTED_FILE, reported)


def get_custom_flags():
    """Return set of codes that have custom uploaded flags."""
    custom = set()
    if os.path.isdir(CUSTOM_FLAGS_DIR):
        for f in os.listdir(CUSTOM_FLAGS_DIR):
            name, ext = os.path.splitext(f)
            if ext.lower().lstrip(".") in ALLOWED_EXTENSIONS:
                custom.add(name.lower())
    return custom


def flag_url(code):
    """Return flag image URL — custom upload first, then flagcdn for countries, else None."""
    custom = get_custom_flags()
    if code in custom:
        for ext in ALLOWED_EXTENSIONS:
            path = os.path.join(CUSTOM_FLAGS_DIR, f"{code}.{ext}")
            if os.path.exists(path):
                return f"/static/flags/{code}.{ext}"

    # Country codes (no dash) use flagcdn.com
    if "-" not in code:
        return f"https://flagcdn.com/w320/{code}.png"

    # State flags with no upload — return None (frontend shows placeholder)
    return None


@app.route("/")
def index():
    cat_info = []
    for key, cat in CATEGORIES.items():
        cat_info.append({
            "key": key,
            "label": cat["label"],
            "count": len(cat["entries"]),
            "needs_upload": cat.get("needs_upload", False),
        })
    return render_template("index.html", categories=cat_info)


@app.route("/api/start", methods=["POST"])
def start_game():
    data = request.get_json()
    name = data.get("name", "Anonymous").strip() or "Anonymous"
    selected = data.get("categories", ["common"])

    # Build combined entry pool from selected categories
    pool = {}
    for cat_key in selected:
        if cat_key in CATEGORIES:
            pool.update(CATEGORIES[cat_key]["entries"])

    if not pool:
        pool = COMMON_COUNTRIES.copy()

    codes = list(pool.keys())
    random.shuffle(codes)

    session["player_name"] = name
    session["score"] = 0
    session["total"] = 0
    session["remaining"] = codes
    session["pool"] = pool
    session["total_flags"] = len(codes)

    return jsonify({"ok": True, "total_flags": len(codes)})


@app.route("/api/question")
def get_question():
    remaining = session.get("remaining", [])
    pool = session.get("pool", {})
    if not remaining:
        return jsonify({"done": True})

    correct_code = remaining[0]
    correct_name = pool.get(correct_code, ALL_ENTRIES.get(correct_code, correct_code))

    # Pick 3 wrong answers from the same pool
    all_names = list(pool.values())
    wrong_names = random.sample([n for n in all_names if n != correct_name], min(3, len(all_names) - 1))
    options = wrong_names + [correct_name]
    random.shuffle(options)

    session["current_answer"] = correct_name
    session["current_code"] = correct_code

    furl = flag_url(correct_code)
    return jsonify({
        "code": correct_code,
        "flag_url": furl,
        "options": options,
        "remaining": len(remaining),
        "done": False,
    })


@app.route("/api/answer", methods=["POST"])
def check_answer():
    data = request.get_json()
    picked = data.get("answer", "")
    correct = session.get("current_answer", "")
    is_correct = picked == correct

    session["total"] = session.get("total", 0) + 1
    if is_correct:
        session["score"] = session.get("score", 0) + 1

    remaining = session.get("remaining", [])
    if remaining:
        remaining.pop(0)
        session["remaining"] = remaining

    total_flags = session.get("total_flags", 1)
    done = len(remaining) == 0
    result = {
        "correct": is_correct,
        "answer": correct,
        "score": session["score"],
        "total": session["total"],
        "remaining": len(remaining),
        "total_flags": total_flags,
        "done": done,
    }

    if done:
        pct = round(session["score"] / total_flags * 100, 1)
        board = load_leaderboard()
        board.append({
            "name": session.get("player_name", "Anonymous"),
            "score": session["score"],
            "total": total_flags,
            "pct": pct,
        })
        board.sort(key=lambda x: (-x["pct"], -x["score"]))
        board = board[:20]
        save_leaderboard(board)
        result["pct"] = pct

    return jsonify(result)


@app.route("/api/end", methods=["POST"])
def end_game():
    score = session.get("score", 0)
    total = session.get("total", 0)
    if total == 0:
        return jsonify({"score": 0, "total": 0, "pct": 0})
    pct = round(score / total * 100, 1)
    board = load_leaderboard()
    board.append({
        "name": session.get("player_name", "Anonymous"),
        "score": score,
        "total": total,
        "pct": pct,
    })
    board.sort(key=lambda x: (-x["pct"], -x["score"]))
    board = board[:20]
    save_leaderboard(board)
    session["remaining"] = []
    return jsonify({"score": score, "total": total, "pct": pct})


@app.route("/api/report", methods=["POST"])
def report_flag():
    code = session.get("current_code", "")
    if not code:
        return jsonify({"ok": False, "msg": "No current flag"})
    name = ALL_ENTRIES.get(code, code)
    reported = load_reported()
    if code not in [r["code"] for r in reported]:
        reported.append({"code": code, "name": name})
        save_reported(reported)
    return jsonify({"ok": True, "msg": f"{name} flagged as wrong"})


@app.route("/api/reported")
def get_reported():
    reported = load_reported()
    custom = get_custom_flags()
    for r in reported:
        r["has_custom"] = r["code"] in custom
    return jsonify(reported)


@app.route("/api/reported/delete", methods=["POST"])
def delete_reported():
    data = request.get_json()
    code = data.get("code", "")
    reported = load_reported()
    reported = [r for r in reported if r["code"] != code]
    save_reported(reported)
    return jsonify({"ok": True})


@app.route("/api/upload", methods=["POST"])
def upload_flag():
    code = request.form.get("code", "").strip().lower()
    if code not in ALL_ENTRIES:
        return jsonify({"ok": False, "msg": "Invalid code"}), 400

    if "flag" not in request.files:
        return jsonify({"ok": False, "msg": "No file uploaded"}), 400

    f = request.files["flag"]
    if not f.filename:
        return jsonify({"ok": False, "msg": "No file selected"}), 400

    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"ok": False, "msg": f"Invalid file type. Use: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

    # Remove existing custom flag
    for old_ext in ALLOWED_EXTENSIONS:
        old_path = os.path.join(CUSTOM_FLAGS_DIR, f"{code}.{old_ext}")
        if os.path.exists(old_path):
            os.remove(old_path)

    filepath = os.path.join(CUSTOM_FLAGS_DIR, f"{code}.{ext}")
    f.save(filepath)

    return jsonify({"ok": True, "msg": f"Flag uploaded for {ALL_ENTRIES[code]}"})


@app.route("/api/countries")
def get_countries():
    """Return sorted list of all entries for the upload dropdown."""
    return jsonify([{"code": k, "name": v} for k, v in sorted(ALL_ENTRIES.items(), key=lambda x: x[1])])


@app.route("/api/leaderboard")
def get_leaderboard():
    return jsonify(load_leaderboard())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8090, debug=True)
