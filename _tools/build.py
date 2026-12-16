#!/usr/bin/env python3
"""Builds the app pages of jlauapps.com from the App Store texts and screenshots.

    python3 _tools/build.py

Writes (English at the root, German under /de/):
  /index.html, /de/index.html            all apps and the contact form
  /<app>/index.html, /de/<app>/index.html  one page per app
  /imprint/, /de/impressum/, /404.html, /sitemap.xml, /robots.txt, /llms.txt
  /assets/apps/<app>/                     icon and screenshots, resized for the web
The privacy pages (/<app>/privacy/) are left exactly as they are: App Store Connect and the
apps link to them.
"""
import datetime
import html
import json
import os
import re
import unicodedata
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from apps import APPS, DOCS, ETF_TEXTS, EXTERNAL, GROUPS  # noqa: E402
import l10n  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = "https://jlauapps.com"
ICONS = "/tmp/site-icons"  # 1024 px icons, collected beforehand (App Store artwork or the projects)
LANGS = ["en", "de"]  # plus every language of l10n.NEW whose texts are complete (see load_languages)
SHOTS_PER_APP = 6
CONTACT_EMAIL = "jlauapps@gmail.com"
# Cloudflare Worker (../jlauapps-contact) that mails the contact form through Resend.
CONTACT_ENDPOINT = "https://jlauapps-contact.stitchcompanion.workers.dev/"
DEVELOPER_URL = "https://apps.apple.com/developer/julian-lau/id1603050262"
SAME_AS = [DEVELOPER_URL, "https://github.com/Julianlau1998", "https://yarnspace.app/", "https://ranktutor.app/"]
GUIDES_PUBLISHED = "2026-11-09"

# FAQ per app and the guide articles, written from the store texts and the apps' code.
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
with open(os.path.join(CONTENT, "faq.json")) as f:
    FAQ = json.load(f)
with open(os.path.join(CONTENT, "guides.json")) as f:
    GUIDES = json.load(f)

# Apps that aren't in the App Store yet: their page is hand-written (and left alone by this script),
# but guides can already belong to them. Their guides point to that page instead of the store.
# Once an app is out, it moves to APPS in apps.py and leaves this list.
UPCOMING = []

UI = {
    "en": dict(
        site_title="JL Apps – Apps for iPhone, iPad & Mac by Julian Lau",
        site_description="Apps for iPhone, iPad and Mac by Julian Lau: party games, vocabulary flashcards, code and LaTeX editors, SEO, finance and App Store tools.",
        hero_kicker="Independent apps from Germany",
        hero_title="Apps that just work.",
        hero_text="Fast, focused apps for iPhone, iPad and Mac for playing, learning, writing, coding and your money. No accounts, no clutter.",
        see_apps="See all apps", contact="Contact", apps="Apps",
        download="Download on the App Store", free="Free · In-app purchases",
        download_play="Get it on Google Play", free_play="Free on Google Play",
        more_apps="More apps", privacy="Privacy Policy", imprint="Imprint",
        visit_site="Visit website", learn_more="Learn more",
        contact_title="Get in touch",
        contact_text="Questions, ideas or a problem with one of my apps? Write me, I read every message.",
        email_label="Your email", message_label="Your message", send="Send message",
        sent="Thanks! Your message is on its way and I'll get back to you soon.",
        features="Features", screenshots="Screenshots", made_by="Made by Julian Lau",
        on="for", lang_switch="Deutsch", platforms_join=", ",
        not_found_title="Page not found", not_found_text="This page doesn't exist (anymore). Here are my apps instead.",
        back_home="Back to all apps",
        facts="iPhone, iPad, Mac & Apple Watch",
        stats=("apps", "free guides", "platforms", "accounts needed"),
        also_on="Also on {devices}", also_on_text="The same app on the bigger screen, with your data in sync through iCloud.",
        and_="and", all_apps_filter="All",
        free_short="Free", get_app="Get {name}",
        faq="Frequently asked questions", guides="Guides", guides_path="guides",
        guides_title="Guides: workout plans, game rules, Python, ETF | JL Apps",
        guides_description="Free guides: workout plans and strength training, party game rules, vocabulary learning, coding on iPad and iPhone, LaTeX, Markdown and ETF taxes.",
        guides_text="Rules, explanations and worked examples. Free to read, with the app that does it for you.",
        guides_for="Guides for {name}", all_guides="All guides", read_guide="Read guide", more_guides="More guides",
        guide_app="The app for this", screenshot="screenshot",
        guide_label="Guide", try_in="Do it with {name}", get_short="Get", free_store="Free on the App Store",
        coming_soon="Coming soon to the App Store", mail_subject="new message", pro_details="More about Pro", search_guides="Search guides", no_guides="No guide matches your search.", toc="On this page", popular="Popular apps", group_text={"create": "Editors for code, Python, LaTeX, Markdown and plain text, on iPhone, iPad and Mac.", "play": "Party games for game night, vocabulary flashcards and a companion for knitting and crochet.", "money": "App Store numbers, website SEO, net worth and ETF savings plans at a glance.", "health": "Plan your workouts, log every set and see your progress.", "everyday": "Quick calculators for your budget, fuel costs, VAT and PayPal fees."}, rating="Rated {value} out of 5 on the App Store", in_store="on the App Store", send_error="That didn't work. Please write to {email} directly.", updated="Updated {date}",
        author_bio="Julian Lau is an independent developer from Bonn, Germany, and builds the apps on this site. Every guide is checked against the apps themselves and official sources.", all_apps="All apps",
    ),
    "de": dict(
        site_title="JL Apps – Apps für iPhone, iPad & Mac von Julian Lau",
        site_description="Apps für iPhone, iPad und Mac von Julian Lau: Partyspiele, Vokabelkarten, Code- und LaTeX-Editoren, SEO-, Finanz- und App-Store-Tools.",
        hero_kicker="Unabhängige Apps aus Deutschland",
        hero_title="Apps, die einfach funktionieren.",
        hero_text="Schnelle, durchdachte Apps für iPhone, iPad und Mac zum Spielen, Lernen, Schreiben, Programmieren und für dein Geld. Ohne Konto, ohne Ballast.",
        see_apps="Alle Apps ansehen", contact="Kontakt", apps="Apps",
        download="Laden im App Store", free="Gratis · In-App-Käufe",
        download_play="Jetzt bei Google Play", free_play="Gratis bei Google Play",
        more_apps="Weitere Apps", privacy="Datenschutz", imprint="Impressum",
        visit_site="Zur Website", learn_more="Mehr erfahren",
        contact_title="Kontakt",
        contact_text="Fragen, Ideen oder ein Problem mit einer meiner Apps? Schreib mir, ich lese jede Nachricht.",
        email_label="Deine E-Mail-Adresse", message_label="Deine Nachricht", send="Nachricht senden",
        sent="Danke! Deine Nachricht ist unterwegs und ich melde mich bald.",
        features="Funktionen", screenshots="Screenshots", made_by="Entwickelt von Julian Lau",
        on="für", lang_switch="English", platforms_join=", ",
        not_found_title="Seite nicht gefunden", not_found_text="Diese Seite gibt es nicht (mehr). Hier sind stattdessen meine Apps.",
        back_home="Zu allen Apps",
        facts="iPhone, iPad, Mac & Apple Watch",
        stats=("Apps", "Ratgeber gratis", "Plattformen", "Konten nötig"),
        also_on="Auch für {devices}", also_on_text="Dieselbe App auf dem großen Bildschirm.",
        and_="und", all_apps_filter="Alle",
        free_short="Gratis", get_app="{name} laden",
        faq="Häufige Fragen", guides="Ratgeber", guides_path="ratgeber",
        guides_title="Ratgeber: Trainingspläne, Spielregeln, Python | JL Apps",
        guides_description="Kostenlose Ratgeber: Trainingspläne und Krafttraining, Partyspiel-Regeln, Vokabeln lernen, Programmieren auf iPad und iPhone, LaTeX und ETF-Steuern.",
        guides_text="Regeln, Erklärungen und Rechenbeispiele. Kostenlos zum Nachlesen, mit der passenden App dazu.",
        guides_for="Ratgeber zu {name}", all_guides="Alle Ratgeber", read_guide="Zum Ratgeber", more_guides="Weitere Ratgeber",
        guide_app="Die passende App", screenshot="Screenshot",
        guide_label="Ratgeber", try_in="Mit {name} geht's einfacher", get_short="Laden", free_store="Gratis im App Store",
        coming_soon="Bald im App Store", mail_subject="neue Nachricht", pro_details="Mehr zu Pro", search_guides="Ratgeber durchsuchen", no_guides="Kein Ratgeber passt zu deiner Suche.", toc="Auf dieser Seite", popular="Beliebte Apps", group_text={"create": "Editoren für Code, Python, LaTeX, Markdown und Text, auf iPhone, iPad und Mac.", "play": "Partyspiele für den Spieleabend, Vokabelkarten und ein Begleiter fürs Stricken und Häkeln.", "money": "App-Store-Zahlen, Website-SEO, Vermögen und ETF-Sparpläne im Blick.", "health": "Training planen, jeden Satz eintragen und den Fortschritt sehen.", "everyday": "Schnelle Rechner für Haushaltsbuch, Spritkosten, Mehrwertsteuer und PayPal-Gebühren."}, rating="Mit {value} von 5 Sternen im App Store bewertet", in_store="im App Store", send_error="Das hat leider nicht geklappt. Schreib mir gern direkt an {email}.", updated="Stand: {date}",
        author_bio="Julian Lau ist unabhängiger Entwickler aus Bonn und baut die Apps auf dieser Seite. Jeder Ratgeber wird an den Apps selbst und an offiziellen Quellen geprüft.", all_apps="Alle Apps",
    ),
}

BOILERPLATE = re.compile(
    r"(Die Zahlung erfolgt|Payment is charged|Nutzungsbedingungen:|Terms of Use:|Datenschutz:|Privacy Policy:|"
    r"Datenschutzerklärung:|EULA|verlängern sich automatisch|renew automatically)", re.I)


# ---------------------------------------------------------------- texts

def store_texts(path):
    """Name, subtitle, promo, keywords and description per language from an App Store Texte.md."""
    source = open(path).read()
    result = {}
    sections = re.split(r"\n## ", "\n" + source)
    for section in sections:
        head = section.split("\n", 1)[0].lower()
        # "## Deutsch (de-DE)" / "## English (en-US)", or just the locale ("## de-DE", "## en-US").
        lang = ("de" if head.startswith(("deutsch", "de-de")) else
                "en" if head.startswith(("englisch", "english", "en-us")) else None)
        if not lang or lang in result:
            continue
        result[lang] = dict(
            name=field(section, ("Name",)),
            subtitle=field(section, ("Untertitel", "Subtitle")),
            promo=field(section, ("Werbetext", "Promotional Text")),
            keywords=field(section, ("Schlüsselwörter", "Keywords")),
            description=field(section, ("Beschreibung", "Description")),
        )
    return result


def field(section, labels):
    for label in labels:
        # "### Label (n/30 Zeichen)" followed by a fenced block …
        m = re.search(r"### " + re.escape(label) + r"\b[^\n]*\n+```[a-z]*\n(.*?)```", section, re.S)
        if m:
            return m.group(1).strip()
        # … or "**Label (30):** value" / "**Label (4000):**\n\nvalue" up to the next bold label.
        m = re.search(r"\*\*" + re.escape(label) + r"\b[^*]*\*\*[ \t]*(.*?)(?=\n\*\*[A-ZÄÖÜ][^*\n]*\*\*|\n---|\Z)", section, re.S)
        if m:
            return m.group(1).strip()
    return ""


def parse_description(text):
    """Intro paragraphs and sections (UPPERCASE heading, paragraphs, bullets) of a store description."""
    intro, sections, current = [], [], None
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line.rstrip() for line in block.strip().split("\n") if line.strip()]
        if not lines or BOILERPLATE.search(lines[0]):
            continue
        first = lines[0]
        letters = re.sub(r"[^A-Za-zÄÖÜäöüß]", "", first)
        if letters and letters.upper() == letters and len(first) < 60 and not first.startswith("•"):
            current = dict(title=first, items=[], text=[], blocks=[])
            sections.append(current)
            lines = lines[1:]
        for line in lines:
            if BOILERPLATE.search(line):
                continue
            target = current if current else None
            if line.startswith(("•", "-", "–")):
                item = line.lstrip("•-– ").strip()
                (target["items"] if target else intro).append(item)
                if target:
                    target["blocks"].append(("li", item))
            elif target:
                target["text"].append(line)
                target["blocks"].append(("p", line))
            else:
                intro.append(line)
    return intro, sections


def nice_title(title, lang):
    """UPPERCASE store headings → readable headings (keeps brand words)."""
    words = title.split()
    keep = {"AI", "KI", "PRO", "LIVE", "PDF", "PNG", "HTML", "CSS", "JS", "CSV", "ETF", "FSRS", "API", "IOS", "IPAD", "MAC", "SFTP", "SSH", "CPU", "RAM"}
    out = []
    for i, word in enumerate(words):
        bare = re.sub(r"[^A-Za-zÄÖÜ]", "", word.upper())
        if bare in keep:
            out.append(word.upper().replace("IPAD", "iPad").replace("IOS", "iOS").replace("MAC", "Mac"))
        elif i == 0 or lang == "de":
            out.append(word.capitalize())
        else:
            out.append(word.lower() if word.lower() in {"and", "or", "the", "a", "of", "for", "to", "in", "on", "with", "at", "your"} else word.capitalize())
    text = " ".join(out)
    for brand in ("Cardfox", "HowlNight", "AdNumbers", "Texlet", "Python", "Jupyter", "Markdown", "LaTeX", "AdMob", "AdSense", "Apple Watch", "Apple Intelligence", "Siri", "iCloud"):
        text = re.sub(re.escape(brand), brand, text, flags=re.I)
    return text


def app_texts(app):
    if app["texts"] is None:
        return ETF_TEXTS
    texts = store_texts(app["texts"])
    # The store's promotional text sometimes announces an update ("Completely rebuilt…"); the site
    # uses a timeless line instead where one is given.
    for lang, promo in app.get("promo", {}).items():
        texts[lang]["promo"] = promo
    return texts


# The site never mentions ads (the store texts do, as a Pro perk): such list items are dropped,
# such phrases cut from sentences.
AD_ITEM = re.compile(r"^(no ads|ad-free|keine werbung|ohne werbung|werbefrei|sin anuncios|sans publicités?|広告なし)\.?$", re.I)
AD_PHRASES = [
    (r"Subscribe monthly or yearly to remove all ads and get:", "Subscribe monthly or yearly to get:"),
    (r"removes all ads and adds", "adds"),
    (r"entfernst du alle Werbung und schaltest frei:", "schaltest du frei:"),
    (r"entfernst du alle Werbung und schaltest", "schaltest"),
    (r"(Pro adds) no ads, ", r"\1 "), (r"(Pro bringt) keine Werbung, ", r"\1 "),
    (r", (all without ads|alles ohne Werbung)", ""),
    (r",? (and|und) (no ads|keine Werbung)", ""), (r", (no ads|keine Werbung|ohne Werbung)(?=[,.])", ""),
]


