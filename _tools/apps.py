"""The apps shown on jlauapps.com: App Store data, colors, screenshots and where their texts live.

Texts come from the "App Store Texte.md" files in ~/Documents/StoreScreenshots <App>, so the website
says the same as the App Store. Apps without such a file carry their texts here.
"""
import os

DOCS = os.path.expanduser("~/Documents")

# Order on the home page (within each group); `group` decides the section, GROUPS their order. `feature_screens` pairs a feature (its index
# in the store description) with a plain app screen from the app's raw/ captures ("<lang>-iphone-<name>.png").
APPS = [
    dict(slug="code-editor", id=6448794019, accent="#fb6b3c", group="create",
         texts=f"{DOCS}/StoreScreenshots Code Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Code Editor/iPhone 6.9",
         feature_screens={1: "console", 2: "assistant", 3: "python", 5: "keyboard", 6: "github"},
         category="DeveloperApplication", genre={"en": "Developer tools", "de": "Entwicklung"}),
    dict(slug="python-editor", id=6450125642, accent="#4f8cff", group="create",
         texts=f"{DOCS}/StoreScreenshots Python Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Python Editor/iPhone 6.9",
         feature_screens={0: "console", 1: "assistant", 2: "turtle", 3: "notebook", 4: "examples", 6: "github"},
         former="Python Editor", term={"en": "a Python editor and IDE", "de": "ein Python Editor mit IDE",
                                       "es": "un editor de Python con IDE", "fr": "un éditeur Python avec IDE", "ja": "Python Editor・IDE"},
         category="DeveloperApplication", genre={"en": "Developer tools", "de": "Entwicklung"}),
    dict(slug="dbeditor", id=6842928753, accent="#3b82f6", group="create",
         texts=f"{DOCS}/StoreScreenshots DB Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots DB Editor/iPhone 6.9",
         feature_screens={0: "connection", 1: "table", 3: "editor", 4: "er", 5: "dashboard"},
         category="DeveloperApplication", genre={"en": "Developer tools", "de": "Entwicklung"}),
    dict(slug="serverline", id=6845231191, accent="#22c55e", group="create", privacy="/ssh-editor/privacy/",
         texts=f"{DOCS}/StoreScreenshots SSH Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots SSH Editor/iPhone 6.9",
         feature_screens={0: "terminal", 1: "jobs", 2: "status", 3: "editor", 4: "keys", 5: "home"},
         category="DeveloperApplication", genre={"en": "Developer tools", "de": "Entwicklung"}),
    dict(slug="latex-editor", id=1621591035, accent="#f43f6b", group="create",
         texts=f"{DOCS}/StoreScreenshots LaTeX Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots LaTeX Editor/iPhone 6.9",
         feature_screens={0: "preview", 1: "keyboard", 3: "source", 4: "home"},
         category="EducationalApplication", genre={"en": "Math & science", "de": "Mathe & Wissenschaft"}),
    dict(slug="markdown-editor", id=1617814051, accent="#6d7cff", group="create",
         texts=f"{DOCS}/StoreScreenshots Markdown Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Markdown Editor/iPhone 6.9",
         feature_screens={0: "editor", 2: "markdown"},
         category="ProductivityApplication", genre={"en": "Writing", "de": "Schreiben"}),
    dict(slug="txt-editor", id=6447488397, play="app.txt_editor_jl.com", accent="#14b8a6", group="create",
         texts=f"{DOCS}/StoreScreenshots txt Editor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots txt Editor/iPhone 6.9",
         feature_screens={0: "editor", 1: "home"},
         former="txt Editor", term={"en": "a simple txt editor", "de": "ein einfacher txt Editor",
                                    "es": "un editor de txt sencillo", "fr": "un éditeur txt tout simple", "ja": "txt Editor"},
         category="ProductivityApplication", genre={"en": "Notes", "de": "Notizen"}),
    dict(slug="cardfox", id=6826939608, accent="#f97316", group="play",
         texts=f"{DOCS}/StoreScreenshots Cardfox/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Cardfox/iPhone 6.9",
         feature_screens={0: "scan", 1: "study", 5: "stats", 6: "design"},
         category="EducationalApplication", genre={"en": "Learning", "de": "Lernen"}),
    dict(slug="howlnight", id=6829856365, accent="#8b5cf6", group="play",
         texts=f"{DOCS}/StoreScreenshots HowlNight/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots HowlNight/iPhone 6.9",
         feature_screens={0: "werewolf", 1: "impostor", 2: "bomb", 3: "explain"},
         category="GameApplication", genre={"en": "Party game", "de": "Partyspiel"}),
    dict(slug="adnumbers", id=6826622598, accent="#f5a524", group="money",
         texts=f"{DOCS}/StoreScreenshots AdNumbers/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots AdNumbers/iPhone 6.9",
         feature_screens={0: "overview", 1: "period", 2: "statistics", 5: "design"},
         category="BusinessApplication", genre={"en": "Business", "de": "Business"}),
    dict(slug="connect-insights", id=6830901660, accent="#4f7cff", group="money",
         texts=f"{DOCS}/StoreScreenshots Connect Insights/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Connect Insights/iPhone 6.9",
         feature_screens={1: "live", 2: "analytics", 3: "app-detail", 4: "aso"},
         category="DeveloperApplication", genre={"en": "Developer tools", "de": "Entwicklung"}),
    dict(slug="ranktutor", id=6833614001, accent="#5b59fa", group="money", website="https://ranktutor.app/",
         texts=f"{DOCS}/StoreScreenshots RankTutor/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots RankTutor/iPhone 6.9",
         feature_screens={0: "check", 1: "searchconsole", 2: "aianswers", 3: "tools"},
         category="BusinessApplication", genre={"en": "SEO", "de": "SEO"}),
    dict(slug="netora", id=6830900949, noindex=True,  # not in the App Store yet: page stays out of Google
         accent="#2f6fe0", group="money",
         texts=f"{DOCS}/StoreScreenshots Netora/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Netora/iPhone 6.9",
         feature_screens={0: "calculator", 2: "breakdown", 3: "profiles", 4: "comparison"},
         category="FinanceApplication", genre={"en": "Finance", "de": "Finanzen"}),
    dict(slug="etf-calculator", id=6443639781, accent="#22c55e", group="money",
         texts=f"{DOCS}/StoreScreenshots ETF Calculator/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots ETF Calculator/iPhone 6.9",
         feature_screens={1: "goal", 2: "payout", 3: "scenarios", 4: "portfolio"},
         category="FinanceApplication", genre={"en": "Finance", "de": "Finanzen"}),
    dict(slug="levano", id=6837419665, accent="#f5782a", group="health",
         texts=f"{DOCS}/StoreScreenshots Levano/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Levano/iPhone 6.9",
         feature_screens={0: "home", 1: "workout", 2: "stats", 3: "community", 5: "exercise"},
         category="HealthApplication", genre={"en": "Fitness", "de": "Fitness"}),
    # Small everyday calculators: last on the home page, in their own group.
    dict(slug="finance-tracker",
         promo={"en": "See what’s left after fixed and variable costs, every payment in a calendar, and a household book you share with your partner or flatmates.",
                "de": "Sieh, was nach Fix- und variablen Kosten bleibt, alle Zahlungen im Kalender und ein Haushaltsbuch, das du mit Partner oder WG teilst."}, id=6444390143, accent="#10b981", group="everyday",
         texts=f"{DOCS}/StoreScreenshots Finance Tracker/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Finance Tracker/iPhone 6.9",
         feature_screens={0: "overview", 1: "items", 2: "calendar", 3: "analysis", 4: "household"},
         category="FinanceApplication", genre={"en": "Finance", "de": "Finanzen"}),
    dict(slug="gas-cost-calculator",
         promo={"en": "Trip and commute costs in seconds, routes from Apple Maps, cost splitting with friends and a fuel log that measures your real mpg.",
                "de": "Fahrt- und Pendelkosten in Sekunden, Routen aus Apple Karten, Kosten teilen mit Freunden und ein Tankbuch, das deinen echten Verbrauch misst."}, id=6443969631, play="app.gas_cost_calc_jl.com", accent="#ef4444", group="everyday",
         texts=f"{DOCS}/StoreScreenshots Gas Cost/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Gas Cost/iPhone 6.9",
         feature_screens={0: "calculator", 1: "route", 3: "fuellog", 4: "trips"},
         category="TravelApplication", genre={"en": "Travel", "de": "Reisen"}),
    dict(slug="mwst-rechner",
         promo={"en": "Net, gross and VAT in seconds for 32 countries, with multi-rate invoices, receipt scanning and a VAT overview.",
                "de": "Netto, Brutto und MwSt in Sekunden, für 32 Länder. Mit Rechnungen über mehrere Steuersätze, Bon-Scan und MwSt-Übersicht."}, id=6443979216, play="app.mwst_rechner_jl.com", accent="#0ea5e9", group="everyday",
         texts=f"{DOCS}/StoreScreenshots MwSt Rechner/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots MwSt Rechner/iPhone 6.9",
         feature_screens={0: "calculator", 1: "invoice", 2: "discount", 3: "history"},
         category="FinanceApplication", genre={"en": "Finance", "de": "Finanzen"}),
    dict(slug="paypal-fee-calculator",
         promo={"en": "See in seconds what arrives after PayPal fees and what to ask for, with current rates for 16 markets.",
                "de": "Sieh in Sekunden, was nach PayPal-Gebühren ankommt und was du verlangen musst. Mit aktuellen Sätzen für 16 Märkte."}, id=1603306343, accent="#2563eb", group="everyday",
         privacy="https://paypal-fee-calculator.netlify.app/privacy",
         texts=f"{DOCS}/StoreScreenshots Fee Calculator/App Store Texte.md",
         shots=f"{DOCS}/StoreScreenshots Fee Calculator/iPhone 6.9",
         feature_screens={0: "calculator", 1: "markets", 2: "table"},
         category="FinanceApplication", genre={"en": "Finance", "de": "Finanzen"}),
]

