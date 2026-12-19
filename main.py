"""JyotiSangam Kivy Android application."""
import threading
import os
import shutil
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.graphics import Color, RoundedRectangle, Line, InstructionGroup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from kivy.uix.popup import Popup
from core.astro_engine import calculate_chart, synthesize, remedies
from core.places import local_to_utc, resolve_birthplace
from core.report_policy import missing_report_fields
from core.script_fonts import apply_script_fonts
from core.localization import t, normalize_language
from core.unified_reading import calculate_report_inputs, build_unified_section, build_cross_system_remedies
from core.forecast_engine import build_future_forecast
from core.report_modes import build_overall_prediction, build_numerology_report, build_palmistry_report
from core.output_localization import localize_report_output
from core.report_export import export_pdf
from core.special_comparative_report import build_special_comparative_report

PLANET_BN={"Sun":"সূর্য","Moon":"চন্দ্র","Mars":"মঙ্গল","Mercury":"বুধ","Jupiter":"বৃহস্পতি","Venus":"শুক্র","Saturn":"শনি"}
PLANET_HI={"Sun":"सूर्य","Moon":"चन्द्र","Mars":"मंगल","Mercury":"बुध","Jupiter":"बृहस्पति","Venus":"शुक्र","Saturn":"शनि"}
SIGN_BN=["মেষ","বৃষ","মিথুন","কর্কট","সিংহ","কন্যা","তুলা","বৃশ্চিক","ধনু","মকর","কুম্ভ","মীন"]
SIGN_HI=["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]

PALETTE = {
    "background": (.035, .025, .12, 1),
    "surface": (.10, .09, .21, 1),
    "surface_high": (.16, .12, .30, 1),
    "surface_input": (.16, .17, .32, 1),
    "gold": (.88, .70, .39, 1),
    "ivory": (.97, .95, .89, 1),
    "muted": (.76, .81, .94, 1),
}
FONT_BENGALI = "assets/fonts/NotoSansBengaliUI.ttf"
FONT_DEVANAGARI = "assets/fonts/NotoSansDevanagariUI.ttf"
FONT_SANSKRIT = "assets/fonts/NotoSerifDevanagari.ttf"
FONT_LATIN = "assets/fonts/NotoSans.ttf"

def register_ui_fonts():
    """Register script-specific Noto UI faces with document-font fallbacks."""
    fonts = {
        "JyotiArabic": ("assets/fonts/NotoSansArabicUI.ttf", "assets/fonts/NotoSansArabic.ttf"),
        "JyotiBengali": (FONT_BENGALI, "assets/fonts/NotoSansBengali.ttf"),
        "JyotiDevanagari": (FONT_DEVANAGARI, "assets/fonts/NotoSansDevanagari.ttf"),
        "JyotiGujarati": ("assets/fonts/NotoSansGujaratiUI.ttf", "assets/fonts/NotoSansGujarati.ttf"),
        "JyotiGurmukhi": ("assets/fonts/NotoSansGurmukhiUI.ttf", "assets/fonts/NotoSansGurmukhi.ttf"),
        "JyotiKannada": ("assets/fonts/NotoSansKannadaUI.ttf", "assets/fonts/NotoSansKannada.ttf"),
        "JyotiMalayalam": ("assets/fonts/NotoSansMalayalamUI.ttf", "assets/fonts/NotoSansMalayalam.ttf"),
        "JyotiMeeteiMayek": ("assets/fonts/NotoSansMeeteiMayek.ttf",),
        "JyotiOlChiki": ("assets/fonts/NotoSansOlChiki.ttf",),
        "JyotiOriya": ("assets/fonts/NotoSansOriyaUI.ttf", "assets/fonts/NotoSansOriya.ttf"),
        "JyotiTamil": ("assets/fonts/NotoSansTamilUI.ttf", "assets/fonts/NotoSansTamil.ttf"),
        "JyotiTelugu": ("assets/fonts/NotoSansTeluguUI.ttf", "assets/fonts/NotoSansTelugu.ttf"),
        "JyotiSanskrit": (FONT_SANSKRIT,),
        "JyotiLatin": (FONT_LATIN,),
    }
    for family, candidates in fonts.items():
        font_path = next((path for path in candidates if os.path.isfile(path)), None)
        if font_path:
            LabelBase.register(name=family, fn_regular=font_path)
        else:
            print("JYOTISANGAM_FONT_MISSING " + family + ": " + ", ".join(candidates), flush=True)