AD_SENTENCE = re.compile(r"\b(ads|ad-free|AdMob|Werbung|werbefrei|anuncios|publicités?)\b|広告", re.I)


def without_ads(text):
    for pattern, repl in AD_PHRASES:
        text = re.sub(pattern, repl, text)
    # Whole sentences about ads ("The free version shows ads, Pro is ad-free.") are dropped.
    sentences = re.split(r"(?<=[.!?。])\s*", text)
    kept = [x for x in sentences if not AD_SENTENCE.search(x)]
    return " ".join(x for x in kept if x).replace("。 ", "。") if len(kept) != len(sentences) else text


def strip_ads(intro, sections):
    for sec in sections:
        sec["blocks"] = [(k, without_ads(v)) for k, v in sec["blocks"] if not (k == "li" and AD_ITEM.match(v.strip()))]
        sec["items"] = [v for k, v in sec["blocks"] if k == "li"]
        sec["text"] = [v for k, v in sec["blocks"] if k == "p"]
    return [without_ads(p) for p in intro], sections


def app_sections(app, lang, texts):
    """Intro and feature sections: parsed from the store description (English, German), or the
    translated ones (other languages), which follow the English sections one to one. Without ads."""
    intro, sections = strip_ads(*app_sections_raw(app, lang, texts))
    return with_term(app, lang, texts, intro), sections


def with_term(app, lang, texts, intro):
    """Apps with a brand name (Texta, Pylet): say what the app is at its first mention in the intro,
    so the search term ("txt editor", "Python editor") stays in the first paragraph."""
    term = app.get("term", {}).get(lang)
    if not term:
        return intro
    brand = short_name(texts["name"])
    out, done = [], False
    for p in intro:
        if not done and brand in p:
            new = (p.replace(f"{brand}は", f"{brand}（{term}）は", 1) if lang == "ja"
                   else re.sub(rf"\b{re.escape(brand)}\b(?= )", f"{brand}, {term},", p, count=1))
            done = new != p
            p = new
        out.append(p)
    return out


def app_sections_raw(app, lang, texts):
    if "sections" not in texts:
        return parse_description(texts["description"])
    english = parse_description(app_texts_cache[app["slug"]]["en"]["description"])[1]
    sections = []
    for index, source in enumerate(texts["sections"]):
        blocks = [(kind, value) for kind, value in source["blocks"]]
        title = source["title"] if lang == "ja" else source["title"].upper()
        sections.append(dict(title=title, blocks=blocks, items=[v for k, v in blocks if k == "li"],
                             text=[v for k, v in blocks if k == "p"],
                             pro=re.search(r"\bPRO\b|PREMIUM|PLUS\b", english[index]["title"]) is not None))
    return texts["intro"], sections


app_texts_cache = {}


def load_languages():
    """Adds every language of l10n.NEW whose site.json covers all apps: its interface strings,
    group and genre names, app texts, FAQ and guides. Returns the app texts per app and language."""
    texts = {app["slug"]: app_texts(app) for app in APPS}
    app_texts_cache.update(texts)
    english_sections = {slug: len(parse_description(t["en"]["description"])[1]) for slug, t in texts.items()}
    by_slug = {g["slug"]["en"]: g for g in GUIDES}
    for lang in l10n.PUBLISHED:
        data = l10n.site(lang)
        if not data:
            continue
        missing = [a["slug"] for a in APPS if a["slug"] not in data.get("apps", {})]
        missing_ui = [k for k in UI["en"] if k not in data.get("ui", {})]
        if missing or missing_ui:
            print(f"{lang}: not built yet, missing apps {missing} / strings {missing_ui}")
            continue
        wrong = [slug for slug, n in english_sections.items() if len(data["apps"][slug]["sections"]) != n]
        if wrong:
            raise SystemExit(f"{lang}: section count differs from English for {wrong}")
        ui = dict(data["ui"])
        ui["stats"] = tuple(ui["stats"])
        UI[lang] = ui
        for key, names in GROUPS.items():
            names[lang] = data["groups"][key]
        for app in APPS:
            app["genre"][lang] = data["genres"][app["slug"]]
            t = data["apps"][app["slug"]]
            texts[app["slug"]][lang] = dict(name=t["name"], subtitle=t["subtitle"], promo=t["promo"], keywords=t.get("keywords", ""),
                                            description="", intro=t["intro"], sections=t["sections"])
            if t.get("faq"):
                FAQ.setdefault(app["slug"], {})[lang] = t["faq"]
        for item in EXTERNAL:
            for field in ("name", "subtitle", "blurb"):
                item[field][lang] = data["external"][item["slug"]].get(field, item[field]["en"])
        for guide in l10n.guides(lang):
            entry = by_slug.get(guide["source"]) if guide.get("source") else None
            if entry is None:  # a topic of this country only
                entry = dict(app=guide["app"], slug={})
                GUIDES.append(entry)
            entry["slug"][lang] = guide["slug"]
            entry[lang] = {k: guide[k] for k in ("title", "description", "h1", "intro", "sections", "faq") if k in guide}
        LANGS.append(lang)
    LANGS.sort(key=l10n.LANGS.index)
    return texts


def platforms(description, lang):
    items = ["iPhone", "iPad"]
    if re.search(r"\bMac\b", description):
        items.append("Mac")
    if "Apple Watch" in description:
        items.append("Apple Watch")
    return items


# ---------------------------------------------------------------- images

def max_side(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    return max([int(n) for n in re.findall(r"pixel(?:Width|Height): (\d+)", out)] or [0])


# Screenshots are shown up to ~340 pt wide, so they need ~700 px for Retina screens (640 px tall was blurry).
SHOT_SIZE = 1400


def resize(src, dst, width, fmt="jpeg", quality=82):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src) and max_side(dst) == min(width, max_side(src)) \
            and (fmt != "jpeg" or os.path.exists(dst[:-4] + ".webp")):
        return
    args = ["sips", "-Z", str(width), src, "--out", dst]
    if fmt == "jpeg":
        args = ["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), "-Z", str(width), src, "--out", dst]
    subprocess.run(args, check=True, capture_output=True)
    if fmt == "jpeg":
        # A WebP copy for browsers that take it (about a third smaller).
        subprocess.run(["cwebp", "-quiet", "-q", "80", dst, "-o", dst[:-4] + ".webp"], check=True, capture_output=True)


def web_icon(url):
    """The 256 px PNG icon as WebP (a tenth of the size); PNGs stay for share images and Apple."""
    png = os.path.join(ROOT, url.lstrip("/"))
    webp = png[:-4] + ".webp"
    if os.path.exists(png) and (not os.path.exists(webp) or os.path.getmtime(webp) < os.path.getmtime(png)):
        subprocess.run(["cwebp", "-quiet", "-q", "88", "-alpha_q", "95", png, "-o", webp], check=True, capture_output=True)
    return url[:-4] + ".webp" if os.path.exists(webp) else url


def app_images(app):
    """Icon and up to SHOTS_PER_APP screenshots per language, as web-sized files. Returns their URLs."""
    slug = app["slug"]
    folder = os.path.join(ROOT, "assets", "apps", slug)
    resize(os.path.join(ICONS, f"{slug}.png"), os.path.join(folder, "icon.png"), 256, fmt="png")
    resize(os.path.join(ICONS, f"{slug}.png"), os.path.join(folder, "icon-512.png"), 512, fmt="png")
    shots = {}
    if not os.path.isdir(app["shots"]):
        # Source screenshots moved or deleted: keep the web-sized copies from an earlier build.
        built = sorted(os.listdir(folder))
        for lang in LANGS:
            own = [n for n in built if n.startswith(f"{lang}-") and n.endswith(".jpg")]
            own = own or [n for n in built if n.startswith("en-") and n.endswith(".jpg")]
            shots[lang] = [f"/assets/apps/{slug}/{n}" for n in own[:SHOTS_PER_APP]]
        return web_icon(f"/assets/apps/{slug}/icon.png"), shots
    names = sorted(os.listdir(app["shots"]))
    for lang in LANGS:
        own = [n for n in names if n.startswith(f"{lang}-") and n.endswith(".png")]
        if not own:  # only English screenshots (ETF Calculator) or unprefixed names
            own = [n for n in names if n.startswith("en-") and n.endswith(".png")] or [n for n in names if n.endswith(".png")]
        urls = []
        for index, name in enumerate(own[:SHOTS_PER_APP], start=1):
            target_lang = lang if name.startswith(f"{lang}-") else "en"
            target = os.path.join(folder, f"{target_lang}-{index}.jpg")
            resize(os.path.join(app["shots"], name), target, SHOT_SIZE)
            urls.append(f"/assets/apps/{slug}/{target_lang}-{index}.jpg")
        shots[lang] = urls
    return web_icon(f"/assets/apps/{slug}/icon.png"), shots


def external_icon(item):
    slug = item["slug"]
    resize(os.path.join(ICONS, f"{slug}.png"), os.path.join(ROOT, "assets", "apps", slug, "icon.png"), 256, fmt="png")
    return web_icon(f"/assets/apps/{slug}/icon.png")


def external_shot(item):
    """An app with its own website: one screenshot per language for the home page."""
    urls = {}
    for lang in LANGS:
        src = item.get("shot", "").format(lang=lang)
        target = os.path.join(ROOT, "assets", "apps", item["slug"], f"{lang}-1.jpg")
        if src and os.path.exists(src):
            resize(src, target, SHOT_SIZE)
        urls[lang] = f"/assets/apps/{item['slug']}/{lang}-1.jpg" if os.path.exists(target) else None
    return urls


# ---------------------------------------------------------------- page parts

def e(text):
    return html.escape(text, quote=True)


def picture(url, attrs):
    """An <img> with its WebP twin as <source>, when there is one (CSS treats <picture> as transparent)."""
    img = f'<img src="{url}" {attrs}>'
    if url.endswith((".jpg", ".png")) and os.path.exists(os.path.join(ROOT, url.lstrip("/")[:-4] + ".webp")):
        return f'<picture><source srcset="{url[:-4]}.webp" type="image/webp">{img}</picture>'
    return img


CAPTIONS = json.load(open(os.path.join(CONTENT, "captions.json")))  # store screenshot headlines (OCR'd once)


def store_screens(app, lang):
    """The screen names of the app's store screenshots in store order (en-02-editor.png → editor)."""
    if not os.path.isdir(app["shots"]):
        return []
    names = sorted(os.listdir(app["shots"]))
    own = [n for n in names if n.startswith(f"{lang}-") and n.endswith(".png")] or \
          [n for n in names if n.startswith("en-") and n.endswith(".png")]
    return [n[6:-4] for n in own[:SHOTS_PER_APP]]


def raw_screen(app, lang, kind, screen, width, prefix):
    """`width` is the longer side, as in resize(). A plain capture (no store caption) from the app's raw folder, web-sized: raw/<lang>-<kind>-<screen>.png,
    English when this language has none. Mac windows keep their transparent corners (PNG + WebP)."""
    raw = os.path.join(os.path.dirname(app["shots"]), "raw")
    for code in (lang, "en"):
        src = os.path.join(raw, f"{code}-{kind}-{screen}.png")
        if not os.path.exists(src):
            continue
        if kind == "mac":
            url = f"/assets/apps/{app['slug']}/{prefix}-{code}-{screen}.png"
            dst = os.path.join(ROOT, url.lstrip("/"))
            resize(src, dst, width, fmt="png")
            webp = dst[:-4] + ".webp"
            if not os.path.exists(webp) or os.path.getmtime(webp) < os.path.getmtime(dst):
                subprocess.run(["cwebp", "-quiet", "-q", "82", "-alpha_q", "90", dst, "-o", webp], check=True, capture_output=True)
            return url
        url = f"/assets/apps/{app['slug']}/{prefix}-{code}-{screen}.jpg"
        if kind == "duo":
            src = without_duo_rail(src)
        resize(src, os.path.join(ROOT, url.lstrip("/")), width)
        return url
    return None


def without_duo_rail(src):
    """The foldable iPhone shows the clock and the app's buttons in a rail at the right edge; an iPad has neither.
    Cuts the rail off (the right tenth), which also brings the picture close to an iPad's 4:3."""
    dst = os.path.join("/tmp", "jl-duo-" + re.sub(r"\W+", "-", src) + ".png")
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return dst
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", src], capture_output=True, text=True).stdout
    w, h = (int(x) for x in re.findall(r"pixel(?:Width|Height): (\d+)", out))
    webp = dst[:-4] + ".webp"
    subprocess.run(["cwebp", "-quiet", "-lossless", "-crop", "0", "0", str(round(w * 0.897)), str(h), src, "-o", webp], check=True, capture_output=True)
    subprocess.run(["dwebp", "-quiet", webp, "-o", dst], check=True, capture_output=True)
    os.remove(webp)
    return dst


def raw_names(app, kind):
    raw = os.path.join(os.path.dirname(app["shots"]), "raw")
    if not os.path.isdir(raw):
        return []
    return sorted(n[len(f"en-{kind}-"):-4] for n in os.listdir(raw) if n.startswith(f"en-{kind}-") and n.endswith(".png"))


def iphone(url, attrs, cls=""):
    """A plain app screen in a drawn iPhone (Dynamic Island and buttons in CSS)."""
    return f'<div class="iphone{" " + cls if cls else ""}">{picture(url, attrs)}<span class="side"></span></div>'


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": TOKEN_LINK.sub(r"\1", x["a"])}}
        for x in items]}


def faq_section(items, title, lang=None):
    """Answers may hold guide:/app: link tokens (translated guides); they become links when lang is given."""
    if not items:
        return ""
    def answer(text):
        html = e(text)
        return TOKEN_LINK.sub(lambda m: token_link(m, lang), html) if lang else TOKEN_LINK.sub(r"\1", html)
    entries = "".join(f'<details><summary>{e(x["q"])}</summary><p>{answer(x["a"])}</p></details>' for x in items)
    return f'<section class="faq"><h2>{e(title)}</h2><div class="faq-list">{entries}</div></section>'


def guide_path(lang, slug=""):
    return path_for(lang, UI[lang]["guides_path"]) + (f"{slug}/" if slug else "")


def guide_app(guide):
    """The app a guide belongs to: one in the App Store or an upcoming one."""
    return next(a for a in APPS + UPCOMING if a["slug"] == guide["app"])


def large_icon(app):
    """The 512 px icon when there is one (upcoming apps only have their page's 256 px icon)."""
    url = f"/assets/apps/{app['slug']}/icon-512.png"
    return url if os.path.exists(os.path.join(ROOT, url.lstrip("/"))) else app.get("icon", url)


# Also the SEO guides, which moved to ranktutor.app.
GUIDE_LINK = re.compile(r"\[([^\]]+)\]\(((?:/guides/|/[a-z]{2}/[a-z]+/|https://ranktutor\.app/(?:[a-z]{2}/)?[a-z]+/)[a-z0-9-]+/)\)")


TOKEN_LINK = re.compile(r"\[([^\]]+)\]\((guide|app):([a-z0-9-]+)\)")