# Has its own website; the home page links there instead of a duplicate page.
EXTERNAL = [
    dict(slug="yarnspace", id="6818639384", url="https://yarnspace.app/", accent="#c06bff", group="play",
         card_screen=f"{DOCS}/StoreScreenshots/raw/{{lang}}-iphone-project.png",
         # The big screenshot in the middle of the home page (the counter, no Ravelry photos).
         shot=f"{DOCS}/StoreScreenshots/iPhone 6.9/{{lang}}-01-project.png",
         name={"en": "YarnSpace", "de": "YarnSpace"},
         subtitle={"en": "Knitting & crochet companion", "de": "Begleiter fürs Stricken & Häkeln"},
         blurb={"en": "Row counters for every project, your yarn stash with label scanning, Ravelry patterns, yarn substitutes and handy calculators.",
                "de": "Reihenzähler für jedes Projekt, dein Wollvorrat mit Etiketten-Scan, Ravelry-Anleitungen, Garn-Alternativen und praktische Rechner."}),
]

GROUPS = {
    "create": {"en": "Write & code", "de": "Schreiben & programmieren"},
    "play": {"en": "Play & learn", "de": "Spielen & lernen"},
    "money": {"en": "Money & business", "de": "Geld & Business"},
    "health": {"en": "Health & fitness", "de": "Gesundheit & Fitness"},
    "everyday": {"en": "Everyday calculators", "de": "Rechner für den Alltag"},
}

