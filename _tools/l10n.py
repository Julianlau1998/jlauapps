"""The languages of jlauapps.com beyond English and German.

English and German texts come from the App Store text files and content/*.json. Every other
language lives in content/l10n/<lang>/:
  site.json          interface strings, group and genre names, YarnSpace card, per app: name,
                     subtitle, promo, keywords, intro, sections (same order as the English
                     description), FAQ
  guides/<file>.json one guide each: {"source": <English slug> or null, "app": <app slug>,
                     "slug": ..., "title", "description", "h1", "intro", "sections", "faq"}.
                     A guide whose topic is local to the language's country (not the English one)
                     has "source": null; it gets no hreflang partner.
A language is built once its site.json covers every app; guides as they arrive.
"""
import json
import os

LANGS = ("en", "de", "es", "fr", "nl", "sv", "da", "ja", "ru")
NEW = LANGS[2:]
# Built and published; the others wait until their guides are complete and reviewed.
PUBLISHED = ("es", "fr", "ja")
NAMES = {"en": "English", "de": "Deutsch", "es": "Español", "fr": "Français", "nl": "Nederlands",
         "sv": "Svenska", "da": "Dansk", "ja": "日本語", "ru": "Русский"}
LOCALE = {"en": "en_US", "de": "de_DE", "es": "es_ES", "fr": "fr_FR", "nl": "nl_NL",
          "sv": "sv_SE", "da": "da_DK", "ja": "ja_JP", "ru": "ru_RU"}
STORE_CC = {"en": "us", "de": "de", "es": "es", "fr": "fr", "nl": "nl", "sv": "se", "da": "dk", "ja": "jp", "ru": "ru"}
CURRENCY = {"en": "USD", "de": "EUR", "es": "EUR", "fr": "EUR", "nl": "EUR", "sv": "SEK", "da": "DKK", "ja": "JPY", "ru": "RUB"}
FASTLANE = {"es": "es-ES", "fr": "fr-FR", "nl": "nl-NL", "sv": "sv", "da": "da", "ja": "ja", "ru": "ru"}
MENU_LABEL = {"en": "Language", "de": "Sprache", "es": "Idioma", "fr": "Langue", "nl": "Taal",
              "sv": "Språk", "da": "Sprog", "ja": "言語", "ru": "Язык"}

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "l10n")


def site(lang):
    path = os.path.join(DIR, lang, "site.json")
    return json.load(open(path)) if os.path.exists(path) else None


def guides(lang):
    folder = os.path.join(DIR, lang, "guides")
    if not os.path.isdir(folder):
        return []
    return [json.load(open(os.path.join(folder, n))) for n in sorted(os.listdir(folder)) if n.endswith(".json")]