def token_link(m, lang):
    label, kind, slug = m.groups()
    if kind == "app":
        return f'<a href="{path_for(lang, slug)}">{label}</a>' if any(a["slug"] == slug for a in APPS) else label
    target = next((g for g in GUIDES if g["slug"].get("en") == slug and lang in g["slug"]), None)
    return f'<a href="{guide_path(lang, target["slug"][lang])}">{label}</a>' if target else label


def guide_card(guide, lang, data):
    g = guide[lang]
    app = guide_app(guide)
    return f"""<a class="guide-card" href="{guide_path(lang, guide["slug"][lang])}" style="--accent:{app["accent"]}">
  <span class="genre"><img src="{data[app["slug"]]["icon"]}" alt="" width="22" height="22" loading="lazy">{e(short_name(data[app["slug"]]["texts"][lang]["name"]))}</span>
  <h3>{e(g["h1"])}</h3>
  <p>{e(g["description"])}</p>
  <span class="more-link">{UI[lang]["read_guide"]} →</span>
</a>"""


def path_for(lang, slug=""):
    base = "/" if lang == "en" else f"/{lang}/"
    return base + (f"{slug}/" if slug else "")


def head(lang, title, description, canonical_path, alternates, extra="", image=None, keywords=""):
    tags = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(description)}">',
    ]
    if keywords:
        tags.append(f'<meta name="keywords" content="{e(keywords)}">')
    tags += [
        f'<link rel="canonical" href="{SITE}{canonical_path}">',
        *[f'<link rel="alternate" hreflang="{code}" href="{SITE}{href}">' for code, href in alternates],
        '<meta name="theme-color" content="#0b0a16">',
        '<meta name="color-scheme" content="dark">',
        '<link rel="icon" type="image/png" href="/favicon.png">',
        '<link rel="icon" type="image/svg+xml" href="/assets/logo.svg">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="stylesheet" href="/assets/site.css">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="JL Apps">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(description)}">',
        f'<meta property="og:url" content="{SITE}{canonical_path}">',
        f'<meta property="og:locale" content="{l10n.LOCALE[lang]}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    image = image or "/icon.png"  # pages without their own picture share the JL Apps icon
    if image:
        tags.append(f'<meta property="og:image" content="{SITE}{image}">')
        if image.startswith("/assets/og/"):
            tags += ['<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">']
    return "<head>\n" + "\n".join(tags) + ("\n" + extra if extra else "") + "\n</head>"


GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
         '<path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>')


def header(lang, alternates):
    """`alternates`: [(lang, path)] of this page; languages without it link to their home page."""
    t = UI[lang]
    home = path_for(lang)
    alt = dict(alternates)
    current = ' aria-current="true"'
    items = "".join(
        f'<li><a href="{alt.get(code, path_for(code))}" hreflang="{code}" lang="{code}"'
        f'{current if code == lang else ""}>{l10n.NAMES[code]}</a></li>' for code in LANGS)
    menu = (f'<details class="lang-menu"><summary aria-label="{l10n.MENU_LABEL[lang]}: {l10n.NAMES[lang]}">{GLOBE}'
            f'<span class="lang-name">{l10n.NAMES[lang]}</span></summary><ul>{items}</ul></details>')
    return f"""<header class="topbar">
  <a class="brand" href="{home}" aria-label="JL Apps"><img src="/assets/logo.svg" alt="" width="34" height="34"><span>JL Apps</span></a>
  <nav>
    <a href="{home}#apps">{t["apps"]}</a>
    <a href="{guide_path(lang)}">{t["guides"]}</a>
    <a class="nav-contact" href="{home}#contact">{t["contact"]}</a>
    {menu}
  </nav>
</header>"""


def lang_alternates(paths):
    """hreflang list from {lang: path}, in LANGS order, plus x-default (English, else German)."""
    out = [(code, paths[code]) for code in LANGS if code in paths]
    default = paths.get("en") or paths.get("de")
    return out + ([("x-default", default)] if default else [])


FOOTER_APPS = {}  # {lang: {group: [(name, href)]}}, filled in main()


def footer(lang, privacy_path=None):
    t = UI[lang]
    year = datetime.date.today().year
    imprint = "/de/impressum/" if lang == "de" else "/imprint/"
    privacy = f'<a href="{privacy_path}">{t["privacy"]}</a>' if privacy_path else ""
    # One column per category with its apps, then the site's own links.
    cols = "".join(f'<div class="foot-col"><h3>{GROUPS[key][lang]}</h3><ul>'
                   + "".join(f'<li><a href="{href}">{e(name)}</a></li>' for name, href in FOOTER_APPS[lang][key]) + "</ul></div>"
                   for key in GROUPS if FOOTER_APPS.get(lang, {}).get(key))
    langs = "".join(f'<a href="{path_for(code)}" hreflang="{code}" lang="{code}">{l10n.NAMES[code]}</a>' for code in LANGS)
    return f"""<footer class="footer">
  <div class="foot-cols">{cols}
    <div class="foot-col"><h3>JL Apps</h3><ul><li><a href="{guide_path(lang)}">{t["guides"]}</a></li><li><a href="{path_for(lang)}#contact">{t["contact"]}</a></li><li><a href="{about_path(lang)}">{ABOUT[lang]["nav"]}</a></li><li><a href="{imprint}">{t["imprint"]}</a></li>{f"<li>{privacy}</li>" if privacy else ""}</ul></div>
  </div>
  <div class="foot-bottom">
    <div class="foot-brand"><img src="/assets/logo.svg" alt="" width="28" height="28" loading="lazy"><span>© {year} Julian Lau · <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></span></div>
    <nav class="foot-langs" aria-label="{l10n.MENU_LABEL[lang]}">{langs}</nav>
  </div>
</footer>"""


def store_url(app, lang):
    return f"https://apps.apple.com/{l10n.STORE_CC[lang]}/app/id{app['id']}"


def play_url(app, lang):
    """Google Play listing, for apps that are on Android too (`play` = package name)."""
    return f"https://play.google.com/store/apps/details?id={app['play']}&hl={lang}" if app.get("play") else None


def play_attrs(app, lang, t):
    """For links that site.js points at Google Play on Android phones."""
    return f' data-play="{play_url(app, lang)}" data-play-note="{e(t["free_play"])}"' if app.get("play") else ""


def store_badges(app, lang, t, both=True):
    """The App Store badge, and Google Play's beside it for apps on Android. With both=False (narrow spots)
    only Apple's, which site.js swaps for Google Play's on Android phones."""
    apple = f'<a class="store-badge" href="{store_url(app, lang)}" rel="noopener"'
    if not app.get("play"):
        return f'{apple}>{store_badge(lang, t["download"])}</a>'
    if both:
        return (f'{apple}>{store_badge(lang, t["download"])}</a>'
                f'<a class="store-badge play" href="{play_url(app, lang)}" rel="noopener">{play_badge(lang, t["download_play"])}</a>')
    return (f'{apple}{play_attrs(app, lang, t)} data-play-src="/assets/badges/play-{lang}.webp" '
            f'data-play-alt="{e(t["download_play"])}">{store_badge(lang, t["download"])}</a>')


def play_badge(lang, label):
    """Google's official "Get it on Google Play" badge (trimmed of its transparent margin), as tall as Apple's."""
    return f'<img src="/assets/badges/play-{lang}.webp" width="182" height="54" alt="{label}">'


def card_peek(url):
    """The top of the app's first screen in an iPhone, rising out of a band in the app's color."""
    if not url:
        return ""
    frame = iphone(url, 'alt="" loading="lazy" width="600" height="1304"')
    return f'<div class="peek" aria-hidden="true">{frame}</div>'


def app_card(app, lang, data):
    texts = data["texts"][lang]
    blurb = texts["promo"] or first_sentence(texts["description"])
    first = (store_screens(app, lang) or [None])[0]
    peek = card_peek(raw_screen(app, lang, "iphone", first, 760, "card") if first else None)
    return f"""<a class="app-card{" has-peek" if peek else ""}" href="{path_for(lang, app["slug"])}" style="--accent:{app["accent"]}">
  {peek}
  <img class="app-icon" src="{data["icon"]}" alt="{e(short_name(texts["name"]))} app icon" width="88" height="88" loading="lazy">
  <div>
    <span class="genre">{e(app["genre"][lang])}</span>
    <h3>{e(short_name(texts["name"]))}</h3>
    <p class="subtitle">{e(texts["subtitle"])}</p>
    <p class="blurb">{e(blurb)}</p>
    <span class="more-link">{UI[lang]["learn_more"]} →</span>
  </div>
</a>"""


def external_card(item, lang, icon):
    peek = ""
    if item.get("card_screen"):
        code = lang if os.path.exists(item["card_screen"].format(lang=lang)) else "en"  # English as fallback
        src = item["card_screen"].format(lang=code)
        url = f"/assets/apps/{item['slug']}/card-{code}-{os.path.basename(src)[3:-4]}.jpg"
        if os.path.exists(src):
            resize(src, os.path.join(ROOT, url.lstrip("/")), 760)
        if os.path.exists(os.path.join(ROOT, url.lstrip("/"))):
            peek = card_peek(url)
    return f"""<a class="app-card{" has-peek" if peek else ""}" href="{item["url"]}{f"{lang}/" if lang != "en" else ""}" style="--accent:{item["accent"]}">
  {peek}
  <img class="app-icon" src="{icon}" alt="{e(item["name"][lang])} app icon" width="88" height="88" loading="lazy">
  <div>
    <span class="genre">{"Craft" if lang == "en" else "Handarbeit"} · yarnspace.app ↗</span>
    <h3>{e(item["name"][lang])}</h3>
    <p class="subtitle">{e(item["subtitle"][lang])}</p>
    <p class="blurb">{e(item["blurb"][lang])}</p>
    <span class="more-link">{UI[lang]["visit_site"]} ↗</span>
  </div>
</a>"""


def upcoming_card(app, lang):
    """Card for an app that isn't in the App Store yet; links to its own page."""
    texts = app["texts"][lang]
    soon = "Coming soon" if lang == "en" else "Bald verfügbar"
    return f"""<a class="app-card" href="{path_for(lang, app["slug"])}" style="--accent:{app["accent"]}">
  <img class="app-icon" src="{app["icon"]}" alt="{e(short_name(texts["name"]))} app icon" width="88" height="88" loading="lazy">
  <div>
    <span class="genre">{e(app["genre"][lang])} · {soon}</span>
    <h3>{e(short_name(texts["name"]))}</h3>
    <p class="subtitle">{e(texts["subtitle"])}</p>
    <p class="blurb">{e(texts["promo"])}</p>
    <span class="more-link">{UI[lang]["learn_more"]} →</span>
  </div>
</a>"""


def short_name(name):
    """"Cardfox: Vocabulary Cards" → "Cardfox"; names without a colon stay."""
    for sep in (":", "：", " - ", " – "):
        if sep in name:
            return name.split(sep)[0].strip()
    return name


def first_sentence(text):
    m = re.match(r"(.+?[.!?])(\s|$)", text.strip().replace("\n", " "))
    return m.group(1) if m else text[:160]


def contact_form(lang):
    t = UI[lang]
    next_url = f"{SITE}{path_for(lang)}?sent=1#contact"
    return f"""<section class="contact" id="contact">
  <div class="contact-text">
    <h2>{t["contact_title"]}</h2>
    <p>{t["contact_text"]}</p>
    <p class="mail"><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
    <p class="sent" hidden>{t["sent"]}</p>
    <p class="send-error" hidden>{t["send_error"].format(email=CONTACT_EMAIL)}</p>
  </div>
  <form class="contact-form" action="{CONTACT_ENDPOINT}" method="POST">
    <input type="hidden" name="_next" value="{next_url}">
    <input type="hidden" name="lang" value="{lang}">
    <input type="text" name="_honey" class="honey" tabindex="-1" autocomplete="off" aria-hidden="true">
    <label>{t["email_label"]}<input type="email" name="email" required autocomplete="email"></label>
    <label>{t["message_label"]}<textarea name="message" rows="6" required maxlength="5000"></textarea></label>
    <button type="submit" class="button">{t["send"]}</button>
  </form>
</section>"""


def write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"), "index.html") if not path.endswith(".html") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # Unchanged pages keep their file date, which the sitemap reports as the last change.
    if os.path.exists(full) and open(full).read() == content:
        return
    with open(full, "w") as f:
        f.write(content)


CF_BEACON = '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "c20e4cd057364c408907c0a02df6b323"}\'></script>'

def noindex_if(flag, head_html):
    """Pages Google should not list (an app that is not in the App Store yet)."""
    return head_html.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1) if flag else head_html

def page(lang, head_html, body, accent="#8b5cf6", body_class=""):
    return f"""<!doctype html>
<html lang="{lang}">
{head_html}
<body class="{body_class}" style="--accent:{accent}">
{body}
<script src="/assets/js/site.js" defer></script>
{CF_BEACON}
</body>
</html>
"""


# ---------------------------------------------------------------- pages

# Line icons for the home page's categories (24 × 24, drawn with the text color).
GROUP_ICONS = {key: f'<svg viewBox="0 0 24 24">{paths}</svg>' for key, paths in {
    "create": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "play": '<rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="9" cy="9" r="1.3" fill="currentColor"/><circle cx="15" cy="15" r="1.3" fill="currentColor"/><circle cx="15" cy="9" r="1.3" fill="currentColor"/><circle cx="9" cy="15" r="1.3" fill="currentColor"/>',
    "money": '<path d="M4 19V5M4 19h16M8 15l4-4 3 3 5-6"/>',
    "health": '<path d="M3 9v6M21 9v6M6 6v12M18 6v12M6 12h12"/>',
    "everyday": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h1M12 12h0M15 12h1M8 16h1M12 16h0M15 16h1"/>',
}.items()}

FEATURED = ("cardfox", "code-editor", "yarnspace", "levano")