# Texts for the ETF Calculator, which has no store text file yet.
ETF_TEXTS = {
    "en": dict(
        name="ETF Calculator: Savings Plan",
        subtitle="Plan, grow and track your ETFs",
        promo="See how your ETF savings plan grows, reach your goal, plan your payout and track your real portfolio, all calculated on your device.",
        keywords="etf,savings plan,compound interest,investment,portfolio,stocks,retirement,fire,withdrawal,dividends",
        description="""Plan your ETF savings with clarity. ETF Calculator shows how your money grows with compound interest, how long it takes to reach your goal and how long your savings last when you start paying yourself out. Everything is calculated on your device, and you don't need an account.

SEE YOUR MONEY GROW
• Initial investment, monthly savings, yearly return and duration
• Final value with invested amount and returns, as a chart and a yearly table
• A range from many simulated market paths, so you know what's realistic
• Purchasing power: see your result in today's money

REACH YOUR GOAL
Enter the amount you want to reach and see how much you need to save each month, or how many years it takes.

PLAN YOUR PAYOUT
Find out how long your savings last with monthly withdrawals, or how much you can withdraw so they last for life.

COMPARE STRATEGIES
Save scenarios and put them side by side: more per month, a higher return, a few years longer.

TRACK YOUR REAL PORTFOLIO
• Record your positions, deposits and distributions
• Import a CSV file from your broker
• Automatic prices for ETFs with an ISIN
• See your allocation at a glance

GERMAN TAXES BUILT IN
The German Vorabpauschale is calculated with the current base rate from the Deutsche Bundesbank.

ALWAYS WITH YOU
Widgets for the Home Screen, Siri and Shortcuts, and iCloud sync between your devices."""),
    "de": dict(
        name="ETF-Rechner: Sparplan & Depot",
        subtitle="ETFs planen, wachsen, verfolgen",
        promo="Sieh, wie dein ETF-Sparplan wächst, erreiche dein Ziel, plane deine Entnahme und verfolge dein echtes Depot. Alles wird auf deinem Gerät berechnet.",
        keywords="etf,sparplan,zinseszins,geldanlage,depot,aktien,rente,altersvorsorge,entnahme,vorabpauschale",
        description="""Plane deinen ETF-Sparplan mit klarem Blick. Der ETF-Rechner zeigt, wie dein Geld mit Zinseszins wächst, wie lange du bis zu deinem Ziel brauchst und wie lange dein Vermögen reicht, wenn du dir später etwas auszahlst. Alles wird auf deinem Gerät berechnet, ein Konto brauchst du nicht.

SIEH DEIN GELD WACHSEN
• Startkapital, monatliche Sparrate, jährliche Rendite und Laufzeit
• Endkapital mit Einzahlungen und Erträgen, als Diagramm und Jahrestabelle
• Eine Spanne aus vielen simulierten Marktverläufen, damit du weißt, was realistisch ist
• Kaufkraft: dein Ergebnis in heutigem Geld

ERREICHE DEIN ZIEL
Gib den Betrag ein, den du erreichen willst, und sieh, wie viel du monatlich sparen musst oder wie viele Jahre es dauert.

PLANE DEINE ENTNAHME
Finde heraus, wie lange dein Vermögen bei monatlichen Entnahmen reicht oder wie viel du entnehmen kannst, damit es ein Leben lang hält.

STRATEGIEN VERGLEICHEN
Speichere Szenarien und vergleiche sie nebeneinander: mehr pro Monat, höhere Rendite, ein paar Jahre länger.

DEIN ECHTES DEPOT
• Positionen, Einzahlungen und Ausschüttungen erfassen
• CSV-Datei deines Brokers importieren
• Automatische Kurse für ETFs mit ISIN
• Deine Aufteilung auf einen Blick

DEUTSCHE STEUERN EINGEBAUT
Die Vorabpauschale wird mit dem aktuellen Basiszins der Deutschen Bundesbank berechnet.

IMMER DABEI
Widgets für den Home-Bildschirm, Siri und Kurzbefehle sowie iCloud-Sync zwischen deinen Geräten."""),
}