def home(lang, data, external_icons, external_shots):
    t = UI[lang]
    groups = ""
    for key, label in GROUPS.items():
        # Apps with their own website (YarnSpace) lead their group.
        cards = [external_card(item, lang, external_icons[item["slug"]]) for item in EXTERNAL if item["group"] == key]
        cards += [app_card(app, lang, data[app["slug"]]) for app in APPS if app["group"] == key]
        cards += [upcoming_card(app, lang) for app in UPCOMING if app.get("group") == key]
        groups += (f'<section class="group"><div class="group-head"><span class="group-icon" aria-hidden="true">{GROUP_ICONS[key]}</span>'
                   f'<div><h2>{label[lang]}</h2><p>{e(t["group_text"][key])}</p></div></div>'
                   f'<div class="grid">{"".join(cards)}</div></section>\n')

    # Plain app screens (no store captions) in drawn iPhones, like on yarnspace.app: YarnSpace on
    # the left, Cardfox (its home screen) big in the middle, Owlvest on the right.
    screens = [(f"{DOCS}/StoreScreenshots/raw", "yarnspace", "project"),
               (f"{DOCS}/StoreScreenshots Cardfox/raw", "cardfox", "home"),
               (f"{DOCS}/StoreScreenshots ETF Calculator/raw", "etf-calculator", "calculator")]
    numbers = (len(APPS) + len(EXTERNAL), len(guides_in(lang)), 4, 0)
    stats = "".join(f"<li><strong>{n}</strong><span>{label}</span></li>" for n, label in zip(numbers, t["stats"]))
    showcase = ""
    for folder, slug, name in screens:
        # The English capture where this language has none (the apps aren't all localized).
        code = lang if os.path.exists(os.path.join(folder, f"{lang}-iphone-{name}.png")) else "en"
        src = os.path.join(folder, f"{code}-iphone-{name}.png")
        url = f"/assets/apps/{slug}/home-{code}-{name}.jpg"
        if os.path.exists(src):
            resize(src, os.path.join(ROOT, url.lstrip("/")), 1400)
        if os.path.exists(os.path.join(ROOT, url.lstrip("/"))):
            pic = picture(url, 'alt="" width="644" height="1400"')
            showcase += f'<div class="iphone">{pic}<span class="side"></span></div>'
    share = home_og(lang, t, [os.path.join(ROOT, u.lstrip("/")) for u in re.findall(r'<img src="([^"]+)"', showcase)])

    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}{path_for(lang, app['slug'])}",
              "name": short_name(data[app["slug"]]["texts"][lang]["name"])} for i, app in enumerate(APPS)]
    ld = [
        {"@context": "https://schema.org", "@type": "Person", "name": "Julian Lau", "url": SITE + "/",
         "email": CONTACT_EMAIL, "address": {"@type": "PostalAddress", "addressCountry": "DE"}, "sameAs": SAME_AS},
        {"@context": "https://schema.org", "@type": "ItemList", "name": t["apps"], "itemListElement": items},
        # The site name Google shows in results and uses for brand searches ("JL Apps", "jlauapps").
        {"@context": "https://schema.org", "@type": "WebSite", "name": "JL Apps",
         "alternateName": ["JL Apps by Julian Lau", "jlauapps", "jlauapps.com"], "url": SITE + "/",
         "inLanguage": lang, "publisher": {"@id": SITE + "/#org"}},
        {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#org", "name": "JL Apps",
         "alternateName": "JL Apps by Julian Lau", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png",
         "email": CONTACT_EMAIL, "founder": {"@type": "Person", "name": "Julian Lau"}, "sameAs": SAME_AS},
    ]
    extra = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    alternates = lang_alternates({code: path_for(code) for code in LANGS})
    # A few apps with a direct download right below the hero, before the long category lists.
    featured = ""
    for slug in FEATURED:
        ext = next((x for x in EXTERNAL if x["slug"] == slug), None)
        if ext:  # an app with its own website (YarnSpace)
            app, name, sub, icon = ext, ext["name"][lang], ext["subtitle"][lang], external_icons[slug]
            href = f'{ext["url"]}{f"{lang}/" if lang != "en" else ""}'
        else:
            app = next(a for a in APPS if a["slug"] == slug)
            tx = data[slug]["texts"][lang]
            name, sub, icon, href = short_name(tx["name"]), tx["subtitle"], data[slug]["icon"], path_for(lang, slug)
        featured += (f'<div class="featured-app" style="--accent:{app["accent"]}">'
                     f'<a class="featured-info" href="{href}"><img src="{icon}" alt="" width="56" height="56" loading="lazy">'
                     f'<span><b>{e(name)}</b><small>{e(sub)}</small></span></a>'
                     f'<a class="featured-get" href="{store_url(app, lang)}" rel="noopener" aria-label="{e(name)}: {t["download"]}">{t["get_short"]}</a></div>')
    body = f"""{header(lang, alternates)}
<main>
  <section class="hero home-hero">
    <div class="hero-text">
      <p class="kicker">{t["hero_kicker"]}</p>
      <h1>{t["hero_title"]}</h1>
      <p class="lead">{t["hero_text"]}</p>
      <div class="actions"><a class="button" href="#apps">{t["see_apps"]}</a><a class="button ghost" href="#contact">{t["contact"]}</a></div>
      <ul class="stats">{stats}</ul>
    </div>
    <div class="showcase" aria-hidden="true">{showcase}</div>
  </section>
  <section class="featured"><h2>{t["popular"]}</h2><div class="featured-row">{featured}</div></section>
  <div id="apps" class="apps">{groups}</div>
  <section class="guides-block home-guides"><h2>{t["guides"]}</h2><div class="guide-grid">{"".join(guide_card(g, lang, data) for g in home_guides(lang))}</div>
    <p><a class="text-link" href="{guide_path(lang)}">{t["all_guides"]} →</a></p></section>
  {contact_form(lang)}
</main>
{footer(lang)}"""
    write(path_for(lang), page(lang, head(lang, t["site_title"], t["site_description"], path_for(lang), alternates,
                                          extra=extra, image=share), body, body_class="home"))


def feature_screen(app, lang, index):
    """The plain app screen (without the store caption) shown with a feature, from the app's raw
    captures; None when there's none for this feature in this language."""
    name = app.get("feature_screens", {}).get(index)
    if not name:
        return None
    for code in (lang, "en"):
        src = os.path.join(os.path.dirname(app["shots"]), "raw", f"{code}-iphone-{name}.png")
        if os.path.exists(src):
            resize(src, os.path.join(ROOT, "assets", "apps", app["slug"], f"screen-{code}-{name}.jpg"), 1520)
            return f"/assets/apps/{app['slug']}/screen-{code}-{name}.jpg"
    return None


def pack_features(features, columns=3):
    """Lays the tiles out in rows of three columns, in the store's order, without holes: a long tile
    takes two columns, and when a row would end with a free column, the longest tile in it grows
    into it (a long tile that doesn't fit any more starts the next row)."""
    rows, row = [], []
    for feature in features:
        if sum(f["span"] for f in row) + feature["span"] > columns:
            rows.append(row)
            row = []
        row.append(feature)
    if row:
        rows.append(row)
    for row in rows:
        free = columns - sum(f["span"] for f in row)
        if free:
            max(row, key=lambda f: f["weight"] / f["span"])["span"] += free
    return [f for row in rows for f in row]


def hero_screens(app, lang):
    """The plain app screens (no store caption) behind the first three store screenshots, from the
    app's raw captures (en-01-home.png → raw/en-iphone-home.png); [] when any is missing."""
    if not os.path.isdir(app["shots"]):
        return []
    names = sorted(n for n in os.listdir(app["shots"]) if n.startswith("en-") and n.endswith(".png"))[:3]
    raw = os.path.join(os.path.dirname(app["shots"]), "raw")
    urls = []
    for n in names:
        screen = n[6:-4]
        src = os.path.join(raw, f"{lang}-iphone-{screen}.png")
        if not os.path.exists(src):
            src = os.path.join(raw, f"en-iphone-{screen}.png")
        if not os.path.exists(src):
            return []
        url = f"/assets/apps/{app['slug']}/hero-{os.path.basename(src)[:2]}-{screen}.jpg"
        resize(src, os.path.join(ROOT, url.lstrip("/")), 1400)
        urls.append(url)
    return urls if len(urls) == 3 else []


def app_page(app, lang, data):
    t = UI[lang]
    d = data[app["slug"]]
    texts = d["texts"][lang]
    name = texts["name"]
    short = short_name(name)
    intro, sections = app_sections(app, lang, texts)
    plats = platforms(d["texts"]["en"]["description"], lang) + (["Android"] if app.get("play") else [])
    # Name and subtitle, like in the App Store – short enough for search results (~60 characters).
    title = f"{name} – {texts['subtitle']}"
    if len(title) > 60:
        title = name if len(name) >= 30 else f"{name} – JL Apps"
    description = texts["promo"] or first_sentence(texts["description"])
    description = description if len(description) <= 160 else description[:157].rsplit(" ", 1)[0] + "…"
    privacy = app.get("privacy", f"/{app['slug']}/privacy/")
    alternates = lang_alternates({code: path_for(code, app["slug"]) for code in LANGS})

    ld = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "name": short,
        "alternateName": [name, app["former"]] if app.get("former") else name, "description": description, "applicationCategory": app["category"],
        "operatingSystem": ", ".join({"iPhone": "iOS", "iPad": "iPadOS", "Mac": "macOS", "Apple Watch": "watchOS", "Android": "Android"}[p] for p in plats),
        "url": f"{SITE}{path_for(lang, app['slug'])}", "downloadUrl": store_url(app, lang),
        "image": f"{SITE}/assets/apps/{app['slug']}/icon-512.png", "screenshot": [f"{SITE}{u}" for u in d["shots"][lang]],
        "inLanguage": lang, "author": {**PERSON_LD, "url": f"{SITE}{about_path(lang)}"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": l10n.CURRENCY[lang]},
    }
    same = [u for u in (app.get("website"), play_url(app, "en")) if u]
    if same:
        ld["sameAs"] = same
    if rating(app, lang):
        ld["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": rating(app, lang)[0],
                                 "ratingCount": rating(app, lang)[1], "bestRating": 5, "worstRating": 1}
    faq = FAQ.get(app["slug"], {}).get(lang, [])
    extra = (f'<meta name="apple-itunes-app" content="app-id={app["id"]}">\n'
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
             + (f'\n<script type="application/ld+json">{json.dumps(faq_ld(faq), ensure_ascii=False)}</script>' if faq else ""))
    guides = [g for g in guides_in(lang) if g["app"] == app["slug"]]
    # Six at most, so the page stays about the app; the rest are one click away.
    guide_cards = "".join(guide_card(g, lang, data) for g in guides[:6])
    guides_more = (f'<p class="more-all"><a class="more-link" href="{guide_path(lang)}#{app["slug"]}">{t["all_guides"]} →</a></p>'
                   if len(guides) > 6 else "")


    # Tiles read row by row in the store's order (in columns they read top to bottom and looked
    # random; as a plain list without tiles they looked bare); tiles with many points are twice
    # as wide, so a row's tiles stay about as tall. The Pro section as an offer
    # card of its own below, its text in the store's order with the perks as a checklist (the
    # download follows right after it, in the closing card).
    features, pro_card = [], ""
    # One Pro card per app: the last Pro section with a checklist (else the last Pro section).
    # Other Pro sections (a single Pro feature such as an AI assistant) are ordinary features.
    pro_sections = [i for i, sec in enumerate(sections)
                    if sec.get("pro", re.search(r"\bPRO\b|PREMIUM|PLUS\b", sec["title"]) is not None)]
    with_list = [i for i in pro_sections if any(k == "li" for k, _ in sections[i]["blocks"])]
    pro_index = (with_list or pro_sections or [None])[-1]
    for index, section in enumerate(sections):
        is_pro = index == pro_index
        body, bullets, foot = "", [], ""
        for kind, value in section["blocks"] + [("end", "")]:
            if kind == "li":
                bullets.append(value)
                continue
            if bullets:
                body += f'<ul class="{"checks" if is_pro else ""}">' + "".join(f"<li>{e(b)}</li>" for b in bullets) + "</ul>"
                bullets = []
            if kind == "p":
                if is_pro and "<ul" in body:
                    foot += f"<p>{e(value)}</p>"
                else:
                    body += f"<p>{e(value)}</p>"
        if is_pro:
            # Compact and after the download: what Pro adds, as a checklist. The store's wording about
            # the free version's limits, plans and trial stays on the page, folded away.
            pro_head = f'<div class="pro-head"><span class="pro-badge">PRO</span><h3>{e(section["title"])}</h3></div>'
            lists = "".join(re.findall(r"<ul.*?</ul>", body, re.S))
            if lists:
                details = re.sub(r"<ul.*?</ul>", "", body, flags=re.S) + foot
                more = f'<details class="pro-more"><summary>{t["pro_details"]}</summary>{details}</details>' if details else ""
                pro_card = f'<section class="pro-offer"><article class="pro-card">{pro_head}{lists}{more}</article></section>'
            else:
                pro_card = f'<section class="pro-offer"><article class="pro-card">{pro_head}{body}{foot}</article></section>'
        else:
            # Rough height of the tile's text: characters plus a line's worth per bullet point.
            weight = sum(len(x) for x in section["text"]) + 70 * len(section["items"])
            features.append(dict(title=section["title"], body=body, weight=weight, span=2 if weight > 320 else 1,
                                 screen=feature_screen(app, lang, index)))
    # Features with an app screen first, two cards per row, the screen rising out of the card's
    # bottom edge (an even number of them, so no row is half empty); the rest as tiles below.
    # Features with an app screen as rows, the screen in an iPhone beside the text, alternating
    # sides (like the highlights on yarnspace.app); the rest as tiles below.
    showcase = [f for f in features if f["screen"]]
    showcase_cards = ""
    for f in showcase:
        frame = iphone(f["screen"], f'alt="{e(short)} – {e(f["title"].title())}" loading="lazy" width="700" height="1521"')
        showcase_cards += (f'<article class="feature feature-row"><div class="feature-text"><h3>{e(f["title"])}</h3>'
                           f'<div class="feature-body">{f["body"]}</div></div><div class="feature-device">{frame}</div></article>')
    feature_rows = "".join(
        f'<article class="feature span-{f["span"]}"><h3>{e(f["title"])}</h3><div class="feature-body">{f["body"]}</div></article>'
        for f in pack_features([f for f in features if f not in showcase]))
    intro_html = "".join(f"<p>{e(p)}</p>" for p in intro if not p.startswith("•"))
    intro_bullets = [p for p in intro if p not in intro_html]

    shots = d["shots"][lang]
    # Not the first one again: it's the big one beside the title. Plain screens in iPhones with
    # the store screenshot's headline below; the store picture itself where there's no capture.
    gallery = ""
    captions = CAPTIONS.get(app["slug"], {}).get(lang) or CAPTIONS.get(app["slug"], {}).get("en", {})
    # Only where the features don't already show the app (two or more rows with a screen), and
    # only screens that aren't on the page yet (hero iPhones, feature rows).
    shown = set(app.get("feature_screens", {}).values()) | set(store_screens(app, lang)[:3] if len(hero_screens(app, lang)) == 3 else [])
    gallery_shots = [(i, u, s) for i, (u, s) in enumerate(zip(shots, store_screens(app, lang)), start=1)
                     if i > 1 and s not in shown]
    if len([f for f in features if f["screen"]]) >= 2 or len(gallery_shots) < 2:
        gallery_shots = []
    for i, u, screen in gallery_shots:
        caption = captions.get(screen, {}).get("title", "")
        alt = f'alt="{e(name)} – {e(caption or t["screenshot"] + " " + str(i))}" loading="lazy" width="700" height="1521"'
        url = raw_screen(app, lang, "iphone", screen, 1100, "shot")
        if url:
            gallery += f'<figure class="shot">{iphone(url, alt)}{f"<figcaption>{e(caption)}</figcaption>" if caption else ""}</figure>'
        else:
            gallery += f'<figure class="shot">{picture(u, alt.replace("700", "320").replace("1521", "695"))}</figure>'
    gallery_html = (f'<section class="gallery-section at-start" aria-label="{t["screenshots"]}">'
                    '<div class="gallery-arrows"><button type="button" class="prev" aria-label="‹">‹</button>'
                    '<button type="button" class="next" aria-label="›">›</button></div>'
                    f'<div class="gallery">{gallery}</div></section>') if gallery else ""
    devices = device_stage(app, lang, plats, short, t)
    # The first three store screens as plain app screens in drawn iPhones (like the home page):
    # the first big in the middle, the next two fanned out behind it.
    screens = hero_screens(app, lang)
    if len(screens) == 3:
        frames = []
        for c, i in (("left", 1), ("middle", 0), ("right", 2)):
            alt = f'alt="{e(name)} – {t["screenshot"]} {i + 1}" width="644" height="1400"'
            frames.append(f'<div class="iphone {c}">{picture(screens[i], alt)}<span class="side"></span></div>')
        hero_shots = "".join(frames)
    else:
        hero_shots = "".join(picture(shots[i], f'class="{c}" alt="{e(name)} – {t["screenshot"]} {i + 1}" width="320" height="695"')
                             for c, i in (("left", 1), ("middle", 0), ("right", 2))) if len(shots) >= 3 else (
            picture(shots[0], f'alt="{e(name)}" width="320" height="695"') if shots else "")
    chips = "".join(f'<span class="chip">{e(p)}</span>' for p in plats) + f'<span class="chip">{t["free_short"]}</span>'
    # A few related apps (same category first), not the whole catalogue, so the page stays about this app.
    related = sorted((a for a in APPS if a["slug"] != app["slug"]), key=lambda a: a["group"] != app["group"])[:3]
    others = "".join(app_card(a, lang, data[a["slug"]]) for a in related)

    body = f"""{header(lang, alternates)}
<main>
  <section class="hero app-hero">
    <div class="hero-text">
      <div class="app-id">
        <img class="hero-icon" src="{d["icon"]}" alt="{e(short)} app icon" width="72" height="72">
        <p class="kicker">{e(app["genre"][lang])}</p>
      </div>
      <h1>{e(name)}</h1>
      <p class="lead strong">{e(texts["subtitle"])}</p>
      {intro_html}
      <div class="actions">
        {store_badges(app, lang, t)}
        {f'<a class="text-link" href="{app["website"]}{f"{lang}/" if lang in app.get("website_langs", ("de",)) else ""}">{t["visit_site"]} ↗</a>' if app.get("website") else ""}
        {stars_html(app, lang)}
      </div>
      <div class="chips" aria-label="{t["on"]}">{chips}</div>
    </div>
    <div class="phone{" fan" if len(shots) >= 3 else ""}{" devices" if len(screens) == 3 else ""}">{hero_shots}</div>
  </section>

  {gallery_html}

  {devices}

  <section class="features">
    <h2>{t["features"]}</h2>
    {f'<div class="feature-rows">{showcase_cards}</div>' if showcase_cards else ""}
    <div class="feature-grid">{feature_rows}</div>
  </section>

  <section class="cta">
    <img src="{d["icon"]}" alt="" width="72" height="72" loading="lazy">
    <h2>{e(t["get_app"].format(name=short))}</h2>
    <p>{e(texts["promo"] or texts["subtitle"])}</p>
    <div class="badges">{store_badges(app, lang, t)}</div>
    <p class="fine">{t["free"]}</p>
  </section>

  {pro_card}

  {faq_section(faq, t["faq"])}
  {f'<section class="guides-block"><h2>{e(t["guides_for"].format(name=short))}</h2><div class="guide-grid">{guide_cards}</div>{guides_more}</section>' if guide_cards else ""}

  <section class="group more"><h2>{t["more_apps"]}</h2><div class="grid">{others}</div>
    <p class="more-all"><a class="more-link" href="{path_for(lang)}#apps">{t["apps"]} →</a></p></section>
</main>
<a class="guide-bar app-bar" href="{store_url(app, lang)}" rel="noopener" aria-hidden="true" tabindex="-1"{play_attrs(app, lang, t)}>
  <img src="{d["icon"]}" alt="" width="40" height="40"><span><b>{e(short)}</b><small>{t["free_store"]}</small></span><em>{t["get_short"]}</em>
</a>
{footer(lang, privacy)}"""
    write(path_for(lang, app["slug"]),
          page(lang, noindex_if(app.get("noindex"), head(lang, title, description, path_for(lang, app["slug"]), alternates, extra=extra,
                          image=app_og(app, lang, d, screens) or (shots[0] if shots else None), keywords=texts["keywords"])),
               body, accent=app["accent"], body_class="app"))


def device_stage(app, lang, plats, short, t):
    """iPad (and Mac) beside the iPhone, for apps that run there, like the stage on yarnspace.app."""
    first = (store_screens(app, lang) or [None])[0]
    def pick(kind):
        if "iPad" not in plats and kind == "ipad" or "Mac" not in plats and kind == "mac":
            return None
        names = [n for n in raw_names(app, kind) if "paywall" not in n]
        name = "home" if "home" in names else (first if first in names else (names[0] if names else None))
        raw_dir = os.path.join(os.path.dirname(app["shots"]), "raw")
        if kind == "ipad" and name and any(os.path.exists(os.path.join(raw_dir, f"{c}-duo-{name}.png")) for c in (lang, "en")):
            # Apps whose iPad captures are portrait have a landscape capture from the foldable iPhone (about iPad Air 11" in landscape)
            raw = os.path.join(raw_dir, f"en-ipad-{name}.png")
            out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", raw], capture_output=True, text=True).stdout
            w, h = (int(x) for x in re.findall(r"pixel(?:Width|Height): (\d+)", out))
            if h > w:
                return raw_screen(app, lang, "duo", name, 1000, "ipad-duo")
        return raw_screen(app, lang, kind, name, 1000 if kind == "ipad" else 1400, kind) if name else None
    ipad, mac = pick("ipad"), pick("mac")
    phone = raw_screen(app, lang, "iphone", first, 760, "card") if first else None
    if not ipad and not mac:
        return ""
    names = [n for n, u in (("iPad", ipad), ("Mac", mac)) if u]
    devices = f" {t['and_']} ".join(names)
    parts = ""
    if mac:
        mac_w, mac_h = 1600, 1000
        pic = picture(mac, f'alt="{e(short)} on a Mac" loading="lazy" width="{mac_w}" height="{mac_h}"')
        parts += f'<div class="mac"><div class="screen"><div class="wallpaper">{pic}</div></div><div class="base"></div></div>'
    if ipad:
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(ROOT, ipad.lstrip("/"))],
                             capture_output=True, text=True).stdout
        w, h = (int(x) for x in re.findall(r"pixel(?:Width|Height): (\d+)", out))
        tall = h > w
        size = 'width="1050" height="1400"' if tall else 'width="1400" height="1050"'
        pic = picture(ipad, f'alt="{e(short)} on iPad" loading="lazy" {size}')
        parts += f'<div class="ipad{" tall" if tall else ""}">{pic}</div>'
    if phone:
        parts += iphone(phone, f'alt="{e(short)} on iPhone" loading="lazy" width="600" height="1304"')
    return (f'<section class="devices-section"><h2>{e(t["also_on"].format(devices=devices))}</h2>'
            f'<div class="device-stage{"" if mac else " no-mac"}">{parts}</div></section>')


def snap(doc, target):
    """Renders a 600 × 315 HTML document as the 1200 × 630 share image `target`, again only when it changed."""
    stamp = target + ".src"
    if os.path.exists(target) and os.path.exists(stamp) and open(stamp).read() == doc:
        return True
    if not os.path.exists(SNAP):
        return os.path.exists(target)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    base = os.path.basename(target)[:-4]
    tmp_html, tmp_png = f"/tmp/jl-og-{base}.html", f"/tmp/jl-og-{base}.png"
    with open(tmp_html, "w") as f:
        f.write(doc)
    subprocess.run([SNAP, tmp_html, "600", "315", tmp_png], check=True, capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", tmp_png, "--out", target], check=True, capture_output=True)
    os.remove(tmp_html)
    os.remove(tmp_png)
    with open(stamp, "w") as f:
        f.write(doc)
    return True


OG_STYLE = """body { margin: 0; width: 600px; height: 315px; overflow: hidden; color: #f4f2ff; font-family: -apple-system, "SF Pro Display", sans-serif;
  background: radial-gradient(420px 260px at 85% -10%, color-mix(in srgb, ACCENT 60%, transparent), transparent 70%),
              radial-gradient(300px 200px at 0% 100%, rgba(91,70,220,.25), transparent 70%), #0b0a16; }
.f { position: absolute; left: 40px; bottom: 26px; display: flex; align-items: center; gap: 8px; font-size: 14px; color: #b7b2d6; font-weight: 600; }
.f img { width: 22px; height: 22px; }
.iphone { position: absolute; width: 168px; padding: 5px; border-radius: 29px; background: #050506;
  box-shadow: 0 0 0 1px #1c1c20, 0 0 0 2px #a3a3ab, 0 0 0 3px #5a5a61, 0 24px 60px rgba(0,0,0,.6); }
.iphone img { display: block; width: 100%; border-radius: 25px; }
.iphone::after { content: ""; position: absolute; top: 10px; left: 50%; transform: translateX(-50%); width: 40px; height: 11px; background: #000; border-radius: 99px; }"""


def app_og(app, lang, d, screens):
    """Share image for an app page: icon, name and subtitle on the left, the app in an iPhone on the right."""
    if not screens:
        return None
    local = lambda u: "file://" + os.path.join(ROOT, re.sub(r"/icon\.webp$", "/icon.png", u).lstrip("/"))  # share images keep the PNG icon
    texts = d["texts"][lang]
    url = f"/assets/og/app-{lang}-{app['slug']}.jpg"
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{OG_STYLE.replace("ACCENT", app["accent"])}
.text {{ position: absolute; left: 40px; top: 40px; width: 330px; }}
.text > img {{ width: 64px; height: 64px; border-radius: 15px; box-shadow: 0 8px 20px rgba(0,0,0,.4); }}
h1 {{ margin: 16px 0 6px; font-size: 34px; line-height: 1.05; letter-spacing: -.02em; font-weight: 800; }}
p {{ margin: 0; font-size: 17px; line-height: 1.3; color: color-mix(in srgb, {app["accent"]} 35%, white); font-weight: 650; }}
.iphone {{ right: 46px; top: 30px; }}
</style></head><body>
<div class="text"><img src="{local(d["icon"])}"><h1>{e(short_name(texts["name"]))}</h1><p>{e(texts["subtitle"])}</p></div>
<div class="iphone"><img src="{local(screens[0])}"></div>
<div class="f"><img src="{local("/assets/logo.svg")}">jlauapps.com</div>
</body></html>"""
    return url if snap(doc, os.path.join(ROOT, url.lstrip("/"))) else None


def home_og(lang, t, files):
    """Share image for the home page: the headline and the three iPhones of the hero."""
    url = f"/assets/og/home-{lang}.jpg"
    phones = "".join(f'<div class="iphone p{i}"><img src="file://{f}"></div>' for i, f in enumerate(files))
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{OG_STYLE.replace("ACCENT", "#8b5cf6")}
.text {{ position: absolute; left: 40px; top: 44px; width: 250px; }}
.k {{ font-size: 13px; font-weight: 700; color: #c4b5fd; letter-spacing: .02em; }}
h1 {{ margin: 10px 0 0; font-size: 38px; line-height: 1.04; letter-spacing: -.025em; font-weight: 800; }}
.iphone {{ width: 128px; padding: 4px; border-radius: 22px; }}
.iphone img {{ border-radius: 19px; }}
.iphone::after {{ top: 8px; width: 30px; height: 9px; }}
.p0 {{ left: 316px; top: 70px; transform: rotate(-8deg); }}
.p1 {{ left: 404px; top: 34px; z-index: 2; width: 146px; }}
.p2 {{ left: 480px; top: 78px; transform: rotate(8deg); }}
</style></head><body>
<div class="text"><div class="k">{t["hero_kicker"]}</div><h1>{t["hero_title"]}</h1></div>{phones}
<div class="f"><img src="file://{os.path.join(ROOT, "assets/logo.svg")}">jlauapps.com</div>
</body></html>"""
    return url if snap(doc, os.path.join(ROOT, url.lstrip("/"))) else "/icon.png"


def store_badge(lang, label):
    """Apple's official "Download on the App Store" badge in the page's language (same artwork as yarnspace.app)."""
    code = {"de": "de-de", "es": "es-es", "fr": "fr-fr", "ja": "ja-jp"}.get(lang, "en-us")
    width = {"fr-fr": 171, "ja-jp": 147}.get(code, 162)  # Apple's badges differ in width per language
    return f'<img src="/assets/badges/badge-{code}.svg" width="{width}" height="54" alt="{label}">'


def cell(text):
    """A table cell; one wrapped in backticks is shown as code (LaTeX/Markdown syntax in the cheat sheets)."""
    if len(text) > 1 and text.startswith("`") and text.endswith("`") and text.count("`") == 2:
        return f"<code>{e(text[1:-1])}</code>"
    parts = text.split("`")
    if len(parts) > 2 and len(parts) % 2:  # inline code spans inside a cell: `\\vdots`, `\\ddots`
        return "".join(f"<code>{e(x)}</code>" if i % 2 else e(x) for i, x in enumerate(parts))
    return e(text)


def home_guides(lang, count=6):
    """The first guide of each app, in the apps' order, for the home page."""
    pool = guides_in(lang)
    firsts = [next(g for g in pool if g["app"] == app["slug"]) for app in APPS + UPCOMING if any(g["app"] == app["slug"] for g in pool)]
    return firsts[:count]


def guides_in(lang):
    """The guides that exist in this language (English and German have all of them)."""
    return [g for g in GUIDES if lang in g]


SNAP = os.path.expanduser("~/Documents/StoreScreenshots HowlNight/tools/snap")  # WKWebView → PNG, 2× scale


def guide_screen(guide, lang, app):
    """The app screen for a guide's share image: the one named in the guide's slug, else the app's first."""
    screens = list(app.get("feature_screens", {}).values())
    named = [n for n in screens if n.split("-")[0] in guide["slug"].get("en", guide["slug"][lang])] + screens
    for name in named:
        url = f"/assets/apps/{app['slug']}/screen-{lang}-{name}.jpg"
        if os.path.exists(os.path.join(ROOT, url.lstrip("/"))):
            return url
    return None


def og_image(guide, lang, data):
    """A 1200 × 630 share image: the title on the left, the app screen in a phone frame on the right
    (title only for apps without a screen). Rendered once and again only when its content changes."""
    app = guide_app(guide)
    if lang in l10n.NEW and "en" in guide:
        return og_image(guide, "en", data)
    # "Markdown Editor and Reader" is too long for the label line.
    short = re.split(r" and | und ", short_name(data[app["slug"]]["texts"][lang]["name"]))[0]
    screen = guide_screen(guide, lang, app)
    url = f"/assets/og/{lang}-{guide['slug'][lang]}.jpg"
    target = os.path.join(ROOT, url.lstrip("/"))
    if not os.path.exists(SNAP):
        return url if os.path.exists(target) else large_icon(app)
    local = lambda u: "file://" + os.path.join(ROOT, re.sub(r"/icon\.webp$", "/icon.png", u).lstrip("/"))  # share images keep the PNG icon
    accent = app["accent"]
    phone = (f'<div class="phone"><img src="{local(screen)}"></div>' if screen else "")
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; width: 600px; height: 315px; overflow: hidden; color: #f4f2ff; font-family: -apple-system, "SF Pro Display", sans-serif;
  background: radial-gradient(420px 260px at 85% -10%, color-mix(in srgb, {accent} 55%, transparent), transparent 70%),
              radial-gradient(300px 200px at 0% 100%, rgba(91,70,220,.25), transparent 70%), #0b0a16; }}
.text {{ padding: 40px 0 0 40px; width: {350 if screen else 520}px; }}
.k {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 14px; letter-spacing: .06em; text-transform: uppercase;
  color: color-mix(in srgb, {accent} 55%, white); }}
.k img {{ width: 34px; height: 34px; border-radius: 9px; }}
h1 {{ margin: 16px 0 0; font-size: {34 if screen else 40}px; line-height: 1.08; letter-spacing: -.02em; font-weight: 800; text-wrap: balance; }}
.f {{ position: absolute; left: 40px; bottom: 28px; display: flex; align-items: center; gap: 8px; font-size: 14px; color: #b7b2d6; font-weight: 600; }}
.f img {{ width: 22px; height: 22px; }}
.phone {{ position: absolute; right: 40px; top: 34px; width: 170px; padding: 6px 6px 0; border-radius: 30px 30px 0 0;
  background: linear-gradient(160deg, #3a3550, #16141f); box-shadow: 0 20px 60px rgba(0,0,0,.6); }}
.phone img {{ width: 100%; display: block; border-radius: 24px 24px 0 0; }}
</style></head><body>
<div class="text"><div class="k"><img src="{local(data[app["slug"]]["icon"])}">{e(short)} · {UI[lang]["guide_label"]}</div><h1>{e(guide[lang]["h1"])}</h1></div>
<div class="f"><img src="{local("/assets/logo.svg")}">jlauapps.com</div>{phone}
</body></html>"""
    stamp = target + ".src"
    if os.path.exists(target) and os.path.exists(stamp) and open(stamp).read() == doc:
        return url
    os.makedirs(os.path.dirname(target), exist_ok=True)
    tmp_html, tmp_png = f"/tmp/jl-og-{lang}-{guide['slug'][lang]}.html", f"/tmp/jl-og-{lang}-{guide['slug'][lang]}.png"
    with open(tmp_html, "w") as f:
        f.write(doc)
    subprocess.run([SNAP, tmp_html, "600", "315", tmp_png], check=True, capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", tmp_png, "--out", target], check=True, capture_output=True)
    os.remove(tmp_html)
    os.remove(tmp_png)
    with open(stamp, "w") as f:
        f.write(doc)
    return url


MONTHS = {
    "en": "January February March April May June July August September October November December",
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
    "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
    "nl": "januari februari maart april mei juni juli augustus september oktober november december",
    "sv": "januari februari mars april maj juni juli augusti september oktober november december",
    "da": "januar februar marts april maj juni juli august september oktober november december",
    "ru": "январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь",
}


def month_year(iso, lang):
    year, month = int(iso[:4]), int(iso[5:7])
    if lang == "ja":
        return f"{year}年{month}月"
    return f"{MONTHS[lang].split()[month - 1]} {year}"


def anchor(text):
    """An id for a heading: ASCII words where there are any, else its position (set by the caller)."""
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()).strip("-")
    return slug[:60].rstrip("-")


# Paragraphs that open with one of these labels become a highlighted box (warn = red, else purple).
CALLOUT = re.compile(r"^(Note|Hinweis|Nota|Remarque|注意|Tip|Tipp|Consejo|Astuce|ヒント|Limits|Grenzen|Límites|Limites|制限"
                     r"|(?P<warn>Safety note|Achtung|Important|Wichtig|Atención|Attention|安全のための注意|Las pegas))(\s|\u00a0)?[:：]\s*")


def paragraph(html_text):
    m = CALLOUT.match(html_text)
    if not m:
        return f"<p>{html_text}</p>"
    kind = "warn" if m.group("warn") else "note"
    return f'<p class="callout {kind}"><strong>{m.group(1)}</strong>{html_text[m.end():]}</p>'


def guide_published(guide, lang):
    """The day this language version first went live (from git history), else the English one."""
    dates = guide.get("published", {})
    return dates.get(lang) or dates.get("en") or GUIDES_PUBLISHED


def guide_modified(guide, lang):
    """The last real content change, never before the page existed."""
    return max(guide.get("modified", ""), guide_published(guide, lang))


def guide_page(guide, lang, data):
    t = UI[lang]
    g = guide[lang]
    app = guide_app(guide)
    upcoming = app in UPCOMING
    d = data[app["slug"]]
    texts = d["texts"][lang]
    short = short_name(texts["name"])
    path = guide_path(lang, guide["slug"][lang])
    alternates = lang_alternates({code: guide_path(code, guide["slug"][code]) for code in LANGS if code in guide["slug"]})

    app_url = path_for(lang, app["slug"])
    linked = False

    def text(value):
        """Escaped text; the first mention of the app in the article links to its page."""
        nonlocal linked
        out = e(value)
        if not linked:
            # "Markdown Editor and Reader" is written as "Markdown Editor" in the articles.
            words = short.split()
            # Also shorter forms ("Coste Gasolina y Consumo" is written as "Coste Gasolina").
            for mention in (short, re.split(r" and | und ", short)[0], *[" ".join(words[:n]) for n in range(len(words) - 1, 1, -1)]):
                if e(mention) in out:
                    out = out.replace(e(mention), f'<a class="app-mention" href="{app_url}">{e(mention)}</a>', 1)
                    linked = True
                    break
        # [label](/guides/<slug>/) links to another guide; translations write [label](guide:<English slug>)
        # and [label](app:<app slug>), resolved here (plain text where that guide isn't in this language).
        out = TOKEN_LINK.sub(lambda m: token_link(m, lang), out)
        return GUIDE_LINK.sub(r'<a href="\2">\1</a>', out)

    intro = "".join(f"<p>{text(p)}</p>" for p in g["intro"].split("\n\n") if p.strip())
    # Not in the store yet: the button leads to the app's own page instead.
    badge = (f'<a class="button" href="{app_url}">{t["coming_soon"]}</a>' if upcoming else
             store_badges(app, lang, t, both=False))
    # Right below the intro: the app, so readers see it before the long part.
    top_card = f"""<div class="guide-app-inline">
      <img src="{d["icon"]}" alt="{e(short)} app icon" width="56" height="56">
      <div><p class="kicker">{t["guide_app"]}</p><a class="name" href="{app_url}">{e(texts["name"])}</a><p>{e(texts["subtitle"])}</p></div>
      {badge}
    </div>"""
    # Halfway through: the app's first screen beside a short pitch (a slim strip when there's no screen).
    first = None if upcoming else (store_screens(app, lang) or [None])[0]
    screen = raw_screen(app, lang, "iphone", first, 760, "card") if first else None
    if screen:
        shot_attrs = f'alt="{e(short)}" width="350" height="760" loading="lazy"'
        middle_strip = (f'<a class="guide-feature" href="{app_url}" style="--accent:{app["accent"]}">'
                        f'<span class="gf-phone">{picture(screen, shot_attrs)}</span>'
                        f'<span class="gf-text"><img src="{d["icon"]}" alt="" width="44" height="44" loading="lazy">'
                        f'<b>{e(t["try_in"].format(name=short))}</b><small>{e(texts["subtitle"])}</small>'
                        f'<em>{t["learn_more"]} →</em></span></a>')
    else:
        middle_strip = (f'<a class="guide-strip" href="{app_url}"><img src="{d["icon"]}" alt="" width="32" height="32" loading="lazy">'
                        f'<span>{e(t["try_in"].format(name=short))}</span><b>{t["learn_more"]} →</b></a>')

    # "light_promo": the app shows only in the box after the article, the side panel and the bar,
    # not also above and halfway through it, so the guide reads as an answer, not an ad.
    light = guide.get("light_promo", False)
    if light:
        top_card = ""
    sections, ids = "", []
    for index, section in enumerate(g["sections"]):
        if index == len(g["sections"]) // 2 and not light:
            sections += middle_strip
        body = "".join(paragraph(text(p)) for p in section.get("paragraphs", []))
        if section.get("code"):
            body += f'<pre><code>{e(section["code"])}</code></pre>'
        if section.get("list"):
            body += "<ul>" + "".join(f"<li>{text(x)}</li>" for x in section["list"]) + "</ul>"
        if section.get("table"):
            table = section["table"]
            body += ('<div class="table-wrap"><table><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in table["head"])
                     + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{cell(c)}</td>" for c in row) + "</tr>" for row in table["rows"])
                     + "</tbody></table></div>")
        if section.get("figure"):
            # A real capture of the app at this step (raw store capture in this language, else English).
            fig = section["figure"]
            width = 1100 if fig["kind"] == "ipad" else 760
            url = None if upcoming else raw_screen(app, lang, fig["kind"], fig["screen"], width, f"step-{fig['kind']}")
            if url:
                size = 'width="1100" height="825"' if fig["kind"] == "ipad" else 'width="350" height="760"'
                attrs = f'alt="{e(fig["caption"])}" {size} loading="lazy"'
                body += (f'<figure class="guide-shot shot-{fig["kind"]}">{picture(url, attrs)}'
                         f'<figcaption>{e(fig["caption"])}</figcaption></figure>')
        sid = anchor(section["h2"])
        sid = sid if len(sid) >= 3 and sid not in ids else f"s{index + 1}"
        ids.append(sid)
        sections += f'<section id="{sid}"><h2>{e(section["h2"])}</h2>{body}</section>'
    # A table of contents for longer guides (jump links; Google may show them as sitelinks).
    toc = ""
    if len(g["sections"]) >= 4:
        toc = (f'<details class="toc" open><summary>{t["toc"]}</summary><ol>'
               + "".join(f'<li><a href="#{sid}">{e(sec["h2"])}</a></li>' for sid, sec in zip(ids, g["sections"]))
               + "</ol></details>")
    updated = month_year(guide_modified(guide, lang), lang)
    author = (f'<aside class="author"><img src="/assets/logo.svg" alt="" width="44" height="44" loading="lazy">'
              f'<div><p><strong><a href="{about_path(lang)}" rel="author">Julian Lau</a></strong> · {e(t["updated"].format(date=updated))}</p><p>{e(t["author_bio"])}</p>'
              f'<a class="text-link" href="{path_for(lang)}#apps">{t["all_apps"]} →</a></div></aside>')
    # Same app first, then others, four in all.
    # A guide can name its closest ones ("related": English slugs) to come first.
    pool = guides_in(lang)
    related = [x for slug in guide.get("related", []) for x in pool if x["slug"].get("en") == slug]
    related += [x for x in pool if x is not guide and x["app"] == guide["app"] and x not in related]
    related += [x for x in pool if x is not guide and x["app"] != guide["app"]][:4 - len(related)] if len(related) < 4 else []
    others = "".join(guide_card(x, lang, data) for x in related[:4])

    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["description"],
         "inLanguage": lang, "datePublished": guide_published(guide, lang), "dateModified": guide_modified(guide, lang),
         "mainEntityOfPage": f"{SITE}{path}", "image": f"{SITE}{large_icon(app)}",
         "author": {**PERSON_LD, "url": f"{SITE}{about_path(lang)}"},
         "publisher": {"@type": "Person", "name": "Julian Lau", "url": SITE + "/"},
         "about": {"@type": "SoftwareApplication", "name": short, "url": f"{SITE}{path_for(lang, app['slug'])}"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "JL Apps", "item": f"{SITE}{path_for(lang)}"},
            {"@type": "ListItem", "position": 2, "name": t["guides"], "item": f"{SITE}{guide_path(lang)}"},
            {"@type": "ListItem", "position": 3, "name": g["h1"], "item": f"{SITE}{path}"}]},
    ]
    if g.get("faq"):
        ld.append(faq_ld(g["faq"]))
    extra = ("" if upcoming else f'<meta name="apple-itunes-app" content="app-id={app["id"]}">\n') \
        + "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    bar_url, bar_note, bar_action = ((app_url, t["coming_soon"], t["learn_more"]) if upcoming
                                     else (store_url(app, lang), t["free_store"], t["get_short"]))

    body = f"""{header(lang, alternates)}
<main class="guide">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{path_for(lang)}">JL Apps</a> › <a href="{guide_path(lang)}">{t["guides"]}</a></nav>
  <div class="guide-layout">
  <article>
    <p class="kicker">{e(t["guides_for"].format(name=short))}</p>
    <h1>{e(g["h1"])}</h1>
    <p class="byline"><a href="{about_path(lang)}" rel="author">Julian Lau</a> · <time datetime="{guide_modified(guide, lang)}">{e(t["updated"].format(date=updated))}</time></p>
    <div class="guide-intro">{intro}</div>
    {top_card}
    {toc}
    {sections}
    <aside class="guide-app">
      <img src="{d["icon"]}" alt="{e(short)} app icon" width="72" height="72" loading="lazy">
      <div>
        <p class="kicker">{t["guide_app"]}</p>
        <h2><a href="{app_url}">{e(texts["name"])}</a></h2>
        <p>{e(texts["promo"] or texts["subtitle"])}</p>
        {badge}
        <a class="text-link" href="{app_url}">{t["learn_more"]} →</a>
      </div>
    </aside>
    {faq_section(g.get("faq", []), t["faq"], lang)}
    {author}
  </article>
  <aside class="guide-side" aria-label="{e(short)}">
    <img src="{d["icon"]}" alt="" width="64" height="64">
    <a class="name" href="{app_url}">{e(short)}</a>
    <p>{e(texts["subtitle"])}</p>
    {badge}
    <span class="fine">{t["free"] if upcoming else t["free_store"]}</span>
  </aside>
  </div>
  <section class="guides-block"><h2>{t["more_guides"]}</h2><div class="guide-grid">{others}</div></section>
</main>
<a class="guide-bar" href="{bar_url}"{"" if upcoming else ' rel="noopener"' + play_attrs(app, lang, t)}>
  <img src="{d["icon"]}" alt="" width="40" height="40"><span><b>{e(short)}</b><small>{bar_note}</small></span><em>{bar_action}</em>
</a>
{footer(lang)}"""
    write(path, page(lang, head(lang, g["title"], g["description"], path, alternates, extra=extra,
                                image=og_image(guide, lang, data)),
                     body, accent=app["accent"], body_class="guide-page"))


def guides_index(lang, data):
    t = UI[lang]
    path = guide_path(lang)
    alternates = lang_alternates({code: guide_path(code) for code in LANGS})
    groups, chips = "", ""
    for app in APPS + UPCOMING:
        own = [g for g in guides_in(lang) if g["app"] == app["slug"]]
        if own:
            name = short_name(data[app["slug"]]["texts"][lang]["name"])
            chips += (f'<a class="guide-chip" href="#{app["slug"]}" style="--accent:{app["accent"]}">'
                      f'<img src="{data[app["slug"]]["icon"]}" alt="" width="22" height="22">{e(name)}<span>{len(own)}</span></a>')
            groups += (f'<section class="guides-block" id="{app["slug"]}" style="--accent:{app["accent"]}"><h2>{e(t["guides_for"].format(name=name))}</h2>'
                       f'<div class="guide-grid">{"".join(guide_card(g, lang, data) for g in own)}</div></section>')
    body = f"""{header(lang, alternates)}
<main>
  <section class="legal guides-head"><h1>{t["guides"]}</h1><p class="lead">{t["guides_text"]}</p></section>
  <div class="guide-search" hidden><input type="search" placeholder="{t["search_guides"]}" aria-label="{t["search_guides"]}" autocomplete="off"></div>
  <nav class="guide-chips" aria-label="{t["apps"]}">{chips}</nav>
  {groups}
  <p class="guide-none" hidden>{t["no_guides"]}</p>
</main>
{footer(lang)}"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": t["guides"], "description": t["guides_description"],
           "url": f"{SITE}{path}", "inLanguage": lang,
           "hasPart": [{"@type": "Article", "headline": g[lang]["h1"], "url": f"{SITE}{guide_path(lang, g['slug'][lang])}"} for g in guides_in(lang)]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "JL Apps", "item": f"{SITE}{path_for(lang)}"},
              {"@type": "ListItem", "position": 2, "name": t["guides"], "item": f"{SITE}{path}"}]}]
    extra = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    write(path, page(lang, head(lang, t["guides_title"], t["guides_description"], path, alternates, extra=extra), body, body_class="guides-index"))


IMPRINT = {
    "en": dict(
        title="Imprint – JL Apps by Julian Lau, Bonn",
        description="Imprint of jlauapps.com: Julian Lau, Bonn, Germany. Contact, responsibility for the content, liability, copyright and the privacy policies of the apps.",
        info="Information according to § 5 DDG (German law)", country="Germany", email="Email",
        sections=[
            ("Consumer dispute resolution", "I am neither willing nor obliged to take part in dispute resolution proceedings before a consumer arbitration board."),
            ("Responsible for the content", "Responsible for the content of this website according to § 18 (2) MStV: Julian Lau, address as above."),
            ("About JL Apps", "JL Apps is the name under which I, Julian Lau, develop and publish apps for iPhone, iPad and Mac: party games, a vocabulary trainer, code, Python, LaTeX and Markdown editors, SEO, finance and App Store tools. I write the apps, this website and its guides myself. Questions, feedback and bug reports are welcome by email or through the contact form on the home page."),
            ("Privacy", "Every app has its own privacy policy, linked on its page and in the App Store. It explains what data the app processes, for example when it shows ads through Google AdMob or syncs through iCloud. This website sets no cookies. To count visits it uses Cloudflare Web Analytics, which works without cookies and without storing IP addresses; it only records anonymous figures such as page views, referrers and countries. Messages from the contact form go through a Cloudflare Worker and are delivered by email through Resend; they are not stored."),
            ("Liability for content", "The content of this website was written with great care. I cannot, however, guarantee that it is correct, complete and up to date. The guides explain topics such as taxes or SEO in general terms and are no substitute for individual advice. As a service provider I am responsible for my own content on these pages under the general laws."),
            ("Liability for links", "This website links to external websites, such as the App Store, whose content I have no control over. The respective provider or operator is always responsible for the content of linked pages. If I become aware of any legal violations, I will remove such links immediately."),
            ("Copyright", "The texts, images, screenshots and graphics on this website are subject to German copyright law. Copying, editing or distributing them beyond the limits of copyright law requires written permission. Apple, iPhone, iPad, Mac and App Store are trademarks of Apple Inc.; Google is a trademark of Google LLC."),
        ]),
    "de": dict(
        title="Impressum – JL Apps von Julian Lau, Bonn",
        description="Impressum von jlauapps.com: Julian Lau, Bonn. Kontakt, Verantwortlicher für den Inhalt, Haftung, Urheberrecht und die Datenschutzerklärungen der Apps.",
        info="Angaben gemäß § 5 DDG", country="Deutschland", email="E-Mail",
        sections=[
            ("Verbraucherstreitbeilegung", "Ich bin nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen."),
            ("Verantwortlich für den Inhalt", "Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV: Julian Lau, Anschrift wie oben."),
            ("Über JL Apps", "Unter dem Namen JL Apps entwickle und veröffentliche ich, Julian Lau, Apps für iPhone, iPad und Mac: Partyspiele, einen Vokabeltrainer, Editoren für Code, Python, LaTeX und Markdown sowie Werkzeuge für SEO, Finanzen und den App Store. Die Apps, diese Website und die Ratgeber schreibe ich selbst. Fragen, Feedback und Fehlermeldungen sind per E-Mail oder über das Kontaktformular auf der Startseite jederzeit willkommen."),
            ("Datenschutz", "Jede App hat eine eigene Datenschutzerklärung, verlinkt auf ihrer Seite und im App Store. Dort steht, welche Daten die App verarbeitet, etwa wenn sie Werbung über Google AdMob zeigt oder über iCloud synchronisiert. Diese Website setzt keine Cookies. Um Besuche zu zählen, nutzt sie Cloudflare Web Analytics. Das funktioniert ohne Cookies und ohne Speicherung von IP-Adressen; erfasst werden nur anonyme Zahlen wie Seitenaufrufe, Herkunftsseiten und Länder. Nachrichten aus dem Kontaktformular laufen über einen Cloudflare Worker und werden über Resend per E-Mail zugestellt; sie werden nicht gespeichert."),
            ("Haftung für Inhalte", "Die Inhalte dieser Website wurden mit größter Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität kann ich jedoch keine Gewähr übernehmen. Die Ratgeber erklären Themen wie Steuern oder SEO allgemein und ersetzen keine individuelle Beratung. Als Diensteanbieter bin ich für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich."),
            ("Haftung für Links", "Diese Website enthält Links zu externen Websites, etwa zum App Store, auf deren Inhalte ich keinen Einfluss habe. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber verantwortlich. Werden mir Rechtsverletzungen bekannt, entferne ich solche Links umgehend."),
            ("Urheberrecht", "Die Texte, Bilder, Screenshots und Grafiken auf dieser Website unterliegen dem deutschen Urheberrecht. Vervielfältigung, Bearbeitung und Verbreitung außerhalb der Grenzen des Urheberrechts bedürfen der schriftlichen Zustimmung. Apple, iPhone, iPad, Mac und App Store sind Marken der Apple Inc., Google ist eine Marke der Google LLC."),
        ]),
}



# "About me": the person behind the apps and the guides (the author link of every guide points here).
ABOUT_SLUG = {"en": "about", "de": "ueber-mich", "es": "sobre-mi", "fr": "a-propos", "ja": "about"}
PLAY_DEVELOPER_URL = "https://play.google.com/store/apps/dev?id=7241866750836063639"
PLAY_DOWNLOADS = 135000  # sum of the lower bounds Google Play shows per app (checked 2026-12-16)
ABOUT = {
    "en": dict(
        title="About Julian Lau – independent app developer from Bonn",
        description="Julian Lau builds apps for iPhone, iPad, Mac and Android since 2020. Who he is, how the apps and guides are made, and how to reach him.",
        nav="About me", kicker="Independent app developer · Bonn, Germany",
        intro="Hi, I’m Julian. Since 2020 I’ve been building small, focused apps that do one job well: editors for code, Python, LaTeX and plain text, calculators for money and everyday life, and games for groups. I develop every app myself, with no company behind it.",
        stats=("apps", "first app", "downloads on Google Play", "accounts needed"),
        build_h="What I build", build_p="Most of my apps work offline, and none of them asks you to create an account. They run on iPhone, iPad and Mac, and several are on Android too.",
        guides_h="How the guides are made",
        guides=["Each guide is about a real problem that people solve with one of my apps.",
                "It is checked against the apps themselves and against official sources, such as tax authorities, PayPal’s fee pages or Apple’s documentation.",
                "Every guide shows when it was last updated.",
                "Found a mistake? Write to me and I’ll correct it."],
        elsewhere="Find me elsewhere", contact_h="Get in touch",
        contact="Questions about an app, an idea or a mistake in a guide: I read every message myself.",
        mail="Send an email", form="Contact form",
    ),
    "de": dict(
        title="Über Julian Lau – unabhängiger App-Entwickler aus Bonn",
        description="Julian Lau entwickelt seit 2020 Apps für iPhone, iPad, Mac und Android. Wer er ist, wie Apps und Ratgeber entstehen und wie du ihn erreichst.",
        nav="Über mich", kicker="Unabhängiger App-Entwickler · Bonn",
        intro="Hi, ich bin Julian. Seit 2020 baue ich kleine, fokussierte Apps, die eine Aufgabe gut erledigen: Editoren für Code, Python, LaTeX und reinen Text, Rechner rund ums Geld und den Alltag sowie Spiele für Gruppen. Jede App entwickle ich selbst, ohne Firma dahinter.",
        stats=("Apps", "erste App", "Downloads bei Google Play", "Konten nötig"),
        build_h="Was ich baue", build_p="Die meisten meiner Apps funktionieren offline, und keine verlangt ein Konto. Sie laufen auf iPhone, iPad und Mac, mehrere auch auf Android.",
        guides_h="Wie die Ratgeber entstehen",
        guides=["Jeder Ratgeber behandelt ein echtes Problem, das Leute mit einer meiner Apps lösen.",
                "Er wird an den Apps selbst und an offiziellen Quellen geprüft, etwa an Angaben von Steuerbehörden, den Gebührenseiten von PayPal oder der Dokumentation von Apple.",
                "Bei jedem Ratgeber steht, wann er zuletzt aktualisiert wurde.",
                "Fehler entdeckt? Schreib mir, dann korrigiere ich ihn."],
        elsewhere="Hier findest du mich außerdem", contact_h="Schreib mir",
        contact="Fragen zu einer App, eine Idee oder ein Fehler in einem Ratgeber: Ich lese jede Nachricht selbst.",
        mail="E-Mail schreiben", form="Kontaktformular",
    ),
    "es": dict(
        title="Sobre Julian Lau – desarrollador de apps independiente de Bonn",
        description="Julian Lau crea apps para iPhone, iPad, Mac y Android desde 2020. Quién es, cómo se hacen las apps y las guías, y cómo contactar con él.",
        nav="Sobre mí", kicker="Desarrollador de apps independiente · Bonn (Alemania)",
        intro="Hola, soy Julian. Desde 2020 creo apps pequeñas y centradas que hacen bien una tarea: editores de código, Python, LaTeX y texto plano, calculadoras para el dinero y el día a día, y juegos para grupos. Desarrollo cada app yo mismo, sin ninguna empresa detrás.",
        stats=("apps", "primera app", "descargas en Google Play", "cuentas necesarias"),
        build_h="Qué hago", build_p="La mayoría de mis apps funciona sin conexión y ninguna te pide crear una cuenta. Funcionan en iPhone, iPad y Mac, y varias también en Android.",
        guides_h="Cómo se hacen las guías",
        guides=["Cada guía trata un problema real que la gente resuelve con una de mis apps.",
                "Se comprueba con las propias apps y con fuentes oficiales, como las autoridades fiscales, las páginas de comisiones de PayPal o la documentación de Apple.",
                "Cada guía indica cuándo se actualizó por última vez.",
                "¿Has visto un error? Escríbeme y lo corrijo."],
        elsewhere="Dónde más encontrarme", contact_h="Escríbeme",
        contact="Preguntas sobre una app, una idea o un error en una guía: leo cada mensaje yo mismo.",
        mail="Enviar un correo", form="Formulario de contacto",
    ),
    "fr": dict(
        title="À propos de Julian Lau – développeur d’apps indépendant à Bonn",
        description="Julian Lau crée des apps pour iPhone, iPad, Mac et Android depuis 2020. Qui il est, comment naissent les apps et les guides, et comment le joindre.",
        nav="À propos", kicker="Développeur d’apps indépendant · Bonn, Allemagne",
        intro="Bonjour, je suis Julian. Depuis 2020, je crée des apps simples et ciblées qui font bien une chose : des éditeurs pour le code, Python, LaTeX et le texte brut, des calculatrices pour l’argent et le quotidien, et des jeux de groupe. Je développe chaque app moi-même, sans entreprise derrière.",
        stats=("apps", "première app", "téléchargements sur Google Play", "compte requis"),
        build_h="Ce que je crée", build_p="La plupart de mes apps fonctionnent hors ligne et aucune ne vous demande de créer un compte. Elles tournent sur iPhone, iPad et Mac, et plusieurs aussi sur Android.",
        guides_h="Comment les guides sont faits",
        guides=["Chaque guide traite d’un vrai problème que l’on résout avec l’une de mes apps.",
                "Il est vérifié sur les apps elles-mêmes et auprès de sources officielles, comme les administrations fiscales, les pages de frais de PayPal ou la documentation d’Apple.",
                "Chaque guide indique la date de sa dernière mise à jour.",
                "Une erreur ? Écrivez-moi et je la corrige."],
        elsewhere="Où me trouver ailleurs", contact_h="Écrivez-moi",
        contact="Une question sur une app, une idée ou une erreur dans un guide : je lis chaque message moi-même.",
        mail="Envoyer un e-mail", form="Formulaire de contact",
    ),
    "ja": dict(
        title="Julian Lauについて｜ドイツ・ボンの個人アプリ開発者",
        description="Julian Lauは2020年からiPhone、iPad、Mac、Android向けのアプリを開発しています。プロフィール、アプリとガイドの作り方、連絡先。",
        nav="運営者について", kicker="個人アプリ開発者・ドイツ ボン",
        intro="こんにちは、Julianです。2020年から、ひとつの仕事をきちんとこなす小さなアプリを作っています。コード、Python、LaTeX、テキストのエディタ、お金や日常のための計算アプリ、グループで遊ぶゲーム。どのアプリも、会社ではなく私個人が開発しています。",
        stats=("アプリ", "最初のアプリ", "Google Playのダウンロード", "必要なアカウント"),
        build_h="作っているもの", build_p="ほとんどのアプリはオフラインで動き、アカウント登録を求めるものはありません。iPhone、iPad、Macで使え、いくつかはAndroidにも対応しています。",
        guides_h="ガイドの作り方",
        guides=["どのガイドも、私のアプリで解決できる実際の困りごとを扱っています。",
                "アプリそのものと、税務当局、PayPalの手数料ページ、Appleのドキュメントなどの公式情報で確認しています。",
                "各ガイドには最終更新日を載せています。",
                "間違いを見つけたら、ご連絡ください。修正します。"],
        elsewhere="ほかの場所", contact_h="お問い合わせ",
        contact="アプリへの質問、アイデア、ガイドの間違いなど、メッセージはすべて私が読んでいます。",
        mail="メールを送る", form="お問い合わせフォーム",
    ),
}
ABOUT_LINKS = [("App Store", lambda lang: DEVELOPER_URL), ("Google Play", lambda lang: PLAY_DEVELOPER_URL),
               ("GitHub", lambda lang: "https://github.com/Julianlau1998"),
               ("YarnSpace", lambda lang: "https://yarnspace.app/" + ("" if lang == "en" else f"{lang}/")),
               ("RankTutor", lambda lang: "https://ranktutor.app/" + ("" if lang == "en" else f"{lang}/"))]
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def about_path(lang):
    return path_for(lang, ABOUT_SLUG[lang])


def about(lang, data):
    t = UI[lang]
    a = ABOUT[lang]
    path = about_path(lang)
    alternates = lang_alternates({code: about_path(code) for code in LANGS})
    sep = {"de": ".", "es": ".", "fr": " "}.get(lang, ",")
    numbers = (len(APPS) + len(EXTERNAL), 2020, f"{PLAY_DOWNLOADS:,}".replace(",", sep) + "+", 0)
    stats = "".join(f"<li><strong>{n}</strong><span>{e(label)}</span></li>" for n, label in zip(numbers, a["stats"]))
    icons = "".join(f'<a href="{path_for(lang, app["slug"])}" title="{e(short_name(data[app["slug"]]["texts"][lang]["name"]))}">'
                    f'<img src="{data[app["slug"]]["icon"]}" alt="{e(short_name(data[app["slug"]]["texts"][lang]["name"]))}" width="64" height="64" loading="lazy"></a>'
                    for app in APPS)
    checks = "".join(f"<li>{CHECK}<span>{e(x)}</span></li>" for x in a["guides"])
    links = "".join(f'<a class="chip-link" href="{url(lang)}" rel="me noopener">{e(name)} ↗</a>' for name, url in ABOUT_LINKS)
    imprint = "/de/impressum/" if lang == "de" else "/imprint/"
    body = f"""{header(lang, alternates)}
<main class="about">
  <section class="about-hero">
    <div class="about-avatar"><img src="/assets/logo.svg" alt="" width="72" height="72"></div>
    <p class="kicker">{e(a["kicker"])}</p>
    <h1>Julian Lau</h1>
    <p class="lead">{e(a["intro"])}</p>
    <ul class="stats">{stats}</ul>
    <div class="actions"><a class="button" href="{path_for(lang)}#apps">{t["all_apps"]}</a><a class="button ghost" href="#contact">{e(a["contact_h"])}</a></div>
  </section>
  <section class="about-block">
    <h2>{e(a["build_h"])}</h2>
    <p>{e(a["build_p"])}</p>
    <div class="about-icons">{icons}</div>
  </section>
  <section class="about-grid">
    <div class="about-card">
      <h2>{e(a["guides_h"])}</h2>
      <ul class="checks">{checks}</ul>
      <a class="text-link" href="{guide_path(lang)}">{t["guides"]} →</a>
    </div>
    <div class="about-card">
      <h2>{e(a["elsewhere"])}</h2>
      <div class="chip-links">{links}</div>
    </div>
  </section>
  <section class="about-card about-contact" id="contact">
    <h2>{e(a["contact_h"])}</h2>
    <p>{e(a["contact"])}</p>
    <div class="actions"><a class="button" href="mailto:{CONTACT_EMAIL}">{e(a["mail"])}</a><a class="button ghost" href="{path_for(lang)}#contact">{e(a["form"])}</a></div>
    <p class="fine">{CONTACT_EMAIL} · <a href="{imprint}">{t["imprint"]}</a></p>
  </section>
</main>
{footer(lang)}"""
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "name": a["title"], "url": f"{SITE}{path}", "inLanguage": lang,
          "mainEntity": PERSON_LD}
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    write(path, page(lang, head(lang, a["title"], a["description"], path, alternates, extra=extra), body, body_class="about-page"))


PERSON_LD = {"@type": "Person", "name": "Julian Lau", "url": f"{SITE}/about/", "jobTitle": "App developer",
             "address": {"@type": "PostalAddress", "addressLocality": "Bonn", "addressCountry": "DE"},
             "sameAs": SAME_AS + [PLAY_DEVELOPER_URL]}


def imprint(lang):
    t = UI[lang]
    i = IMPRINT[lang]
    title = "Imprint" if lang == "en" else "Impressum"
    path = "/imprint/" if lang == "en" else "/de/impressum/"
    other = "/de/impressum/" if lang == "en" else "/imprint/"
    sections = "\n".join(f"  <h2>{e(h)}</h2>\n  <p>{e(p)}</p>" for h, p in i["sections"])
    body = f"""{header(lang, [("en", "/imprint/"), ("de", "/de/impressum/")])}
<main class="legal">
  <h1>{title}</h1>
  <h2>{i["info"]}</h2>
  <p>Julian Lau<br>Weidengarten 1<br>53129 Bonn<br>{i["country"]}</p>
  <h2>{t["contact"]}</h2>
  <p>{i["email"]}: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
{sections}
</main>
{footer(lang)}"""
    alternates = [("en", "/imprint/"), ("de", "/de/impressum/"), ("x-default", "/imprint/")]
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "name": i["title"], "url": f"{SITE}{path}", "inLanguage": lang,
          "about": {"@type": "Person", "name": "Julian Lau", "url": SITE + "/", "email": CONTACT_EMAIL, "sameAs": SAME_AS,
                    "address": {"@type": "PostalAddress", "streetAddress": "Weidengarten 1", "postalCode": "53129",
                                "addressLocality": "Bonn", "addressCountry": "DE"}}}
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    write(path, page(lang, head(lang, i["title"], i["description"], path, alternates, extra=extra), body, body_class="legal-page"))


def not_found(data):
    t = UI["en"]
    cards = "".join(app_card(app, "en", data[app["slug"]]) for app in APPS)
    body = f"""{header("en", [])}
<main>
  <section class="legal"><h1>{t["not_found_title"]}</h1><p>{t["not_found_text"]}</p>
  <p><a class="button" href="/">{t["back_home"]}</a></p></section>
  <section class="group"><div class="grid">{cards}</div></section>
</main>
{footer("en")}"""
    with open(os.path.join(ROOT, "404.html"), "w") as f:
        f.write(page("en", head("en", f"{t['not_found_title']} – JL Apps", t["not_found_text"], "/404.html", []).replace(
            '<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"'), body))


def sitemap():
    today = datetime.date.today().isoformat()
    urls = [path_for(lang) for lang in LANGS] + ["/imprint/", "/de/impressum/"] + [guide_path(lang) for lang in LANGS] + [about_path(lang) for lang in LANGS]
    guide_dates = {}  # guides report their own content date, not the file date a template change bumps
    for guide in GUIDES:
        paths = {lang: guide_path(lang, guide["slug"][lang]) for lang in LANGS if lang in guide["slug"]}
        urls += paths.values()
        guide_dates.update({p: guide_modified(guide, lang) for lang, p in paths.items()})
    for app in APPS:
        if not app.get("noindex"):
            urls += [path_for(lang, app["slug"]) for lang in LANGS]
        if os.path.exists(os.path.join(ROOT, app["slug"], "privacy", "index.html")):
            urls.append(f"/{app['slug']}/privacy/")
    for app in UPCOMING:  # their hand-written pages
        for p in (path_for("en", app["slug"]), path_for("de", app["slug"]), f"/{app['slug']}/privacy/"):
            if os.path.exists(os.path.join(ROOT, p.strip("/"), "index.html")):
                urls.append(p)
    for extra in ("code-editor", "python-editor", "markdown-editor", "latex-editor", "txt-editor", "netora"):
        p = f"/{extra}/privacy/"
        if p not in urls and os.path.exists(os.path.join(ROOT, extra, "privacy", "index.html")):
            urls.append(p)
    def lastmod(url):
        if url in guide_dates:
            return guide_dates[url]
        page_file = os.path.join(ROOT, url.strip("/"), "index.html")
        if not os.path.exists(page_file):
            return today
        return datetime.date.fromtimestamp(os.path.getmtime(page_file)).isoformat()
    entries = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{lastmod(u)}</lastmod></url>\n" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        bots = "".join(f"User-agent: {bot}\nAllow: /\nDisallow: /_tools/\n\n" for bot in AI_BOTS)
        f.write(f"# AI assistants and search crawlers are welcome. Summary for them: {SITE}/llms.txt\n\n"
                f"{bots}User-agent: *\nAllow: /\nDisallow: /_tools/\n\nSitemap: {SITE}/sitemap.xml\n")


AI_BOTS = ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot")


def llms_txt(data):
    """/llms.txt: a plain map of the site for AI assistants (llmstxt.org format)."""
    out = ["# JL Apps", "",
           "> Independent iPhone, iPad and Mac apps by Julian Lau (Bonn, Germany), plus free how-to guides "
           "in English, German and more languages. Every app is free to download; some features need an optional Pro upgrade.", "",
           "Each app page lists features, platforms and a FAQ. German versions live under /de/.", ""]
    for key, names in GROUPS.items():
        apps = [a for a in APPS if a["group"] == key]
        if not apps:
            continue
        out.append(f"## {names['en']}")
        out.append("")
        for app in apps:
            t = data[app["slug"]]["texts"]["en"]
            line = f"- [{short_name(t['name'])}]({SITE}{path_for('en', app['slug'])}): {t['subtitle']}."
            line += f" App Store: https://apps.apple.com/app/id{app['id']}"
            if app.get("play"):
                line += f" Google Play: https://play.google.com/store/apps/details?id={app['play']}"
            out.append(line)
        out.append("")
    out += ["## Guides", ""]
    for guide in guides_in("en"):
        g = guide["en"]
        out.append(f"- [{g['title']}]({SITE}{guide_path('en', guide['slug']['en'])}): {g['description']}")
    out += ["", "## Optional", "",
            f"- [Guides in German]({SITE}{guide_path('de')})",
            *[f"- [{l10n.NAMES[lang]}]({SITE}{path_for(lang)})" for lang in LANGS if lang not in ("en", "de")],
            f"- [Sitemap]({SITE}/sitemap.xml)", ""]
    with open(os.path.join(ROOT, "llms.txt"), "w") as f:
        f.write("\n".join(out))


RATINGS_FILE = os.path.join(ROOT, "_tools", "content", "ratings.json")
RATINGS = {}


def load_ratings():
    """App Store ratings per storefront ({cc: {id: [average, count]}}), fresh from Apple's lookup API
    when it answers, else from the last build's copy. curl, because Python's SSL setup here fails."""
    global RATINGS
    try:
        RATINGS = json.load(open(RATINGS_FILE))
    except (OSError, ValueError):
        RATINGS = {}
    ids = ",".join(str(a["id"]) for a in APPS)
    for cc in sorted({l10n.STORE_CC[lang] for lang in LANGS}):
        try:
            out = subprocess.run(["curl", "-s", "--max-time", "15", f"https://itunes.apple.com/lookup?id={ids}&country={cc}"],
                                 capture_output=True, text=True, check=True).stdout
            RATINGS[cc] = {str(r["trackId"]): [round(r.get("averageUserRating", 0), 2), r.get("userRatingCount", 0)]
                           for r in json.loads(out)["results"]}
        except (subprocess.CalledProcessError, ValueError, KeyError):
            pass
    with open(RATINGS_FILE, "w") as f:
        json.dump(RATINGS, f, indent=1, sort_keys=True)


def rating(app, lang):
    """(average, count) in this language's storefront, only when it's 4 stars or more."""
    average, count = RATINGS.get(l10n.STORE_CC[lang], {}).get(str(app.get("id")), [0, 0])
    return (average, count) if count and average >= 4 else None


def stars_html(app, lang):
    r = rating(app, lang)
    if not r:
        return ""
    value = f"{r[0]:.1f}".replace(".", "," if lang in ("de", "es", "fr", "nl", "sv", "da", "ru") else ".")
    label = UI[lang]["rating"].format(value=value)
    return (f'<p class="stars" aria-label="{e(label)}"><span aria-hidden="true" style="--r:{r[0]}">★★★★★</span>'
            f'<b>{value}</b> <small>{UI[lang]["in_store"]}</small></p>')


PRIVACY_START, PRIVACY_END = "<!-- privacy:start -->", "<!-- privacy:end -->"


def restyle_privacy():
    """The hand-written privacy pages keep their text and addresses (App Store Connect and the apps link
    to them) but get the site's stylesheet, top bar and footer. Safe to run again: the text between the
    markers is what's kept."""
    for folder in sorted(os.listdir(ROOT)):
        path = os.path.join(ROOT, folder, "privacy", "index.html")
        if not os.path.isfile(path):
            continue
        doc = open(path).read()
        head_end, body_start = doc.index("</head>"), doc.index("<body")
        body = doc[doc.index(">", body_start) + 1:doc.rindex("</body>")]
        if PRIVACY_START in body:
            body = body[body.index(PRIVACY_START) + len(PRIVACY_START):body.index(PRIVACY_END)]
        # The old "JL Apps · Deutsch · English" line becomes a pair of language pills.
        body = re.sub(r'<nav><a href="/">JL Apps</a>(.*?)</nav>',
                      lambda m: '<nav class="privacy-langs">' + m.group(1).replace(" · ", "") + "</nav>", body, count=1)
        head = re.sub(r"<style>.*?</style>\s*", "", doc[:head_end], flags=re.S)
        if "/assets/site.css" not in head:
            head += '<link rel="stylesheet" href="/assets/site.css">\n<script src="/assets/js/site.js" defer></script>\n'
            head += CF_BEACON + '\n'
        new = (f'{head}</head>\n<body class="privacy-page" style="--accent:#8b5cf6">\n{header("de", [])}\n'
               f'<main class="legal privacy">{PRIVACY_START}{body}{PRIVACY_END}</main>\n{footer("de")}\n</body>\n</html>\n')
        if new != doc:
            with open(path, "w") as f:
                f.write(new)


def main():
    load_ratings()
    data = {}
    all_texts = load_languages()
    for app in APPS:
        texts = all_texts[app["slug"]]
        missing = [lang for lang in LANGS if lang not in texts or not texts[lang]["name"]]
        if missing:
            raise SystemExit(f"{app['slug']}: no texts for {missing}")
        icon, shots = app_images(app)
        data[app["slug"]] = dict(texts=texts, icon=icon, shots=shots)
    for app in UPCOMING:
        data[app["slug"]] = dict(texts=app["texts"], icon=app["icon"], shots={lang: [] for lang in LANGS})
    external_icons = {item["slug"]: external_icon(item) for item in EXTERNAL}
    for lang in LANGS:
        FOOTER_APPS[lang] = {key: [(item["name"][lang], f'{item["url"]}{f"{lang}/" if lang != "en" else ""}') for item in EXTERNAL if item["group"] == key]
                             + [(short_name(data[a["slug"]]["texts"][lang]["name"]), path_for(lang, a["slug"])) for a in APPS if a["group"] == key]
                             for key in GROUPS}
    external_shots = {item["slug"]: external_shot(item) for item in EXTERNAL}
    for lang in LANGS:
        home(lang, data, external_icons, external_shots)
        for app in APPS:
            app_page(app, lang, data)
        if lang in ("en", "de"):
            imprint(lang)
        about(lang, data)
        guides_index(lang, data)
        for guide in guides_in(lang):
            guide_page(guide, lang, data)
    not_found(data)
    restyle_privacy()
    sitemap()
    llms_txt(data)
    print("built", len(LANGS), "languages:", ", ".join(LANGS), "/", sum(len(APPS) + 2 + len(guides_in(lang)) for lang in LANGS) + 2, "pages")


if __name__ == "__main__":
    main()
