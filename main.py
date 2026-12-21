"""JyotiSangam Kivy Android application."""
import threading
import math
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
from kivy.uix.widget import Widget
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
from core.unicode_text import normalize_unicode
from core.localization import t, normalize_language
from core.unified_reading import calculate_report_inputs, build_unified_section, build_cross_system_remedies
from core.forecast_engine import build_future_forecast
from core.integrated_forecast import build_integrated_forecast
from core.report_modes import build_overall_prediction, build_numerology_report, build_palmistry_report, build_astro_bullet
from core.output_localization import localize_report_output
from core.mantra_transliteration import transcribe_sanskrit_to_bengali
from core.report_export import export_pdf, export_txt, export_docx
from core.android_report_delivery import save_to_downloads, share_report_text
from core.special_comparative_report import build_special_comparative_report
from core.traditional_remedy_report import build_traditional_remedy_report
from core.kundali_report import build_kundali_report
from core.remedy_catalog import YANTRAS, MANTRAS, EXHAUSTIVE_MANTRA_TYPES
from core.remedy_catalog_search import search_remedy_entries
from core.horoscope_matching import validate_matching_inputs, calculate_ashtakoota
from core.manglik_assessment import compare_manglik_charts
from core.rajju_assessment import assess_rajju_pair
from core.vedha_assessment import assess_vedha_pair
from core.mahendra_assessment import assess_mahendra_pair
from core.stree_deergha_assessment import assess_stree_deergha_pair
from core.seventh_house_navamsa_assessment import assess_seventh_house_navamsa_pair
from core.horoscope_matching_workflow import format_ashtakoota_summary
from core.yantra_diagrams import YANTRA_DIAGRAMS
from core.privacy_lifecycle import delete_exported_reports, delete_palm_photo_files, list_exported_reports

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
FONT_BENGALI = "assets/fonts/HindSiliguri-Regular.ttf"
FONT_DEVANAGARI = "assets/fonts/NotoSansDevanagariUI.ttf"
FONT_SANSKRIT = "assets/fonts/TiroDevanagariSanskrit.ttf"
FONT_LATIN = "assets/fonts/NotoSans.ttf"

def register_ui_fonts():
    """Register script-specific Noto UI faces with document-font fallbacks."""
    fonts = {
        "JyotiArabic": ("assets/fonts/NotoSansArabicUI.ttf", "assets/fonts/NotoSansArabic.ttf"),
        "JyotiBengali": (FONT_BENGALI, "assets/fonts/NotoSansBengaliUI.ttf", "assets/fonts/NotoSansBengali.ttf"),
        "JyotiBengaliDocument": ("assets/fonts/NotoSansBengali.ttf",),
        "JyotiDevanagariMukta": ("assets/fonts/Mukta-Regular.ttf",),
        "JyotiGujaratiMuktaVaani": ("assets/fonts/MuktaVaani-Regular.ttf",),
        "JyotiGurmukhiMuktaMahee": ("assets/fonts/MuktaMahee-Regular.ttf",),
        "JyotiTamilMuktaMalar": ("assets/fonts/MuktaMalar-Regular.ttf",),
        "JyotiBengaliBalooDa2": ("assets/fonts/BalooDa2.ttf",),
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
        "JyotiSanskrit": (FONT_SANSKRIT, "assets/fonts/NotoSerifDevanagari.ttf"),
        "JyotiSanskritNoto": ("assets/fonts/NotoSerifDevanagari.ttf",),
        "JyotiSanskritTiro": ("assets/fonts/TiroDevanagariSanskrit.ttf",),
        "JyotiLatin": (FONT_LATIN,),
    }
    for family, candidates in fonts.items():
        font_path = next((path for path in candidates if os.path.isfile(path)), None)
        if font_path:
            LabelBase.register(name=family, fn_regular=font_path)
        else:
            print("JYOTISANGAM_FONT_MISSING " + family + ": " + ", ".join(candidates), flush=True)


class ScriptSpinnerOption(SpinnerOption):
    """Render each native-script language option with its matching font."""
    def __init__(self, **kwargs):
        value = kwargs.get("text", "")
        if value == "বাংলা":
            kwargs["font_name"] = "JyotiBengali"
        elif value in ("हिन्दी", "हिंदी"):
            kwargs["font_name"] = "JyotiDevanagari"
        super().__init__(**kwargs)

class YantraDiagram(Widget):
    """Stylised geometric study illustration; not a consecrated ritual yantra."""
    def __init__(self, diagram_type="lotus", **kwargs):
        super().__init__(**kwargs)
        self.diagram_type = diagram_type
        self.size_hint_y = None
        self.height = dp(190)
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return
        cx, cy = self.center
        radius = max(dp(28), min(self.width, self.height) * .36)
        gold = (0.88, .70, .39, .96)
        pale = (0.97, .91, .73, .88)
        with self.canvas:
            Color(*gold)
            def ring(r, width=1.25):
                Line(circle=(cx, cy, r), width=width)
            def polygon(points, width=1.25):
                Line(points=points, close=True, width=width)
            def square(r):
                polygon([cx-r,cy-r,cx+r,cy-r,cx+r,cy+r,cx-r,cy+r])
            def triangle(r, up=True, rotate=0):
                pts=[]
                for i in range(3):
                    a=math.radians(rotate + (90 if up else -90) + i*120)
                    pts.extend([cx+r*math.cos(a),cy+r*math.sin(a)])
                polygon(pts)
            def petals(count, r):
                for i in range(count):
                    a=2*math.pi*i/count
                    px,py=cx+(r*.78)*math.cos(a),cy+(r*.78)*math.sin(a)
                    Line(circle=(px,py,r*.34),width=1.0)
            style=self.diagram_type
            if style == "sri":
                square(radius*1.12); ring(radius*1.04); ring(radius*.84)
                for i in range(4): triangle(radius*.78, True, i*7)
                for i in range(5): triangle(radius*.78, False, i*7)
                petals(16,radius*.72); ring(radius*.12)
            elif style == "ganesha":
                square(radius*1.08); ring(radius*.9); polygon([cx,cy+radius*.72,cx+radius*.68,cy-radius*.52,cx-radius*.68,cy-radius*.52])
                ring(radius*.2); petals(8,radius*.7)
            elif style == "lakshmi":
                square(radius*1.1); ring(radius); petals(8,radius*.72); petals(8,radius*.38); ring(radius*.14)
            elif style == "kubera":
                square(radius*1.12); ring(radius*.98)
                for i in (-1,0,1):
                    Line(points=[cx-radius*.72,cy+i*radius*.48,cx+radius*.72,cy+i*radius*.48])
                    Line(points=[cx+i*radius*.48,cy-radius*.72,cx+i*radius*.48,cy+radius*.72])
                ring(radius*.13)
            elif style == "saraswati":
                square(radius*1.1); ring(radius*.92); petals(4,radius*.72); petals(8,radius*.42)
                polygon([cx-radius*.45,cy,cx,cy+radius*.32,cx+radius*.45,cy])
            elif style == "durga":
                square(radius*1.08); ring(radius*.98); triangle(radius*.8,True); triangle(radius*.8,False)
                ring(radius*.28); petals(8,radius*.55)
            elif style == "navagraha":
                square(radius*1.12); ring(radius*.98)
                for i in (-1,0,1):
                    Line(points=[cx-radius*.72,cy+i*radius*.48,cx+radius*.72,cy+i*radius*.48])
                    Line(points=[cx+i*radius*.48,cy-radius*.72,cx+i*radius*.48,cy+radius*.72])
                for x in (-1,0,1):
                    for y in (-1,0,1): Line(circle=(cx+x*radius*.48,cy+y*radius*.48,radius*.09))
            elif style == "mrityunjaya":
                square(radius*1.08); ring(radius); ring(radius*.72); ring(radius*.42)
                triangle(radius*.6,True); ring(radius*.12)
            elif style == "bagalamukhi":
                square(radius*1.1); ring(radius*.96); triangle(radius*.78,False)
                triangle(radius*.48,True,rotate=30); ring(radius*.16)
            elif style == "matsya":
                square(radius*1.08); ring(radius*.95)
                polygon([cx-radius*.78,cy,cx-radius*.25,cy+radius*.42,cx+radius*.42,cy+radius*.3,cx+radius*.78,cy,cx+radius*.42,cy-radius*.3,cx-radius*.25,cy-radius*.42])
                polygon([cx-radius*.78,cy,cx-radius*.98,cy+radius*.28,cx-radius*.98,cy-radius*.28])
                ring(radius*.09)
            elif style == "vastu":
                square(radius*1.12); square(radius*.76); square(radius*.38)
                for i in (-.5,0,.5):
                    Line(points=[cx-radius,cy+i*radius,cx+radius,cy+i*radius])
                    Line(points=[cx+i*radius,cy-radius,cx+i*radius,cy+radius])
                ring(radius*.13)
            else:  # Sudarshana wheel
                square(radius*1.1); ring(radius); ring(radius*.72); ring(radius*.2)
                for i in range(8):
                    a=math.pi*i/4
                    Line(points=[cx+radius*.2*math.cos(a),cy+radius*.2*math.sin(a),
                                 cx+radius*1.02*math.cos(a),cy+radius*1.02*math.sin(a)])
                petals(8,radius*.62)
            Color(*pale)
            ring(radius*.07,1.0)


class BirthplaceSelector(Button):
    """Searchable single-level dropdown over Census towns and villages."""
    def __init__(self, on_place_selected=None, on_verified_place_selected=None, **kwargs):
        self.on_place_selected = on_place_selected
        self.on_verified_place_selected = on_verified_place_selected
        self._popup = None
        kwargs.setdefault("text", "Choose Birthplace from List    ▾")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(46))
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_color", (.16, .17, .32, 1))
        kwargs.setdefault("color", (1, 1, 1, 1))
        kwargs.setdefault("font_size", "12sp")
        super().__init__(**kwargs)
        self.bind(on_release=self.open_options)

    def open_options(self, *_, initial_query=""):
        if self._popup is not None:
            return
        panel = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        search = TextInput(
            hint_text="Search town or village name",
            multiline=False, size_hint_y=None, height=dp(46),
            background_normal="", background_active="",
            background_color=(.16, .17, .32, 1),
            foreground_color=(1, 1, 1, 1), cursor_color=(.98, .82, .48, 1),
            padding=[dp(10), dp(12)], font_size="13sp",
        )
        panel.add_widget(search)
        online_button = Button(
            text="Search worldwide places (enter at least 3 characters)",
            size_hint_y=None, height=dp(44), font_size="11sp",
            background_normal="", background_color=(.22, .30, .48, 1),
            color=(1, 1, 1, 1),
        )
        panel.add_widget(online_button)
        coordinate_panel = GridLayout(cols=2, spacing=dp(6), size_hint_y=None, height=dp(78))
        latitude_input = TextInput(
            hint_text="Latitude (optional)", multiline=False, input_filter="float",
            background_normal="", background_active="", background_color=(.12, .14, .25, 1),
            foreground_color=(1, 1, 1, 1), font_size="11sp",
        )
        longitude_input = TextInput(
            hint_text="Longitude (optional)", multiline=False, input_filter="float",
            background_normal="", background_active="", background_color=(.12, .14, .25, 1),
            foreground_color=(1, 1, 1, 1), font_size="11sp",
        )
        coordinate_panel.add_widget(latitude_input)
        coordinate_panel.add_widget(longitude_input)
        panel.add_widget(Label(
            text="Optional exact coordinates: enter BOTH values to override the selected place coordinates.",
            color=(.72, .78, .90, 1), font_size="10sp",
            size_hint_y=None, height=dp(30), halign="left", valign="middle",
        ))
        panel.add_widget(coordinate_panel)
        results = BoxLayout(orientation="vertical", spacing=dp(5), size_hint_y=None)
        results.bind(minimum_height=results.setter("height"))
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(5))
        scroll.add_widget(results)
        panel.add_widget(scroll)
        popup = Popup(
            title="Choose Birthplace",
            content=panel, size_hint=(.96, .88), auto_dismiss=True,
            separator_color=(.88, .70, .39, 1),
        )
        self._popup = popup

        def populate(query=""):
            results.clear_widgets()
            query = str(query or "").strip()
            if len(query) < 3:
                results.add_widget(Label(
                    text="Type at least 3 characters to see matching Indian places, or use Search worldwide places.",
                    color=(.82, .86, .94, 1), size_hint_y=None, height=dp(58),
                    halign="center", valign="middle",
                ))
                return
            try:
                from core.places import list_indian_birthplaces
                matches = list_indian_birthplaces(query=query, limit=100)
            except Exception as exc:
                matches = ()
                error = str(exc)[:120]
            else:
                error = ""
            if not matches:
                message = ("Birthplace list unavailable: " + error) if error else (
                    "No matching town or village. You can enter the birthplace manually."
                )
                results.add_widget(Label(
                    text=message, color=(.82, .86, .94, 1),
                    size_hint_y=None, height=dp(58), halign="center",
                    valign="middle",
                ))
                return
            for place in matches:
                item = Button(
                    text=place, size_hint_y=None, height=dp(48),
                    font_size="11sp", halign="left", valign="middle",
                    text_size=(Window.width * .82, None),
                    background_normal="", background_color=(.16, .17, .32, 1),
                    color=(1, 1, 1, 1),
                )
                item.bind(on_release=lambda _button, value=place: choose(value))
                results.add_widget(item)

        def apply_coordinate_override(candidate):
            raw_lat, raw_lon = latitude_input.text.strip(), longitude_input.text.strip()
            if not raw_lat and not raw_lon:
                return candidate
            if not raw_lat or not raw_lon:
                raise ValueError("Enter both latitude and longitude, or leave both empty.")
            from core.places import validate_birthplace_coordinates
            lat, lon = validate_birthplace_coordinates(raw_lat, raw_lon)
            return dict(candidate, lat=lat, lon=lon, category="manual_coordinate_override",
                        type="User-confirmed exact birthplace coordinates")

        def choose(place):
            try:
                candidate = apply_coordinate_override({
                    "display_name": place, "lat": 0.0, "lon": 0.0,
                    "category": "census_settlement", "type": "Indian Census town/village",
                })
            except ValueError as exc:
                show_online_results((), str(exc))
                return
            if candidate.get("category") == "manual_coordinate_override":
                if callable(self.on_verified_place_selected):
                    self.on_verified_place_selected(candidate)
            elif callable(self.on_place_selected):
                self.on_place_selected(place)
            popup.dismiss()

        def choose_verified(candidate):
            try:
                candidate = apply_coordinate_override(candidate)
            except ValueError as exc:
                show_online_results((), str(exc))
                return
            if callable(self.on_verified_place_selected):
                self.on_verified_place_selected(candidate)
            popup.dismiss()

        def show_online_results(matches, error=""):
            online_button.disabled = False
            results.clear_widgets()
            if error or not matches:
                results.add_widget(Label(
                    text=error or "No matching online places. Try a nearby town or add the district/country.",
                    color=(.90, .78, .62, 1), size_hint_y=None, height=dp(60),
                    halign="center", valign="middle",
                ))
                return
            for candidate in matches:
                item = Button(
                    text=candidate["display_name"], size_hint_y=None, height=dp(58),
                    font_size="10sp", halign="left", valign="middle",
                    text_size=(Window.width * .82, None),
                    background_normal="", background_color=(.16, .25, .34, 1),
                    color=(1, 1, 1, 1),
                )
                item.bind(on_release=lambda _button, value=candidate: choose_verified(value))
                results.add_widget(item)

        def search_online(*_):
            query = search.text.strip()
            if len(query) < 3:
                show_online_results((), "Type at least 3 characters before searching worldwide places.")
                return
            online_button.disabled = True
            results.clear_widgets()
            results.add_widget(Label(
                text="Searching worldwide place directory…",
                color=(.82, .86, .94, 1), size_hint_y=None, height=dp(54),
            ))

            def worker():
                try:
                    from core.places import search_birthplaces_online
                    matches = search_birthplaces_online(query, limit=8)
                    Clock.schedule_once(
                        lambda _dt, values=matches: show_online_results(values), 0
                    )
                except Exception as exc:
                    message = str(exc)[:180]
                    Clock.schedule_once(
                        lambda _dt, error=message: show_online_results((), error), 0
                    )

            threading.Thread(target=worker, daemon=True).start()

        online_button.bind(on_release=search_online)
        search.text = str(initial_query or "")
        search.bind(text=lambda _field, value: populate(value))
        populate(search.text)
        popup.bind(on_dismiss=lambda *_: setattr(self, "_popup", None))
        popup.open()


class ReportModeSelector(Button):
    """Reliable Android-safe single-choice selector backed by a modal Popup."""
    def __init__(self, values=(), **kwargs):
        self.values = tuple(str(value) for value in values)
        self._options_popup = None
        self.on_value_selected = None
        initial = str(kwargs.pop("text", self.values[0] if self.values else "Choose report"))
        self.selected_value = initial
        kwargs.setdefault("text", self._display_text(initial))
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(48))
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (.48, .34, .20, 1))
        kwargs.setdefault("color", (1, 1, 1, 1))
        kwargs.setdefault("font_size", "13sp")
        kwargs.setdefault("halign", "center")
        kwargs.setdefault("valign", "middle")
        super().__init__(**kwargs)
        self.bind(on_release=self.open_options)

    @staticmethod
    def _display_text(value):
        return str(value) + "    ▾"

    def set_value(self, value, notify=False):
        value = str(value)
        changed = value != self.selected_value
        self.selected_value = value
        self.text = self._display_text(value)
        if notify and changed and callable(self.on_value_selected):
            self.on_value_selected(self, value)

    def open_options(self, *_):
        if self.disabled or not self.values or self._options_popup is not None:
            return
        # Build the complete choice list before opening the popup.  Explicit
        # content sizing avoids Android/Kivy first-frame measurement races that
        # can leave a ScrollView showing only the first option.
        options = BoxLayout(
            orientation="vertical", spacing=dp(6), padding=dp(10),
            size_hint=(1, None),
        )
        scroll = ScrollView(
            size_hint=(1, 1), do_scroll_x=False, do_scroll_y=True,
            bar_width=dp(6), scroll_type=["bars", "content"],
        )
        popup_height = min(
            max(dp(300), Window.height * .78),
            Window.height * .92,
        )
        popup = Popup(
            title="Choose your report (" + str(len(self.values)) + " options)",
            content=scroll, size_hint=(.96, None), height=popup_height,
            auto_dismiss=True, separator_color=(.88, .70, .39, 1),
        )
        self._options_popup = popup
        for choice in self.values:
            item = Button(
                text=("✓  " if choice == self.selected_value else "") + choice,
                size_hint=(1, None), height=dp(54), font_size="12sp",
                halign="center", valign="middle",
                text_size=(Window.width * .84, None),
                background_normal="", background_down="",
                background_color=(.25, .28, .43, 1) if choice == self.selected_value else (.16, .17, .32, 1),
                color=(1, 1, 1, 1),
            )
            item.bind(on_release=lambda _button, value=choice: self._select_option(value))
            options.add_widget(item)
        # BoxLayout's minimum_height is not guaranteed to be propagated before
        # Popup.open() on all Android devices; set the full scroll content height.
        options.height = dp(20) + len(self.values) * dp(54) + max(0, len(self.values) - 1) * dp(6)
        scroll.add_widget(options)
        popup.bind(on_dismiss=self._on_options_dismiss)
        popup.open()

    def _on_options_dismiss(self, *_):
        self._options_popup = None

    def _select_option(self, value):
        # Update the visible control and its backing value before closing the
        # popup, then notify the owning dashboard so dependent panels refresh.
        self.set_value(value)
        callback = self.on_value_selected
        popup = self._options_popup
        if callable(callback):
            callback(self, value)
        if popup is not None:
            popup.dismiss()



class BirthDateSelector(Button):
    """Popup day/month/year selector; stores the date as ISO YYYY-MM-DD."""
    def __init__(self, **kwargs):
        self.value = ""
        self.on_value_selected = None
        self._popup = None
        kwargs.setdefault("text", "Choose date    ▾")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(48))
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (.16, .17, .32, 1))
        kwargs.setdefault("color", (1, 1, 1, 1))
        kwargs.setdefault("font_size", "13sp")
        super().__init__(**kwargs)
        self.bind(on_release=self.open_picker)

    def open_picker(self, *_):
        if self._popup is not None:
            return
        today = datetime.now().date()
        panel = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        selectors = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(50))
        day = Spinner(text="DD", values=tuple(f"{v:02d}" for v in range(1, 32)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        month = Spinner(text="MM", values=tuple(f"{v:02d}" for v in range(1, 13)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        year = Spinner(text="YYYY", values=tuple(str(v) for v in range(today.year, 1899, -1)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        if self.value:
            parsed = datetime.strptime(self.value, "%Y-%m-%d")
            day.text, month.text, year.text = f"{parsed.day:02d}", f"{parsed.month:02d}", str(parsed.year)
        selectors.add_widget(day); selectors.add_widget(month); selectors.add_widget(year)
        panel.add_widget(Label(text="Select day, month and year", color=(.88,.91,.98,1), size_hint_y=None, height=dp(30), font_size="13sp"))
        panel.add_widget(selectors)
        confirm = Button(text="Use this date", size_hint_y=None, height=dp(48), background_normal="", background_color=(.48,.34,.20,1), color=(1,1,1,1))
        panel.add_widget(confirm)
        popup = Popup(title="Date of Birth", content=panel, size_hint=(.92,None), height=dp(230), auto_dismiss=True, separator_color=(.88,.70,.39,1))
        self._popup = popup
        def apply_date(*_):
            try:
                parsed = datetime.strptime(f"{year.text}-{month.text}-{day.text}", "%Y-%m-%d")
                if parsed.date() > today:
                    raise ValueError("Date cannot be in the future")
            except ValueError:
                confirm.text = "Choose a valid date"
                return
            self.value = parsed.strftime("%Y-%m-%d")
            self.text = parsed.strftime("%d %b %Y") + "    ▾"
            if callable(self.on_value_selected):
                self.on_value_selected(self, self.value)
            popup.dismiss()
        confirm.bind(on_release=apply_date)
        popup.bind(on_dismiss=lambda *_: setattr(self, "_popup", None))
        popup.open()


class BirthTimeSelector(Button):
    """12-hour dropdown time selector; stores canonical 24-hour HH:MM:SS."""
    def __init__(self, **kwargs):
        self.value = ""
        self.on_value_selected = None
        self._popup = None
        kwargs.setdefault("text", "Choose time    ▾")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(48))
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (.16, .17, .32, 1))
        kwargs.setdefault("color", (1, 1, 1, 1))
        kwargs.setdefault("font_size", "13sp")
        super().__init__(**kwargs)
        self.bind(on_release=self.open_picker)

    def open_picker(self, *_):
        if self._popup is not None:
            return
        panel = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        selectors = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(50))
        hour = Spinner(text="Hour", values=tuple(f"{v:02d}" for v in range(1,13)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        minute = Spinner(text="Minute", values=tuple(f"{v:02d}" for v in range(60)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        second = Spinner(text="Second", values=tuple(f"{v:02d}" for v in range(60)), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        period = Spinner(text="AM/PM", values=("AM","PM"), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="13sp")
        if self.value:
            parsed = datetime.strptime(self.value, "%H:%M:%S")
            hour.text = f"{(parsed.hour % 12) or 12:02d}"
            minute.text = f"{parsed.minute:02d}"
            second.text = f"{parsed.second:02d}"
            period.text = "PM" if parsed.hour >= 12 else "AM"
        selectors.add_widget(hour); selectors.add_widget(minute); selectors.add_widget(second); selectors.add_widget(period)
        panel.add_widget(Label(text="Select birth time (12-hour clock)", color=(.88,.91,.98,1), size_hint_y=None, height=dp(30), font_size="13sp"))
        panel.add_widget(selectors)
        confirm = Button(text="Use this time", size_hint_y=None, height=dp(48), background_normal="", background_color=(.48,.34,.20,1), color=(1,1,1,1))
        panel.add_widget(confirm)
        popup = Popup(title="Time of Birth", content=panel, size_hint=(.96,None), height=dp(250), auto_dismiss=True, separator_color=(.88,.70,.39,1))
        self._popup = popup
        def apply_time(*_):
            if hour.text == "Hour" or minute.text == "Minute" or second.text == "Second" or period.text == "AM/PM":
                confirm.text = "Choose hour, minute, second and AM/PM"
                return
            h = int(hour.text) % 12
            if period.text == "PM":
                h += 12
            self.value = f"{h:02d}:{int(minute.text):02d}:{int(second.text):02d}"
            self.text = f"{hour.text}:{minute.text}:{second.text} {period.text}    ▾"
            if callable(self.on_value_selected):
                self.on_value_selected(self, self.value)
            popup.dismiss()
        confirm.bind(on_release=apply_time)
        popup.bind(on_dismiss=lambda *_: setattr(self, "_popup", None))
        popup.open()


def _welcome_script_widget(app, text, filename, font_size, size_hint_y, color, script_font, bold=False):
    """Use Android TextView shaping for welcome mantras; retain a desktop fallback."""
    try:
        from kivy.utils import platform
        if platform == "android" and app is not None:
            from core.android_text_renderer import render_android_text_bitmap
            path = os.path.join(app.user_data_dir, "native_text", filename + ".png")
            width = max(200, int(Window.width * .82))
            height = render_android_text_bitmap(
                ("[b]" if bold else "") + "[color=" + color + "]" + text
                + ("[/b]" if bold else "") + "[/color]",
                path, width, font_size_sp=font_size,
                text_color="#" + color,
                script_font_overrides={
                    "Bengali": "NotoSansBengali.ttf",
                    "Devanagari": ("TiroDevanagariSanskrit.ttf" if script_font == "JyotiSanskrit" else "NotoSansDevanagariUI.ttf"),
                },
            )
            return Image(source=path, size_hint_y=size_hint_y, height=height,
                         allow_stretch=True, keep_ratio=True)
    except Exception as exc:
        print("JYOTISANGAM_NATIVE_TEXT_FALLBACK: " + str(exc), flush=True)
    return Label(text=text, font_name=script_font, font_size=str(font_size) + "sp",
                 size_hint_y=size_hint_y, color=tuple(int(color[i:i+2], 16)/255 for i in (0,2,4)) + (1,),
                 bold=bold, halign="center", valign="middle")


def mantra_welcome_screen(app=None):
    screen = Screen(name="welcome")
    layout = BoxLayout(orientation="vertical", padding=[dp(24), dp(28)], spacing=dp(16))
    with layout.canvas.before:
        Color(*PALETTE["background"])
        layout._welcome_bg = RoundedRectangle(pos=layout.pos, size=layout.size, radius=[dp(24)])
    layout.bind(pos=lambda *_: setattr(layout._welcome_bg, "pos", layout.pos),
                size=lambda *_: setattr(layout._welcome_bg, "size", layout.size))
    layout.add_widget(Label(text="[color=E6C77A]✦  J Y O T I S A N G A M  ✦[/color]",
        markup=True, font_size="15sp", size_hint_y=.22, halign="center", valign="middle"))
    layout.add_widget(_welcome_script_widget(app, "ॐ", "welcome_om", 58, .23, "F3D58A", "JyotiDevanagari"))
    layout.add_widget(_welcome_script_widget(app, "ॐ गं गणपतये नमः", "welcome_sanskrit", 27, .18, "FFF3D2", "JyotiSanskrit", True))
    layout.add_widget(_welcome_script_widget(app, "ওঁ গং গণপতয়ে নমঃ", "welcome_bengali", 23, .15, "E7C987", "JyotiBengali"))
    layout.add_widget(Label(text="[color=E8E4F4]Om Gam Ganapataye Namah[/color]",
        markup=True, font_size="20sp", font_name="JyotiLatin", size_hint_y=.13, halign="center", valign="middle"))
    layout.add_widget(Label(text="[color=C8C5DC]An auspicious beginning • Wisdom • Clarity • New beginnings[/color]",
        markup=True, font_size="11sp", size_hint_y=.10, halign="center", valign="middle"))
    screen.add_widget(layout)
    return screen
def add_dashamahavidya_watermark(screen):
    """Draw a low-contrast decorative ten-petal yantra-inspired dashboard motif."""
    group = InstructionGroup()
    def redraw(*_):
        group.clear()
        cx, cy = screen.x + screen.width * .5, screen.y + screen.height * .52
        radius = min(screen.width, screen.height) * .34
        if radius <= 0: return
        group.add(Color(.88, .70, .39, .075))
        group.add(Line(circle=(cx, cy, radius), width=dp(1.0)))
        group.add(Line(circle=(cx, cy, radius * .76), width=dp(.8)))
        group.add(Line(circle=(cx, cy, radius * .22), width=dp(.8)))
        import math
        star = []
        for index in range(20):
            angle = math.pi * 2 * index / 20 - math.pi / 2
            r = radius * (1.0 if index % 2 == 0 else .56)
            star.extend((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
        group.add(Line(points=star + star[:2], width=dp(.9)))
        for index in range(10):
            angle = math.pi * 2 * index / 10 - math.pi / 2
            side = angle + math.pi / 2
            p1 = (cx + math.cos(angle) * radius * .22, cy + math.sin(angle) * radius * .22)
            p2 = (cx + math.cos(angle) * radius * .76, cy + math.sin(angle) * radius * .76)
            p3 = (cx + math.cos(angle) * radius * .52 + math.cos(side) * radius * .13, cy + math.sin(angle) * radius * .52 + math.sin(side) * radius * .13)
            p4 = (cx + math.cos(angle) * radius * .52 - math.cos(side) * radius * .13, cy + math.sin(angle) * radius * .52 - math.sin(side) * radius * .13)
            group.add(Line(points=[p1[0],p1[1],p3[0],p3[1],p2[0],p2[1],p4[0],p4[1],p1[0],p1[1]], width=dp(.75)))
        up = [cx,cy+radius*.68,cx-radius*.59,cy-radius*.34,cx+radius*.59,cy-radius*.34,cx,cy+radius*.68]
        down = [cx,cy-radius*.68,cx-radius*.59,cy+radius*.34,cx+radius*.59,cy+radius*.34,cx,cy-radius*.68]
        group.add(Line(points=up, width=dp(.8)))
        group.add(Line(points=down, width=dp(.8)))
    screen.canvas.before.add(group)
    screen.bind(pos=redraw, size=redraw)
    redraw()
    return group
def safe_markup(value):
    """Escape untrusted values before inserting them into Kivy markup labels."""
    return str(value).replace("&", "&amp;").replace("[", "&bl;").replace("]", "&br;")

class JyotiSangamApp(App):
    def on_start(self):
        # App opens normally; astrology calculations require online geocoding.
        if hasattr(self, "status"):
            self.status.text = "Ready • Online birthplace lookup is enabled."
        if hasattr(self, "outer_manager") and not getattr(self, "_welcome_shown", False):
            self._welcome_shown = True
            Clock.schedule_once(lambda dt: self._begin_welcome(), .15)

    def on_resume(self):
        # Returning from the photo picker or background must not trigger a network gate.
        return True

    def on_stop(self):
        event = getattr(self, "_connectivity_event", None)
        if event is not None:
            event.cancel()

    def _begin_welcome(self):
        if hasattr(self, "outer_manager"):
            self.outer_manager.current = "welcome"
            Clock.schedule_once(lambda dt: self._enter_dashboard(), 3.8)

    def _enter_dashboard(self):
        if hasattr(self, "outer_manager"):
            self.outer_manager.current = "dashboard"
            if hasattr(self, "status"):
                self.status.text = "Welcome to JyotiSangam. Online birthplace lookup is enabled."

    def _make_card(self, parent, padding=dp(14), spacing=dp(9), color=PALETTE["surface"]):
        card=BoxLayout(orientation="vertical",padding=padding,spacing=spacing,size_hint_y=None)
        with card.canvas.before:
            Color(*color)
            card.bg_shape=RoundedRectangle(pos=card.pos,size=card.size,radius=[dp(18)])
        def sync(*_):
            card.bg_shape.pos=card.pos
            card.bg_shape.size=card.size
        card.bind(pos=sync,size=sync)
        parent.add_widget(card)
        return card
    def _update_birth_details_status(self):
        """Show a simple completion count for the four shared Home birth fields."""
        if not hasattr(self, "birth_details_status"):
            return
        from core.home_dashboard_contract import birth_details_completion
        values = {
            "Name": getattr(self.fields.get("name"), "text", ""),
            "Date": getattr(self.fields.get("date"), "value", ""),
            "Time": getattr(self.fields.get("time"), "value", ""),
            "Birthplace": getattr(self.fields.get("place"), "text", ""),
        }
        completion = birth_details_completion(values)
        if completion["complete"]:
            self.birth_details_status.text = "Birth details complete • You can continue to Kundali or Reports."
            self.birth_details_status.color = (.55, .88, .68, 1)
        else:
            missing_text = ", ".join(completion["missing"])
            self.birth_details_status.text = (
                f"Birth details: {completion['completed']} of 4 completed • Still needed: {missing_text}"
            )
            self.birth_details_status.color = (.90, .78, .55, 1)

    def _clear_birth_details_prompt(self, *_):
        """Confirm clearing only the shared Home birth-profile fields."""
        body = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        body.add_widget(Label(
            text="Clear the shared name, birth date, birth time and birthplace from Home? Saved reports and exported PDFs will not be changed.",
            color=(.92,.94,1,1), halign="center", valign="middle"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title="Clear shared birth details", content=body,
                      size_hint=(.90, None), height=dp(210), auto_dismiss=True)
        cancel = Button(text="Cancel", background_normal="", background_color=(.16,.17,.32,1))
        clear = Button(text="Clear details", background_normal="", background_color=(.62,.24,.24,1))
        cancel.bind(on_press=popup.dismiss)
        clear.bind(on_press=lambda *_: (self._clear_birth_details(), popup.dismiss()))
        actions.add_widget(cancel)
        actions.add_widget(clear)
        body.add_widget(actions)
        popup.open()

    def _clear_birth_details(self):
        """Clear only the shared Home birth fields and invalidate place verification."""
        for key in ("name", "place"):
            field = self.fields.get(key)
            if field is not None:
                field.text = ""
        for key, placeholder in (("date", "Choose date    ▾"), ("time", "Choose time    ▾")):
            field = self.fields.get(key)
            if field is not None:
                field.value = ""
                field.text = placeholder
        self._birthplace_verified = None
        self._update_birth_details_status()
        if hasattr(self, "status"):
            self.status.text = "Shared birth details cleared. Saved reports and exported PDFs were not changed."

    def _save_report_language(self, _spinner, value):
        """Persist the report-language preference and synchronize both selectors."""
        language = value if value in ("English", "Bengali", "Hindi") else "English"
        try:
            self.config.set("preferences", "report_language", language)
            self.config.write()
            for selector_name in ("settings_language_spinner", "lang"):
                selector = getattr(self, selector_name, None)
                if selector is not None and selector.text != language:
                    selector.text = language
        except Exception as exc:
            if hasattr(self, "status"):
                self.status.text = "Could not save language preference: " + str(exc)[:100]

    def _set_report_history_enabled(self, _checkbox, enabled):
        """Persist the local-history choice; opting out also clears stored records."""
        enabled = bool(enabled)
        previous = bool(getattr(self, "_save_report_history", True))
        try:
            from core.report_history_preferences import apply_history_preference
            apply_history_preference(
                self.config, self._report_history_path, enabled,
            )
            self._save_report_history = enabled
            if not enabled:
                self.report_history = []
                if hasattr(self, "history_output"):
                    self.history_output.text = "Local report history is disabled."
                if hasattr(self, "status"):
                    self.status.text = "Local report history disabled and saved history cleared."
            elif hasattr(self, "status"):
                self.status.text = "New reports will be saved locally on this device."
        except Exception as exc:
            self._save_report_history = previous
            checkbox = getattr(self, "save_history_checkbox", None)
            if checkbox is not None and checkbox.active != previous:
                checkbox.active = previous
            if hasattr(self, "status"):
                self.status.text = "Could not update report-history preference: " + str(exc)[:100]

    def _reset_preferences_prompt(self, *_):
        """Confirm before restoring the supported report-language default."""
        body = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        body.add_widget(Label(
            text="Restore the default report language to English? This does not clear reports or files.",
            color=(.92,.94,1,1), halign="center", valign="middle"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title="Restore default report language", content=body,
                      size_hint=(.88, None), height=dp(190), auto_dismiss=True)
        cancel = Button(text="Cancel", background_normal="", background_color=(.16,.17,.32,1))
        reset = Button(text="Restore English", background_normal="", background_color=(.62,.24,.24,1))
        cancel.bind(on_press=popup.dismiss)
        reset.bind(on_press=lambda *_: (self._reset_preferences(), popup.dismiss()))
        actions.add_widget(cancel)
        actions.add_widget(reset)
        body.add_widget(actions)
        popup.open()

    def _reset_preferences(self):
        """Restore supported preferences without touching user reports or files."""
        try:
            self.config.set("preferences", "report_language", "English")
            self.config.write()
            self._saved_report_language = "English"
            for selector_name in ("settings_language_spinner", "lang"):
                selector = getattr(self, selector_name, None)
                if selector is not None:
                    selector.text = "English"
            if hasattr(self, "status"):
                self.status.text = "Default settings restored. Session reports and exported files were not changed."
        except Exception as exc:
            if hasattr(self, "status"):
                self.status.text = "Could not restore settings: " + str(exc)[:100]

    def _delete_exported_reports_prompt(self, *_):
        """Confirm before deleting only app-generated PDFs in private storage."""
        try:
            count = len(list_exported_reports(self.user_data_dir))
        except Exception as exc:
            self.status.text = "Could not inspect exported reports: " + str(exc)[:100]
            return
        if not count:
            self.status.text = "No JyotiSangam PDF exports are stored in app-private storage."
            return
        body = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        body.add_widget(Label(
            text=f"Delete all {count} JyotiSangam PDF export(s) stored inside this app? This cannot be undone. Files saved or shared elsewhere will not be affected.",
            color=(.92,.94,1,1), halign="center", valign="middle"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title="Delete app-private PDF exports", content=body,
                      size_hint=(.90, None), height=dp(220), auto_dismiss=True)
        cancel = Button(text="Cancel", background_normal="", background_color=(.16,.17,.32,1))
        clear = Button(text="Delete PDFs", background_normal="", background_color=(.62,.24,.24,1))
        cancel.bind(on_press=popup.dismiss)
        clear.bind(on_press=lambda *_: (self._delete_exported_reports(), popup.dismiss()))
        actions.add_widget(cancel)
        actions.add_widget(clear)
        body.add_widget(actions)
        popup.open()

    def _delete_exported_reports(self):
        """Delete app-generated PDFs without touching session history or other files."""
        try:
            deleted = delete_exported_reports(self.user_data_dir)
            if hasattr(self, "status"):
                self.status.text = f"Deleted {deleted} app-private PDF export(s). Copies saved elsewhere are not affected."
        except Exception as exc:
            if hasattr(self, "status"):
                self.status.text = "Could not delete exported PDFs: " + str(exc)[:120]

    def _show_privacy_details(self, *_):
        """Explain app-side data handling without implying control over third parties."""
        body = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(14))
        details = (
            "BIRTH DETAILS & REPORTS\\n"
            "Name, date, time and birthplace entered for a reading are used to prepare the requested reading. "
            "Report history is stored on this device in app-private storage when local history is enabled; report text and display metadata are saved, "
            "with a bounded history of up to 20 records. Disable local history to clear the saved records; you can also clear history below. "
            "PDF exports are stored separately and are not removed when report history is cleared. Clearing history does not delete PDF exports, "
            "the report-language preference is saved in app configuration, and the local-history preference is saved there too.\\n\\n"
            "BIRTHPLACE LOOKUP\\n"
            "When you explicitly search worldwide places, the typed place query is sent over HTTPS "
            "to OpenStreetMap Nominatim. The app does not request GPS or use device location. "
            "The lookup provider operates under its own privacy and retention policy.\\n\\n"
            "FILES & PERMISSIONS\\n"
            "PDF exports are saved only when you request an export, inside this app's private storage. "
            "You can delete those app-private PDFs from Settings. Copies you save or share elsewhere are "
            "outside this app's deletion control. Do not share exported reports unless you intend to disclose their contents.\\n\\n"
            "NETWORK & DEVICE DATA\\n"
            "Birthplace search sends the place text to OpenStreetMap Nominatim over HTTPS. Timezone lookup "
            "may send the selected coordinates to Open-Meteo over HTTPS when no offline timezone polygon "
            "database is available. An internet reachability check may contact Google's connectivity-check "
            "endpoint. These providers apply their own policies. The app requests Internet/network-state "
            "permissions, not GPS location permission."
        )
        body.add_widget(Label(
            text=details, color=(.88,.91,.98,1), font_size="11sp",
            size_hint_y=1, halign="left", valign="top",
        ))
        close = Button(text="Close", size_hint_y=None, height=dp(44),
                       background_normal="", background_color=(.88,.70,.39,1),
                       color=(.08,.08,.12,1), bold=True)
        popup = Popup(title="Privacy & data handling", content=body,
                      size_hint=(.94,.82), auto_dismiss=True,
                      separator_color=(.88,.70,.39,1))
        close.bind(on_press=popup.dismiss)
        body.add_widget(close)
        popup.open()

    def _clear_session_history_prompt(self, *_):
        """Ask before clearing the in-memory report history."""
        body = BoxLayout(orientation="vertical", spacing=dp(12), padding=dp(14))
        body.add_widget(Label(text="Clear all saved reports stored on this device? This cannot be undone.",
                              color=(.92,.94,1,1), halign="center", valign="middle"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title="Clear session report history", content=body,
                      size_hint=(.88, None), height=dp(190), auto_dismiss=True)
        cancel = Button(text="Cancel", background_normal="", background_color=(.16,.17,.32,1))
        clear = Button(text="Clear history", background_normal="", background_color=(.62,.24,.24,1))
        cancel.bind(on_press=popup.dismiss)
        clear.bind(on_press=lambda *_: (self._clear_session_history(), popup.dismiss()))
        actions.add_widget(cancel)
        actions.add_widget(clear)
        body.add_widget(actions)
        popup.open()

    def _clear_session_history(self):
        """Clear in-memory and app-private persisted report history."""
        self.report_history = []
        try:
            from core.report_history_store import clear_history
            clear_history(self._report_history_path)
        except Exception as exc:
            if hasattr(self, "status"):
                self.status.text = "History cleared in memory; saved history cleanup failed: " + str(exc)[:100]
            return
        if hasattr(self, "history_output"):
            self.history_output.text = "No saved reports are stored on this device."
        if hasattr(self, "status"):
            self.status.text = "Local report history cleared."

    def _switch_screen(self, name, *_):
        self._update_birth_details_status()
        if name != "report":
            self._kundali_mode_requested = False
        self.screen_manager.current=name
        for key,button in self.nav_buttons.items():
            button.background_color=(.88,.70,.39,1) if key==name else (.16,.17,.32,1)
    def _add_brand_intro(self, parent):
        card=self._make_card(parent,color=(.16,.12,.30,1))
        title=Label(text="[b][color=F5D88B]Your life, viewed as one connected picture[/color][/b]",
                    markup=True,font_size="16sp",size_hint_y=None,height=dp(42),halign="center",valign="middle")
        title.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        body=Label(text="Astrology • Numerology • Palmistry — connected insights, clear forecasts and practical guidance in one premium experience.",
                   color=(.82,.87,.96,1),font_size="11sp",size_hint_y=None,height=dp(48),halign="center",valign="middle")
        body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        body.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(6)))
        card.add_widget(title); card.add_widget(body); card.height=dp(112)
        return card

    def _build_info_dashboard(self, name, title, subtitle, sections, action=None):
        screen=Screen(name=name)
        add_dashamahavidya_watermark(screen)
        outer=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        self._add_brand_intro(outer)
        scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        content=BoxLayout(orientation="vertical",spacing=dp(11),size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        intro=self._make_card(content,color=(.16,.12,.30,1))
        intro.add_widget(Label(text="[b][color=F5D88B]"+title+"[/color][/b]",markup=True,
                               font_size="16sp",size_hint_y=None,height=dp(30),halign="left"))
        intro_body=Label(text=subtitle,color=(.82,.87,.96,1),font_size="12sp",
                             size_hint_y=None,height=dp(46),halign="left",valign="middle")
        intro_body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        intro_body.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(8)))
        intro.add_widget(intro_body)
        intro.bind(minimum_height=intro.setter("height"))
        intro.height=dp(100)
        for heading,description in sections:
            card=self._make_card(content,color=(.10,.09,.21,1))
            card.add_widget(Label(text="[b][color=F5D88B]"+heading+"[/color][/b]",markup=True,
                                  size_hint_y=None,height=dp(27),font_size="13sp",halign="left"))
            # Android's Kivy/SDL provider does not shape Indic conjuncts reliably.
            # Render mixed-script settings copy through native Android TextView.
            body = None
            try:
                from kivy.utils import platform
                if platform == "android":
                    from core.android_text_renderer import render_android_text_bitmap
                    native_dir = os.path.join(self.user_data_dir, "native_text")
                    os.makedirs(native_dir, exist_ok=True)
                    safe_key = "".join(ch for ch in name + "_" + heading if ch.isalnum())[:48]
                    native_path = os.path.join(native_dir, safe_key + ".png")
                    native_height = render_android_text_bitmap(
                        description, native_path, max(240, int(Window.width - dp(76))),
                        font_size_sp=12, text_color="#DCE6F7",
                        script_font_overrides={
                            "Bengali": "NotoSansBengaliUI.ttf",
                            "Devanagari": "NotoSansDevanagariUI.ttf",
                        },
                    )
                    body = Image(source=native_path, size_hint_y=None,
                                 height=max(dp(40), native_height), allow_stretch=True,
                                 keep_ratio=True)
            except Exception as exc:
                print("JYOTISANGAM_SETTINGS_NATIVE_TEXT_FALLBACK: " + str(exc), flush=True)
            if body is None:
                body = Label(text=description, markup=False,
                             color=(.86,.90,.97,1), font_size="12sp",
                             size_hint_y=None, height=dp(48), halign="left", valign="top",
                             font_name="JyotiLatin")
                body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
                body.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(8)))
            card.add_widget(body)
            card.bind(minimum_height=card.setter("height"))
            card.height=dp(118)
        if name == "settings":
            settings_card = self._make_card(content, color=(.10,.09,.21,1))
            settings_card.add_widget(Label(
                text="[b][color=F5D88B]DEFAULT REPORT LANGUAGE[/color][/b]",
                markup=True, size_hint_y=None, height=dp(28), halign="left"))
            settings_card.add_widget(Label(
                text="Choose the language preselected whenever you open the report workflow. The choice is saved on this device.",
                color=(.84,.89,.97,1), font_size="11sp", size_hint_y=None,
                height=dp(46), halign="left", valign="middle"))
            self.settings_language_spinner = Spinner(
                text=getattr(self, "_saved_report_language", "English"),
                values=("English", "Bengali", "Hindi"), size_hint_y=None,
                height=dp(44), background_normal="",
                background_color=(.16,.17,.32,1), color=(1,1,1,1))
            self.settings_language_spinner.bind(text=self._save_report_language)
            settings_card.add_widget(self.settings_language_spinner)
            settings_card.height = dp(150)
            history_preference_card = self._make_card(content, color=(.10,.09,.21,1))
            history_preference_card.add_widget(Label(
                text="[b][color=F5D88B]LOCAL REPORT HISTORY[/color][/b]",
                markup=True, size_hint_y=None, height=dp(28), halign="left"))
            history_preference_card.add_widget(Label(
                text="Choose whether generated reports are retained on this device in app-private storage. This setting does not upload reports or control copies exported elsewhere.",
                color=(.84,.89,.97,1), font_size="11sp", size_hint_y=None,
                height=dp(52), halign="left", valign="middle"))
            history_toggle_row = BoxLayout(orientation="horizontal", size_hint_y=None,
                                           height=dp(46), spacing=dp(8))
            self.save_history_checkbox = CheckBox(
                active=self._save_report_history, size_hint=(None, None),
                size=(dp(44), dp(44)))
            self.save_history_checkbox.bind(active=self._set_report_history_enabled)
            history_toggle_row.add_widget(self.save_history_checkbox)
            history_toggle_row.add_widget(Label(
                text="Save report history on this device",
                color=(.90,.92,.98,1), font_size="12sp", halign="left"))
            history_preference_card.add_widget(history_toggle_row)
            history_preference_card.height = dp(138)
            privacy_card = self._make_card(content, color=(.10,.09,.21,1))
            privacy_card.add_widget(Label(
                text="[b][color=F5D88B]SESSION PRIVACY[/color][/b]",
                markup=True, size_hint_y=None, height=dp(28), halign="left"))
            privacy_card.add_widget(Label(
                text="When local report history is enabled, report text and display metadata are stored on this device in app-private storage (up to 20 records). Turn the setting off to clear saved history, or use Clear local report history below. PDF exports are stored separately and are not deleted when history is cleared.",
                color=(.84,.89,.97,1), font_size="11sp", size_hint_y=None,
                height=dp(52), halign="left", valign="middle"))
            clear_history = Button(text="Clear local report history",
                                   size_hint_y=None, height=dp(46),
                                   background_normal="", background_color=(.52,.22,.24,1),
                                   color=(1,1,1,1), bold=True)
            clear_history.bind(on_press=self._clear_session_history_prompt)
            privacy_card.add_widget(clear_history)
            delete_exports = Button(text="Delete app-private PDF exports",
                                    size_hint_y=None, height=dp(46),
                                    background_normal="", background_color=(.52,.22,.24,1),
                                    color=(1,1,1,1), bold=True)
            delete_exports.bind(on_press=self._delete_exported_reports_prompt)
            privacy_card.add_widget(delete_exports)
            privacy_details = Button(
                text="View privacy and data handling details",
                size_hint_y=None, height=dp(44),
                background_normal="", background_color=(.22,.30,.48,1),
                color=(1,1,1,1), bold=True,
            )
            privacy_details.bind(on_press=self._show_privacy_details)
            privacy_card.add_widget(privacy_details)
            reset_preferences = Button(
                text="Restore default report language",
                size_hint_y=None, height=dp(44),
                background_normal="", background_color=(.22,.30,.48,1),
                color=(1,1,1,1), bold=True,
            )
            reset_preferences.bind(on_press=self._reset_preferences_prompt)
            privacy_card.add_widget(reset_preferences)
            privacy_card.height = dp(306)
        if name == "palm_observations":
            from core.comparative_readings import PALM_FEATURES
            self.palm_fields = {"left": {}, "right": {}}
            palm_card = self._make_card(content, color=(.10,.09,.21,1))
            palm_card.add_widget(Label(text="[b][color=F5D88B]GUIDED HAND OBSERVATIONS[/color][/b]",
                                       markup=True, size_hint_y=None, height=dp(30), halign="left"))
            palm_card.add_widget(Label(text="Record clearly observed features for BOTH hands. Optional photo diagnostics assess exposure, sharpness and crease-like texture; named line identification still requires your confirmation.",
                                       color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None, height=dp(48),
                                       halign="left", valign="middle"))
            for hand, heading in (("left", "LEFT HAND"), ("right", "RIGHT HAND")):
                palm_card.add_widget(Label(text="[b][color=F5D88B]"+heading+"[/color][/b]",
                                           markup=True, size_hint_y=None, height=dp(26), halign="left"))
                hand_grid = GridLayout(cols=2, spacing=dp(5), size_hint_y=None,
                                       row_default_height=dp(40), row_force_default=True)
                hand_grid.bind(minimum_height=hand_grid.setter("height"))
                features = [key for key in PALM_FEATURES if key != "mounts"]
                for feature in features:
                    hand_grid.add_widget(Label(text=feature.replace("_", " ").title(),
                                               color=(.88,.91,.98,1), font_size="10sp",
                                               halign="left", valign="middle"))
                    choices = PALM_FEATURES[feature]
                    initial = "not_assessed" if feature.startswith(("mount_", "fingerprint_")) else "not_observed"
                    selector = Spinner(text=initial, values=choices, size_hint_y=None,
                                       height=dp(40), font_size="10sp",
                                       background_normal="", background_color=(.16,.17,.32,1),
                                       color=(1,1,1,1))
                    self.palm_fields[hand][feature] = selector
                    hand_grid.add_widget(selector)
                for feature in ("palm_length_width_ratio", "middle_finger_palm_ratio",
                                "index_ring_ratio", "thumb_length_palm_ratio",
                                "finger_spread_degrees"):
                    hand_grid.add_widget(Label(text=feature.replace("_", " ").title() + " (optional)",
                                               color=(.88,.91,.98,1), font_size="10sp",
                                               halign="left", valign="middle"))
                    field = TextInput(text="", hint_text="Measured value", multiline=False,
                                      size_hint_y=None, height=dp(40), font_size="11sp",
                                      background_normal="", background_active="",
                                      background_color=(.16,.17,.32,1),
                                      foreground_color=(1,1,1,1))
                    self.palm_fields[hand][feature] = field
                    hand_grid.add_widget(field)
                palm_card.add_widget(hand_grid)
            palm_card.height = dp(2800)
        if name == "palm_observations":
            button=Button(text="Return to Reports", size_hint_y=None, height=dp(48),
                          background_normal="", background_color=(.88,.70,.39,1),
                          color=(.08,.08,.12,1), bold=True)
            button.bind(on_press=lambda *_: self._switch_screen("report"))
            content.add_widget(button)
        elif action:
            button=Button(text=action[0],size_hint_y=None,height=dp(48),background_normal="",
                          background_color=(.88,.70,.39,1),color=(.08,.08,.12,1),bold=True)
            button.bind(on_press=lambda instance,target=action[1]:self._switch_screen(target))
            content.add_widget(button)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        self.screen_manager.add_widget(screen)
    def _build_matching_dashboard(self):
        """Dedicated bride/groom workflow for validated Ashtakoota scoring."""
        screen = Screen(name="matching")
        add_dashamahavidya_watermark(screen)
        outer = BoxLayout(orientation="vertical", spacing=dp(8), padding=[dp(2), dp(4)])
        self._add_brand_intro(outer)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None,
                            padding=[dp(6), dp(8)])
        content.bind(minimum_height=content.setter("height"))
        intro = self._make_card(content, color=(.16,.12,.30,1))
        intro.add_widget(Label(
            text="[b][color=F5D88B]HOROSCOPE MATCHING • GUNA MILAN[/color][/b]",
            markup=True, size_hint_y=None, height=dp(34), font_size="15sp"))
        intro.add_widget(Label(
            text="Enter both birth profiles separately and verify each birthplace. The result combines the eight Ashtakoota factors with separately labelled Manglik, Rajju, Vedha, Mahendra, Stree Deergha and D1/D9 seventh-house assessments. Review each convention and limitation; this is cultural guidance, not a decision rule.",
            color=(.86,.90,.97,1), font_size="11sp", size_hint_y=None,
            height=dp(62), halign="left", valign="middle"))
        intro.height = dp(112)
        self.matching_fields = {"bride": {}, "groom": {}}
        self.matching_place_selections = {"bride": None, "groom": None}
        for role, heading in (("bride", "BRIDE DETAILS"), ("groom", "GROOM DETAILS")):
            card = self._make_card(content, color=(.10,.09,.21,1))
            card.add_widget(Label(
                text="[b][color=F5D88B]" + heading + "[/color][/b]",
                markup=True, size_hint_y=None, height=dp(30), font_size="13sp",
                halign="left"))
            for key, hint in (("name", "Name (optional)"), ("date", "Birth date • YYYY-MM-DD"),
                              ("time", "Local birth time • HH:MM or HH:MM:SS"),
                              ("place", "Birthplace • City, State, Country")):
                if key == "date":
                    field = BirthDateSelector()
                elif key == "time":
                    field = BirthTimeSelector()
                else:
                    field = TextInput(
                        text="", hint_text=hint, multiline=False, write_tab=False,
                        readonly=(key == "place"),
                        size_hint_y=None, height=dp(44), font_size="12sp",
                        background_normal="", background_active="",
                        background_color=(.16,.17,.32,1),
                        foreground_color=(1,1,1,1), cursor_color=(.98,.82,.48,1),
                        padding=[dp(9),dp(11)])
                self.matching_fields[role][key] = field
                card.add_widget(field)
            picker = BirthplaceSelector(
                on_place_selected=lambda place, selected_role=role:
                    self._matching_place_text_changed(selected_role, place),
                on_verified_place_selected=lambda candidate, selected_role=role:
                    self._matching_place_verified(selected_role, candidate))
            self.matching_fields[role]["picker"] = picker
            choose = Button(
                text="Find and select exact birthplace",
                size_hint_y=None, height=dp(42), font_size="11sp",
                background_normal="", background_color=(.20,.31,.47,1),
                color=(1,1,1,1))
            choose.bind(on_press=lambda _button, selected_role=role:
                self.matching_fields[selected_role]["picker"].open_options(
                    initial_query=self.matching_fields[selected_role]["place"].text.strip()))
            card.add_widget(choose)
            card.bind(minimum_height=card.setter("height"))
            card.height = dp(290)
        self.matching_status = Label(
            text="Both birthplaces must be explicitly selected and verified.",
            color=(.88,.80,.61,1), size_hint_y=None, height=dp(48),
            font_size="11sp", halign="left", valign="middle")
        self.matching_status.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        content.add_widget(self.matching_status)
        self.matching_calculate_button = Button(
            text="Calculate Ashtakoota / Guna Milan",
            size_hint_y=None, height=dp(50), background_normal="",
            background_color=(.88,.70,.39,1), color=(.08,.08,.12,1),
            bold=True, font_size="12sp")
        self.matching_calculate_button.bind(on_press=self._calculate_matching)
        content.add_widget(self.matching_calculate_button)
        result_card = self._make_card(content, color=(.10,.09,.21,1))
        result_card.add_widget(Label(
            text="[b][color=F5D88B]MATCHING RESULT[/color][/b]",
            markup=True, size_hint_y=None, height=dp(30), halign="left"))
        result_scroll = ScrollView(do_scroll_x=False, size_hint_y=None, height=dp(440))
        self.matching_output = Label(
            text="The eight-factor score and explanations will appear here after calculation.",
            color=(.93,.95,1,1), size_hint_y=None, halign="left", valign="top",
            font_size="11sp", font_name="JyotiLatin", padding=(dp(8),dp(8)))
        self.matching_output.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w-dp(16)),None)))
        self.matching_output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(20)))
        result_scroll.add_widget(self.matching_output)
        result_card.add_widget(result_scroll)
        result_card.height = dp(490)
        self.matching_save_button = Button(
            text="Save Matching Result to Local Report History",
            size_hint_y=None, height=dp(46), background_normal="",
            background_color=(.20,.31,.47,1), color=(1,1,1,1),
            disabled=True, font_size="11sp")
        self.matching_save_button.bind(on_press=self._save_matching_result)
        content.add_widget(self.matching_save_button)
        note = Label(
            text="Implemented in this stage: Ashtakoota, Manglik/Kuja placement review, Rajju, Vedha, Mahendra and Stree Deergha Porutham, plus descriptive D1/D9 seventh-house comparison. Advanced aspect-based synthesis and eighth-house analysis remain outside this stage. The score is traditional cultural guidance, not a scientific prediction or a marriage decision.",
            color=(.78,.84,.94,1), size_hint_y=None, height=dp(74),
            font_size="10sp", halign="left", valign="middle")
        note.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        content.add_widget(note)
        back = Button(text="Return to Home", size_hint_y=None, height=dp(44),
                      background_normal="", background_color=(.16,.17,.32,1))
        back.bind(on_press=lambda *_: self._switch_screen("home"))
        content.add_widget(back)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        self.screen_manager.add_widget(screen)

    def _matching_place_text_changed(self, role, place):
        """Resolve a selected local Census settlement for the matching profile."""
        field = self.matching_fields[role]["place"]
        label = str(place or "").strip()
        field.text = label
        self.matching_place_selections[role] = None
        if len(label) < 3:
            self.matching_status.text = "Select a birthplace using at least 3 characters."
            return
        self.matching_status.text = role.title() + " birthplace selected; confirming coordinates…"

        def worker():
            try:
                from core.places import geocode
                lat, lon, _resolved = geocode(label)
                candidate = {
                    "display_name": label, "lat": float(lat), "lon": float(lon),
                    "category": "census_settlement",
                    "type": "Indian Census town/village",
                }
                def accept(_dt):
                    if self.matching_fields[role]["place"].text.strip() != label:
                        return
                    self._matching_place_verified(role, candidate)
                Clock.schedule_once(accept, 0)
            except Exception as exc:
                message = str(exc)[:140]
                Clock.schedule_once(
                    lambda _dt: setattr(
                        self.matching_status, "text",
                        role.title() + " birthplace coordinate verification failed: " + message
                        + " Choose a worldwide result or provide exact coordinates.",
                    ), 0,
                )

        threading.Thread(target=worker, daemon=True).start()

    def _matching_place_verified(self, role, candidate):
        label = str(candidate.get("display_name", "")).strip()
        if not label:
            self.matching_status.text = "The selected birthplace has no readable name. Search again."
            return
        self.matching_fields[role]["place"].text = label
        self.matching_place_selections[role] = {
            "display_name": label, "lat": float(candidate["lat"]),
            "lon": float(candidate["lon"]),
            "category": str(candidate.get("category", ""))[:80],
            "type": str(candidate.get("type", ""))[:80],
        }
        self.matching_status.text = role.title() + " birthplace verified: " + label[:130]

    def _calculate_matching(self, *_):
        profiles = {}
        for role in ("bride", "groom"):
            fields = self.matching_fields[role]
            place = fields["place"].text.strip()
            selected = self.matching_place_selections.get(role)
            if not selected or selected.get("display_name") != place:
                self.matching_status.text = "Please verify and select the exact " + role + " birthplace before calculation."
                return
            profiles[role] = {
                "name": fields["name"].text.strip(),
                "date": fields["date"].value.strip(),
                "time": fields["time"].value.strip(),
                "place": place, "latitude": selected["lat"],
                "longitude": selected["lon"], "timezone_id": "",
            }
        self.matching_calculate_button.disabled = True
        self.matching_save_button.disabled = True
        self.matching_status.text = "Validating both profiles, resolving historical timezones and calculating charts…"

        def worker():
            try:
                from core.places import resolve_timezone_id, local_to_utc
                prepared = {}
                for role in ("bride", "groom"):
                    profile = dict(profiles[role])
                    profile["timezone_id"] = resolve_timezone_id(
                        profile["latitude"], profile["longitude"])
                    prepared[role] = profile
                pair = validate_matching_inputs(prepared["bride"], prepared["groom"])
                charts = {}
                for role in ("bride", "groom"):
                    profile = pair[role]
                    utc = local_to_utc(
                        profile["date"], profile["time"], profile["latitude"],
                        profile["longitude"], profile["place"],
                        timezone_id=profile["timezone_id"])
                    charts[role] = calculate_chart(
                        utc, profile["latitude"], profile["longitude"])
                result = calculate_ashtakoota(charts["bride"], charts["groom"])
                manglik = compare_manglik_charts(charts["bride"], charts["groom"])
                rajju = assess_rajju_pair(charts["bride"], charts["groom"])
                vedha = assess_vedha_pair(charts["bride"], charts["groom"])
                mahendra = assess_mahendra_pair(charts["bride"], charts["groom"])
                stree_deergha = assess_stree_deergha_pair(charts["bride"], charts["groom"])
                seventh_navamsa = assess_seventh_house_navamsa_pair(charts["bride"], charts["groom"])
                summary = format_ashtakoota_summary(result, manglik=manglik, rajju=rajju, vedha=vedha, mahendra=mahendra, stree_deergha=stree_deergha, seventh_navamsa=seventh_navamsa)
                Clock.schedule_once(lambda _dt, value=summary: self._matching_ready(value), 0)
            except Exception as exc:
                message = type(exc).__name__ + ": " + str(exc)
                Clock.schedule_once(lambda _dt, value=message: self._matching_failed(value), 0)

        threading.Thread(target=worker, daemon=True).start()

    def _matching_ready(self, summary):
        self.matching_calculate_button.disabled = False
        self.matching_save_button.disabled = not bool(str(summary).strip())
        self.matching_output.text = summary
        self.matching_status.text = "Guna Milan calculation complete. Review all factors, exceptions and limitations below."
        self.status.text = "Horoscope Matching result ready."

    def _matching_failed(self, message):
        self.matching_calculate_button.disabled = False
        self.matching_save_button.disabled = True
        self.matching_status.text = "Could not calculate matching: " + message[:220]
        self.status.text = "Horoscope Matching calculation needs corrected birth details or place selection."

    def _save_matching_result(self, *_):
        """Save a completed matching result using the existing local-history preference."""
        if not getattr(self, "_save_report_history", False):
            self.status.text = "Local report history is disabled. Enable it in Settings to save this result."
            return
        summary = str(getattr(self.matching_output, "text", "") or "").strip()
        if not summary:
            self.status.text = "Calculate a matching result before saving it."
            return
        previous = list(self.report_history)
        self.report_history.insert(0, {
            "name": "Horoscope Matching",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "text": summary,
        })
        del self.report_history[20:]
        try:
            from core.report_history_store import save_history
            save_history(self._report_history_path, self.report_history)
            self.status.text = "Horoscope Matching result saved to this device's local report history."
        except Exception as exc:
            self.report_history = previous
            self.status.text = "Matching result remains on screen; local save failed: " + str(exc)[:100]

    def _build_remedy_dashboard(self):
        """Dedicated reference dashboard for traditional Yantras and Mantras."""
        screen = Screen(name="remedy")
        add_dashamahavidya_watermark(screen)
        outer = BoxLayout(orientation="vertical", spacing=dp(8), padding=[dp(2), dp(4)])
        self._add_brand_intro(outer)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        content = BoxLayout(orientation="vertical", spacing=dp(12), size_hint_y=None,
                            padding=[dp(6), dp(8)])
        content.bind(minimum_height=content.setter("height"))
        intro = self._make_card(content, color=(.16,.12,.30,1))
        intro.add_widget(Label(
            text="[b][color=F5D88B]REMEDY: YANTRA AND MANTRA[/color][/b]",
            markup=True, size_hint_y=None, height=dp(38), font_size="16sp"))
        intro.add_widget(Label(
            text="Explore traditional devotional diagrams and sacred recitations, with their customary purposes, uses and respectful practice guidance.",
            color=(.86,.90,.97,1), font_size="12sp", size_hint_y=None,
            height=dp(68), halign="left", valign="middle"))
        intro.height = dp(126)
        for label, description, key in (
            ("All Yantras list", "Browse all 12 Yantras with a geometric study diagram, purpose, traditional usage and performing process.", "yantra"),
            ("All Mantras list", "Browse exactly three presentations in order: Sanskrit original, Bengali-script transcription and English Roman transliteration; then purpose, traditional usage and chanting process, plus the 3×4 classification table.", "mantra"),
        ):
            card = self._make_card(content, color=(.10,.09,.21,1))
            card.add_widget(Label(text="[b][color=F5D88B]" + label.upper() + "[/color][/b]",
                                  markup=True, size_hint_y=None, height=dp(30),
                                  font_size="14sp", halign="left"))
            body = Label(text=description, color=(.84,.89,.97,1), font_size="12sp",
                         size_hint_y=None, height=dp(58), halign="left", valign="middle")
            body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
            card.add_widget(body)
            button = Button(text=label, size_hint_y=None, height=dp(50),
                            background_normal="", background_color=(.88,.70,.39,1),
                            color=(.08,.08,.12,1), bold=True)
            button.bind(on_press=lambda _button, kind=key: self._open_remedy_catalog(kind))
            card.add_widget(button)
            card.bind(minimum_height=card.setter("height"))
            card.height = dp(150)
        note = self._make_card(content, color=(.16,.12,.30,1))
        note.add_widget(Label(
            text="TRADITION AND RESPONSIBLE USE", color=(.96,.84,.55,1),
            size_hint_y=None, height=dp(28), font_size="12sp", bold=True))
        note.add_widget(Label(
            text="This is a curated reference, not an exhaustive catalogue of every regional or lineage-specific form. Spellings, pronunciation, ritual rules and procedures can differ. Advanced tantric rites and formal yantra installation should be learned from a qualified tradition-holder. These practices are spiritual and cultural guidance, not guaranteed outcomes or medical, legal or financial treatment.",
            color=(.84,.89,.97,1), font_size="11sp", size_hint_y=None,
            height=dp(112), halign="left", valign="middle"))
        note.height = dp(150)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        self.screen_manager.add_widget(screen)

    def _open_remedy_catalog(self, kind):
        """Open a scrollable, readable catalogue without leaving the dashboard."""
        if kind == "exhaustive":
            self._open_exhaustive_mantra_table()
            return
        is_mantra = kind == "mantra"
        entries = MANTRAS if is_mantra else YANTRAS
        title = "All Mantras list" if is_mantra else "All Yantras list"
        panel = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        listing = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        listing.bind(minimum_height=listing.setter("height"))
        catalog_cards = []
        search = TextInput(
            hint_text="Search by name, purpose or traditional usage",
            multiline=False, size_hint_y=None, height=dp(44), font_size="12sp",
            background_normal="", background_active="",
            background_color=(.16,.17,.32,1), foreground_color=(1,1,1,1),
            cursor_color=(.98,.82,.48,1), padding=[dp(10),dp(11)],
        )
        panel.add_widget(search)
        for index, entry in enumerate(entries, 1):
            card = self._make_card(listing, padding=dp(12), spacing=dp(7),
                                   color=(.10,.09,.21,1))
            catalog_cards.append((card, entry))
            card.add_widget(Label(
                text="[b][color=F5D88B]" + str(index) + ". " + entry["name"] + "[/color][/b]",
                markup=True, size_hint_y=None, height=dp(34), font_size="14sp",
                halign="left", valign="middle"))
            if is_mantra:
                # Mantra display is script transcription only: Sanskrit source,
                # the same text in Bengali script, then reviewed Roman text.
                mantra_bengali = entry.get("bengali") or transcribe_sanskrit_to_bengali(entry["sanskrit"])
                for label, value, key, font in (
                    ("SANSKRIT (DEVANAGARI)", entry["sanskrit"], "sanskrit", "JyotiSanskrit"),
                    ("বাংলা (BENGALI SCRIPT TRANSCRIPTION)", mantra_bengali, "bengali", "JyotiBengali"),
                    ("ENGLISH ROMAN TRANSLITERATION", entry["roman"], "roman", "JyotiLatin"),
                ):
                    card.add_widget(Label(
                        text="[b][color=E8C879]" + label + "[/color][/b]",
                        markup=True, size_hint_y=None, height=dp(24),
                        font_size="11sp", font_name=font, halign="left"))
                    # Render Sanskrit and Bengali with Android TextView/HarfBuzz
                    # so vowel signs, conjuncts and dependent marks remain shaped
                    # as one script run instead of relying on Kivy's basic Label.
                    script = _welcome_script_widget(
                        self, value,
                        "remedy_" + str(index) + "_" + key,
                        14, None, "F8F2E0", font,
                    )
                    script.size_hint_x = 1
                    card.add_widget(script)
            else:
                diagram = YANTRA_DIAGRAMS.get(entry["name"])
                if diagram:
                    card.add_widget(Label(text="[b][color=E8C879]TRADITIONAL GEOMETRIC STUDY DIAGRAM[/color][/b]", markup=True, size_hint_y=None, height=dp(24), font_size="10sp", halign="center"))
                    card.add_widget(Label(text=diagram, color=(.96,.82,.48,1), font_name="DejaVuSansMono", font_size="13sp", size_hint_y=None, height=dp(150), halign="center", valign="middle"))
                    card.add_widget(Label(text="Stylised educational schematic; not a consecrated or lineage-specific ritual drawing.", color=(.68,.73,.83,1), font_size="9sp", size_hint_y=None, height=dp(30), halign="center"))
            for label, key in (("PURPOSE", "purpose"), ("TRADITIONAL USAGE", "use"),
                               (("CHANTING PROCESS" if is_mantra else "PERFORMING PROCESS"), "process")):
                card.add_widget(Label(
                    text="[b][color=E8C879]" + label + "[/color][/b]",
                    markup=True, size_hint_y=None, height=dp(24),
                    font_size="11sp", halign="left"))
                body = Label(text=entry[key], color=(.86,.90,.97,1),
                             font_size="12sp", size_hint_y=None, halign="left",
                             valign="middle")
                body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
                body.bind(texture_size=lambda inst,size:setattr(inst,"height",max(dp(38),size[1]+dp(8))))
                card.add_widget(body)
            card.bind(minimum_height=card.setter("height"))
            card.height = dp(160)
        empty_state = Label(
            text="", color=(.84,.89,.97,1), font_size="12sp",
            size_hint_y=None, height=dp(64), halign="center", valign="middle")
        empty_state.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))

        def filter_catalog(_field, query):
            matched = search_remedy_entries(
                query,
                [entry for _, entry in catalog_cards] if not is_mantra else [],
                [entry for _, entry in catalog_cards] if is_mantra else [],
            )
            visible_ids = {
                id(entry) for entry in (
                    matched["mantras"] if is_mantra else matched["yantras"]
                )
            }
            listing.clear_widgets()
            visible_count = 0
            for catalog_card, entry in catalog_cards:
                if id(entry) in visible_ids:
                    listing.add_widget(catalog_card)
                    visible_count += 1
            if not visible_count:
                empty_state.text = (
                    "No Mantras match this search." if is_mantra
                    else "No Yantras match this search."
                )
                listing.add_widget(empty_state)

        search.bind(text=filter_catalog)
        scroll.add_widget(listing)
        panel.add_widget(scroll)
        if is_mantra:
            table_button = Button(
                text="View 3×4 Mantra Classification Table",
                size_hint_y=None, height=dp(46), background_normal="",
                background_color=(.88,.70,.39,1), color=(.08,.08,.12,1), bold=True)
            table_button.bind(on_release=lambda *_: self._open_exhaustive_mantra_table())
            panel.add_widget(table_button)
        popup = Popup(title=title, content=panel, size_hint=(.96,.90),
                      auto_dismiss=True, separator_color=(.88,.70,.39,1))
        popup.open()

    def _open_exhaustive_mantra_table(self):
        """Show the requested three-by-four mantra classification as a readable table."""
        panel = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        intro = Label(
            text="VAIDIKA: From the Ṛg, Yajur, Sāma and Atharva Vedas; recitation may require exact chandas (meter) and svara (pitch accent), as in the Gāyatrī and Puruṣa Sūkta.\n\nTĀNTRIKA: Rooted in Āgamas and Tantras; may use bīja syllables, dīkṣā, and specific yantra and mudrā practices under lineage guidance.\n\nPAURĀṆIKA: Drawn from Purāṇas and Epics; commonly devotional name-mantras and prayers, often without Vedic pitch rules (for example, Oṃ Namo Nārāyaṇāya).\n\nThe 12 rows below cross these three streams with four applied purposes; this is a comparative framework, not an inventory of every mantra.",
            color=(.88,.90,.96,1), font_size="11sp", size_hint_y=None,
            height=dp(150), halign="left", valign="middle")
        intro.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        panel.add_widget(intro)

        table_scroll = ScrollView(do_scroll_y=True, do_scroll_x=True,
                                  size_hint_y=1, bar_width=dp(4))
        table = GridLayout(cols=3, size_hint=(None,None), width=dp(694),
                           spacing=dp(1), padding=dp(1),
                           row_default_height=dp(92), row_force_default=False)
        table.bind(minimum_height=table.setter("height"))
        widths = (dp(155), dp(175), dp(360))

        def add_cell(value, width, header=False):
            cell = Label(
                text=("[b]" + value + "[/b]") if header else value,
                markup=header, color=(.10,.09,.16,1) if header else (.94,.94,.97,1),
                font_size="11sp" if not header else "12sp",
                size_hint=(None,None), width=width, height=dp(54) if header else dp(92),
                halign="left", valign="middle" if header else "top",
                padding=(dp(8),dp(8)))
            cell.text_size = (max(1,width-dp(16)),None)
            if not header:
                cell.bind(texture_size=lambda inst,size:setattr(
                    inst,"height",max(dp(92),size[1]+dp(16))))
            with cell.canvas.before:
                Color(*( (0.88,.70,.39,1) if header else (.13,.12,.24,1) ))
                cell._remedy_bg = RoundedRectangle(pos=cell.pos, size=cell.size,
                                                   radius=[dp(3)])
            cell.bind(pos=lambda inst,_:setattr(inst._remedy_bg,"pos",inst.pos),
                      size=lambda inst,_:setattr(inst._remedy_bg,"size",inst.size))
            table.add_widget(cell)

        for heading, width in zip(("CATEGORY", "PURPOSE", "MANTRA EXAMPLES & REFERENCE NOTES"), widths):
            add_cell(heading, width, header=True)
        for entry in EXHAUSTIVE_MANTRA_TYPES:
            add_cell(entry["category"], widths[0])
            add_cell(entry["purpose"], widths[1])
            add_cell("REPRESENTATIVE MANTRAS\n" + entry["examples"] + "\n\nSCOPE\n" + entry["scope"] + "\n\nPRACTICE NOTES\n" + entry["procedure"], widths[2])

        table_scroll.add_widget(table)
        panel.add_widget(table_scroll)
        note = Label(
            text="Important distinctions: Ṣaṭkarma (Śānti, Vaśīkaraṇa, Stambhana, Vidveṣaṇa, Uccāṭana and Māraṇa) is chiefly a specialised Tantric classification, not a standard Vedic or Paurāṇika grouping. Those two rows are included for comparison, not as claims of canonical practice. No coercive or destructive ritual instructions are provided. Dīkṣā, mantra selection, svara, chandas, nyāsa, mudrā and other rules vary by text and lineage; seek qualified guidance. Spiritual practices do not guarantee outcomes or replace medical, legal or financial care.",
            color=(.87,.89,.94,1), font_size="11sp", size_hint_y=None,
            height=dp(190), halign="left", valign="top")
        note.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        panel.add_widget(note)
        popup = Popup(title="Exhaustive all Types of Mantras", content=panel,
                      size_hint=(.98,.92), auto_dismiss=True,
                      separator_color=(.88,.70,.39,1))
        popup.open()

    def _build_kundali_dashboard(self):
        """Dedicated entry point for the eight-section birth-chart report."""
        screen = Screen(name="kundali")
        add_dashamahavidya_watermark(screen)
        outer = BoxLayout(orientation="vertical", spacing=dp(8), padding=[dp(2), dp(4)])
        self._add_brand_intro(outer)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        intro = self._make_card(content, color=(.16,.12,.30,1))
        intro.add_widget(Label(text="[b][color=F5D88B]KUNDALI GENERATION[/color][/b]",
                               markup=True, size_hint_y=None, height=dp(34), font_size="16sp"))
        intro.add_widget(Label(text="Generate a structured Vedic birth-chart report with eight dedicated sections. Enter the person's birth details on Home first.",
                               color=(.84,.89,.97,1), font_size="12sp", size_hint_y=None,
                               height=dp(58), halign="left", valign="middle"))
        intro.height = dp(116)
        sections = [
            ("1. RASHI CHART (D1)", "Main whole-sign birth chart showing the 12 houses, signs and planetary placements."),
            ("2. NAVAMSA CHART (D9)", "Navamsa sign placements for traditional relationship and deeper-strength reflection."),
            ("3. PLANETARY POSITIONS", "Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu and Ketu with sign, degree and house."),
            ("4. LAGNA", "Ascendant sign and sidereal degree."),
            ("5. NAKSHATRA", "Birth Nakshatra and Pada from the Moon placement."),
            ("6. VIMSHOTTARI DASHA", "Birth Mahadasha balance, approximate Mahadasha date ranges and Antardasha periods within the birth Mahadasha."),
            ("7. YOGAS", "Selected traditional yoga indications with transparent rule notes; this is not an exhaustive yoga catalogue."),
            ("8. BHAVA ANALYSIS", "All 12 whole-sign houses with their sign, occupants and traditional life themes."),
        ]
        self.kundali_section_checks = {}
        technical_keys = (
            "rashi_d1", "navamsa_d9", "planetary_positions", "lagna",
            "nakshatra_pada", "vimshottari_dasha", "yogas", "bhava_analysis",
        )
        for key, (heading, description) in zip(technical_keys, sections):
            card = self._make_card(content, color=(.10,.09,.21,1))
            line = BoxLayout(orientation="horizontal", spacing=dp(8),
                             size_hint_y=None, height=dp(34))
            check = CheckBox(active=True, size_hint=(None, None), size=(dp(34), dp(34)))
            self.kundali_section_checks[key] = check
            check.bind(active=lambda *_: self._refresh_kundali_selection_status())
            line.add_widget(check)
            line.add_widget(Label(text="[b][color=F5D88B]" + heading + "[/color][/b]",
                                  markup=True, halign="left", valign="middle"))
            card.add_widget(line)
            body = Label(text=description, color=(.86,.90,.97,1), font_size="12sp",
                         size_hint_y=None, height=dp(54), halign="left", valign="middle")
            body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
            body.bind(texture_size=lambda inst,size:setattr(inst,"height",max(dp(48),size[1]+dp(8))))
            card.add_widget(body)
            card.bind(minimum_height=card.setter("height"))
            card.height = dp(96)
        group2_title = self._make_card(content, color=(.16,.12,.30,1))
        group2_title.add_widget(Label(text="[b][color=F5D88B]AREAS YOU CAN EXPLORE WITH YOUR KUNDLI[/color][/b]", markup=True, size_hint_y=None, height=dp(32), font_size="14sp"))
        group2 = [
            ("1. LIFE & PERSONALITY PREDICTION", "Inherent nature, strengths, weaknesses and personal patterns."),
            ("2. LIFE REPORT FORECAST", "Life themes, opportunities, challenges and important milestones."),
            ("3. MARRIAGE & RELATIONSHIP REPORT", "Relationship patterns, marriage prospects and relevant Kundli factors."),
            ("4. CAREER / JOB PREDICTION", "Career traits, job and business possibilities and professional turning points."),
            ("5. FINANCE PREDICTION", "Financial tendencies, wealth indicators and periods of change."),
            ("6. HEALTH, FITNESS & WELLNESS PREDICTION", "Traditional astrological wellness indicators; not a medical assessment."),
            ("7. DASHA & IMPORTANT LIFE PERIODS PREDICTION", "Planetary Dasha periods and their traditional interpretations."),
            ("8. DOSHA & REMEDIES", "Traditional Dosha indications and optional prayers or spiritual practices."),
        ]
        area_keys = (
            "life_personality", "life_forecast", "marriage_relationship", "career_job",
            "finance", "health_wellness", "dasha_periods", "dosha_remedies",
        )
        for key, (heading, description) in zip(area_keys, group2):
            card = self._make_card(content, color=(.10,.09,.21,1))
            line = BoxLayout(orientation="horizontal", spacing=dp(8),
                             size_hint_y=None, height=dp(34))
            check = CheckBox(active=True, size_hint=(None, None), size=(dp(34), dp(34)))
            self.kundali_section_checks[key] = check
            check.bind(active=lambda *_: self._refresh_kundali_selection_status())
            line.add_widget(check)
            line.add_widget(Label(text="[b][color=F5D88B]" + heading + "[/color][/b]", markup=True, halign="left", valign="middle"))
            card.add_widget(line)
            body = Label(text=description, color=(.86,.90,.97,1), font_size="12sp", size_hint_y=None, height=dp(48), halign="left", valign="middle")
            body.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
            body.bind(texture_size=lambda inst,size:setattr(inst,"height",max(dp(44),size[1]+dp(8))))
            card.add_widget(body)
            card.bind(minimum_height=card.setter("height"))
            card.height = dp(82)
        selection_actions = BoxLayout(orientation="horizontal", spacing=dp(8),
                                      size_hint_y=None, height=dp(44))
        select_all = Button(text="Select all", background_normal="",
                            background_color=(.22,.30,.48,1), color=(1,1,1,1))
        select_none = Button(text="Clear all", background_normal="",
                             background_color=(.22,.30,.48,1), color=(1,1,1,1))
        select_all.bind(on_press=lambda *_: self._set_kundali_sections(True))
        select_none.bind(on_press=lambda *_: self._set_kundali_sections(False))
        selection_actions.add_widget(select_all)
        selection_actions.add_widget(select_none)
        content.add_widget(selection_actions)
        group_actions = BoxLayout(orientation="horizontal", spacing=dp(8),
                                  size_hint_y=None, height=dp(42))
        select_chart_sections = Button(
            text="Chart sections (8)", background_normal="",
            background_color=(.20,.31,.47,1), color=(1,1,1,1), font_size="10sp")
        select_life_sections = Button(
            text="Life reports (8)", background_normal="",
            background_color=(.20,.31,.47,1), color=(1,1,1,1), font_size="10sp")
        select_chart_sections.bind(
            on_press=lambda *_: self._set_kundali_section_group(technical_keys))
        select_life_sections.bind(
            on_press=lambda *_: self._set_kundali_section_group(area_keys))
        group_actions.add_widget(select_chart_sections)
        group_actions.add_widget(select_life_sections)
        content.add_widget(group_actions)
        self.kundali_selection_status = Label(
            text="16 of 16 sections selected • Choose the sections to include.",
            color=(.78,.84,.94,1), size_hint_y=None, height=dp(30), font_size="11sp")
        content.add_widget(self.kundali_selection_status)
        note = self._make_card(content, color=(.16,.12,.30,1))
        note.add_widget(Label(text="CALCULATION TRANSPARENCY", markup=True,
                              size_hint_y=None, height=dp(28), color=(.96,.84,.55,1)))
        note.add_widget(Label(text="Current astrology calculations are approximate. Rahu/Ketu use a mean-node approximation; houses use whole-sign layout; yoga checks are limited. Important placements and timing should be verified with a precision ephemeris.",
                              color=(.84,.89,.97,1), font_size="11sp", size_hint_y=None,
                              height=dp(76), halign="left", valign="middle"))
        note.height = dp(124)
        generate = Button(text="GENERATE KUNDALI",
                          size_hint_y=None, height=dp(50), background_normal="",
                          background_color=(.88,.70,.39,1), color=(.08,.08,.12,1), bold=True)
        generate.bind(on_press=self._open_kundali_report_setup)
        content.add_widget(generate)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        self.screen_manager.add_widget(screen)

    def _refresh_kundali_selection_status(self):
        checks = getattr(self, "kundali_section_checks", {})
        if hasattr(self, "kundali_selection_status"):
            count = sum(1 for check in checks.values() if check.active)
            self.kundali_selection_status.text = (
                f"{count} of {len(checks)} sections selected • Choose the sections to include."
            )

    def _set_kundali_sections(self, active):
        for check in getattr(self, "kundali_section_checks", {}).values():
            check.active = bool(active)
        self._refresh_kundali_selection_status()

    def _set_kundali_section_group(self, selected_keys):
        """Select one named group of Kundali sections and clear the other group."""
        selected = set(selected_keys)
        checks = getattr(self, "kundali_section_checks", {})
        for key, check in checks.items():
            check.active = key in selected
        self._refresh_kundali_selection_status()

    def _selected_kundali_sections(self):
        return [
            key for key, check in getattr(self, "kundali_section_checks", {}).items()
            if check.active
        ]

    def _open_kundali_report_setup(self, *_):
        """Open the independent Kundali workflow without changing report selection."""
        self._kundali_mode_requested = False
        self._switch_screen("report")
        self.status.text = "Kundali workflow selected. Review the birth details and Kundali sections, then tap GENERATE KUNDALI."

    def _generate_kundali(self, *_):
        """Run the dedicated Kundali action, independent of report dropdown state."""
        self._kundali_mode_requested = True
        self.generate()

    def build(self):
        self.title="JyotiSangam"
        self.config.setdefaults("preferences", {"report_language": "English", "save_report_history": "true"})
        saved_language = self.config.get("preferences", "report_language")
        self._saved_report_language = saved_language if saved_language in ("English", "Bengali", "Hindi") else "English"
        self._save_report_history = str(self.config.get("preferences", "save_report_history")).lower() in ("1", "true", "yes", "on")
        self.report_text=""
        from core.report_history_store import load_history
        self._report_history_path = os.path.join(self.user_data_dir, "report_history.json")
        self.report_history = load_history(self._report_history_path) if self._save_report_history else []
        self.last_report_metadata={}
        # Birthplace resolution is online-only.
        self.nav_buttons={}
        register_ui_fonts()
        root=BoxLayout(orientation="vertical",padding=[dp(12),dp(10)],spacing=dp(9))
        with root.canvas.before:
            Color(*PALETTE["background"])
            self.bg=RoundedRectangle(pos=root.pos,size=root.size)
        root.bind(pos=lambda *_:setattr(self.bg,"pos",root.pos),size=lambda *_:setattr(self.bg,"size",root.size))
        header=BoxLayout(orientation="horizontal",size_hint_y=None,height=dp(76),spacing=dp(10))
        logo=Image(source="assets/jyotisangam_logo.png",size_hint=(None,1),width=dp(68),allow_stretch=True,keep_ratio=True)
        brand=BoxLayout(orientation="vertical",spacing=dp(1))
        brand.add_widget(Label(text="[b][color=F5D88B]JYOTISANGAM[/color][/b]",markup=True,font_size="22sp",halign="left",valign="middle"))
        brand.add_widget(Label(text="[color=C6D5F0]Three traditions. One integrated perspective.[/color]",markup=True,font_size="11sp",halign="left",valign="middle"))
        header.add_widget(logo); header.add_widget(brand); root.add_widget(header)
        nav_scroll=ScrollView(size_hint_y=None,height=dp(45),do_scroll_x=True,do_scroll_y=False,bar_width=0,scroll_type=["bars","content"])
        nav=BoxLayout(size_hint=(None,None),height=dp(43),spacing=dp(6),padding=[0,0,dp(4),0])
        nav.bind(minimum_width=nav.setter("width"))
        self.screen_manager=ScreenManager()
        nav_items=(("home","Home"),("report","Reports"),("kundali","Kundali"),("remedy","Remedy: Yantra and Mantra"),("matching","Horoscope Matching"),("settings","Settings"))
        for name,label in nav_items:
            button_width = dp(154) if name == "matching" else (dp(188) if name == "remedy" else dp(104))
            b=Button(text=label,size_hint=(None,None),size=(button_width,dp(43)),font_size="11sp",bold=True,
                     background_normal="",background_color=(.88,.70,.39,1) if name=="home" else (.16,.17,.32,1),color=(1,1,1,1))
            b.bind(on_press=lambda instance,n=name:self._switch_screen(n))
            self.nav_buttons[name]=b; nav.add_widget(b)
        nav_scroll.add_widget(nav)
        root.add_widget(nav_scroll)
        home=Screen(name="home")
        add_dashamahavidya_watermark(home)
        home_box=BoxLayout(orientation="vertical",spacing=dp(10))
        home_scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        home_content=BoxLayout(orientation="vertical",spacing=dp(12),size_hint_y=None)
        home_content.bind(minimum_height=home_content.setter("height"))
        intro=self._make_card(home_box,color=(.16,.12,.30,1))
        intro_title=Label(text="[b][color=F5D88B]Your life, viewed as one connected picture[/color][/b]",markup=True,font_size="17sp",size_hint_y=None,height=dp(34),halign="center",valign="middle")
        intro_title.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        intro.add_widget(intro_title)
        intro_desc=Label(text="Astrology • Numerology • Palmistry — connected insights, clear forecasts and practical guidance in one premium experience.",color=(.82,.87,.96,1),font_size="12sp",size_hint_y=None,height=dp(48),halign="center",valign="middle")
        intro_desc.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        intro.add_widget(intro_desc)
        intro.height=dp(110)
        form_card=self._make_card(home_content,color=(.10,.09,.21,1))
        form_card.bind(minimum_height=form_card.setter("height"))
        form_card.add_widget(Label(text="[b][color=F5D88B]BIRTH DETAILS[/color][/b]",markup=True,size_hint_y=None,height=dp(30),halign="center"))
        compact_layout = Window.width < dp(520)
        form=GridLayout(cols=1 if compact_layout else 2,spacing=dp(8),size_hint_y=None,row_default_height=dp(48),row_force_default=True)
        form.bind(minimum_height=form.setter("height"))
        self.fields={}
        self._birthplace_verified = None
        for key,hint,default in [
            ("name","Name",""),("date","Date of Birth",""),
            ("time","Time of Birth",""),("place","Place of Birth (City, Country)","")]:
            field_label=Label(text=hint,color=(.88,.91,.98,1),halign="left",valign="middle",font_size="12sp",size_hint_y=None,height=dp(28) if compact_layout else 1)
            field_label.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
            if key == "date":
                field = BirthDateSelector()
            elif key == "time":
                field = BirthTimeSelector()
            else:
                field=TextInput(text=default,multiline=False,write_tab=False,readonly=(key == "place"),size_hint_y=None,height=dp(48),background_normal="",background_active="",background_color=(.16,.17,.32,1),foreground_color=(1,1,1,1),cursor_color=(.98,.82,.48,1),hint_text=("Select birthplace using the unified search" if key == "place" else hint),padding=[dp(9),dp(13)],font_size="13sp")
            self.fields[key]=field
            if key in ("date", "time"):
                field.on_value_selected = lambda *_: self._update_birth_details_status()
            else:
                field.bind(text=lambda *_: self._update_birth_details_status())
                if key == "place":
                    field.bind(text=self._on_birthplace_text_changed)
            form.add_widget(field_label); form.add_widget(field)
        form_card.add_widget(form)
        self.birthplace_selector = BirthplaceSelector(
            on_place_selected=self._select_birthplace_from_list,
            on_verified_place_selected=self._select_verified_birthplace,
        )
        form_card.add_widget(self.birthplace_selector)
        form_card.add_widget(Label(
            text="Select the actual town, village or city of birth from the Census directory or worldwide search. Device location is not used.",
            color=(.72,.78,.90,1), font_size="10sp", halign="left",
            valign="middle", size_hint_y=None, height=dp(42),
        ))
        form_card.add_widget(Label(
            text="Type at least 3 characters in the unified search. Choose the exact result; optional exact coordinates can be entered in the same selector.",
            color=(.72,.78,.90,1), font_size="10sp", halign="left",
            valign="middle", size_hint_y=None, height=dp(42),
        ))
        form_card.add_widget(Label(
            text="Use the unified birthplace search. Select the exact match before chart calculation. Optional latitude and longitude can override its representative coordinates.",
            color=(.72,.78,.90,1), font_size="10sp", halign="left",
            valign="middle", size_hint_y=None, height=dp(48),
        ))
        form_card.add_widget(Label(
            text="Use this only if the person was born at the current location. "
                 "The suggested place can be edited manually.",
            color=(.72,.78,.90,1), font_size="10sp", halign="left",
            valign="middle", size_hint_y=None, height=dp(38),
        ))
        form_card.add_widget(Label(text="Gender / identity (optional)", color=(.88,.91,.98,1), halign="left", valign="middle", font_size="12sp", size_hint_y=None, height=dp(28)))
        self.gender = Spinner(text="Prefer not to say", values=("Male","Female","3rd Gender","Transgender","Prefer not to say"), size_hint_y=None, height=dp(44), background_normal="", background_color=(.16,.17,.32,1), color=(1,1,1,1), font_size="12sp")
        form_card.add_widget(self.gender)

        # Optional palm photographs, enabled only by explicit user choice.
        self.palm_photo_paths = {"left": None, "right": None}
        self.palm_photo_enabled = False
        palm_toggle = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(8))
        self.palm_photo_checkbox = CheckBox(active=False, size_hint=(None,1), width=dp(42))
        self.palm_photo_checkbox.bind(active=self._toggle_palm_photos)
        palm_toggle.add_widget(self.palm_photo_checkbox)
        palm_toggle.add_widget(Label(text="Add palm photographs (optional)", color=(.95,.88,.68,1), halign="left", valign="middle", font_size="12sp"))
        form_card.add_widget(palm_toggle)
        palm_photo_card = self._make_card(form_card, color=(.10,.09,.21,1))
        palm_photo_card.add_widget(Label(
            text="[b][color=F5D88B]OPTIONAL PALM PHOTOGRAPHS • BOTH HANDS[/color][/b]",
            markup=True, size_hint_y=None, height=dp(30), halign="center"))
        palm_description = Label(
            text="Tick the option above to attach left and right palm photographs.\nImages receive quality and crease-texture diagnostics in the Palmistry report; the app does not automatically label named palm lines.",
            color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None,
            height=dp(58), halign="center", valign="middle")
        palm_description.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w-dp(12)),None)))
        palm_description.bind(texture_size=lambda inst,size:setattr(inst,"height",max(dp(58),size[1]+dp(8))))
        palm_photo_card.add_widget(palm_description)
        photo_row = BoxLayout(orientation="horizontal", spacing=dp(8),
                              size_hint_y=None, height=dp(160))
        self.palm_photo_status = {}
        self.palm_photo_preview = {}
        for hand, label in (("left", "LEFT HAND PHOTO"), ("right", "RIGHT HAND PHOTO")):
            photo_col = BoxLayout(orientation="vertical", spacing=dp(5))
            photo_col.add_widget(Label(text=label, color=(.90,.91,.98,1),
                                       size_hint_y=None, height=dp(24), font_size="11sp"))
            preview = Image(source="", size_hint_y=None, height=dp(82),
                            allow_stretch=True, keep_ratio=True)
            self.palm_photo_preview[hand] = preview
            photo_col.add_widget(preview)
            status_label = Label(text="Optional • not attached", color=(.78,.84,.94,1),
                                 size_hint_y=None, height=dp(20), font_size="10sp")
            self.palm_photo_status[hand] = status_label
            photo_col.add_widget(status_label)
            choose = Button(text="Choose photo", size_hint_y=None, height=dp(34),
                            background_normal="", background_color=(.16,.17,.32,1),
                            color=(1,1,1,1), font_size="11sp")
            choose.bind(on_press=lambda _btn, h=hand: self.select_palm_photo(h))
            photo_col.add_widget(choose)
            photo_row.add_widget(photo_col)
        palm_photo_card.add_widget(photo_row)
        # Keep the upload area visible; controls are disabled until opt-in.
        self.palm_photo_card = palm_photo_card
        self.palm_photo_card.height = dp(288)
        self.palm_photo_card.opacity = 1
        self.palm_photo_card.disabled = True
        # Report controls are provided on the independent Report Dashboard.
        home_actions = self._make_card(home_content, color=(.16,.12,.30,1))
        home_actions.add_widget(Label(text="[b][color=F5D88B]CONTINUE WITH YOUR BIRTH DETAILS[/color][/b]", markup=True, size_hint_y=None, height=dp(30), halign="center"))
        kundali_button = Button(text="Open Kundali Dashboard", size_hint_y=None, height=dp(48), background_normal="", background_color=(.88,.70,.39,1), color=(.08,.08,.12,1), bold=True)
        kundali_button.bind(on_press=lambda *_: self._switch_screen("kundali"))
        report_button = Button(text="Open Report Dashboard", size_hint_y=None, height=dp(48), background_normal="", background_color=(.22,.30,.48,1), color=(1,1,1,1), bold=True)
        report_button.bind(on_press=lambda *_: self._switch_screen("report"))
        self.birth_details_status = Label(text="Birth details: 0 of 4 required fields completed.", color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None, height=dp(30), halign="center", valign="middle")
        home_actions.add_widget(self.birth_details_status)
        home_actions.add_widget(kundali_button); home_actions.add_widget(report_button)
        clear_birth_details = Button(
            text="Clear shared birth details",
            size_hint_y=None, height=dp(40), background_normal="",
            background_color=(.28,.20,.25,1), color=(.95,.88,.90,1),
            font_size="11sp")
        clear_birth_details.bind(on_press=self._clear_birth_details_prompt)
        home_actions.add_widget(clear_birth_details)
        home_actions.height = dp(218)

        # Give the Home dashboard a complete, discoverable launch point for
        # every approved workspace; the top navigation remains available too.
        workspace_card = self._make_card(home_content, color=(.10,.09,.21,1))
        workspace_card.add_widget(Label(
            text="[b][color=F5D88B]EXPLORE YOUR JYOTISANGAM WORKSPACE[/color][/b]",
            markup=True, size_hint_y=None, height=dp(30), halign="center"))
        workspace_card.add_widget(Label(
            text="Open a dedicated workspace without re-entering your shared birth details.",
            color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None,
            height=dp(34), halign="center", valign="middle"))
        workspace_grid = GridLayout(
            cols=2, spacing=dp(8), size_hint_y=None,
            row_default_height=dp(48), row_force_default=True)
        workspace_grid.bind(minimum_height=workspace_grid.setter("height"))
        workspace_actions = (
            ("Reports", "report", "Generate predictions and forecasts"),
            ("Kundali", "kundali", "Explore charts and chart sections"),
            ("Horoscope Matching", "matching", "Compare two birth profiles"),
            ("Yantra and Mantra", "remedy", "Browse traditional remedies"),
            ("Settings", "settings", "Language and privacy controls"),
        )
        for label, target, _description in workspace_actions:
            shortcut = Button(
                text=label, size_hint_y=None, height=dp(48),
                background_normal="", background_color=(.16,.17,.32,1),
                color=(.94,.95,1,1), font_size="11sp", bold=True)
            shortcut.bind(on_press=lambda _button, screen=target: self._switch_screen(screen))
            workspace_grid.add_widget(shortcut)
        workspace_card.add_widget(workspace_grid)
        workspace_card.bind(minimum_height=workspace_card.setter("height"))
        workspace_card.height = dp(150) + workspace_grid.height
        self._update_birth_details_status()
        home_scroll.add_widget(home_content); home_box.add_widget(home_scroll); home.add_widget(home_box)
        report_screen=Screen(name="report")
        add_dashamahavidya_watermark(report_screen)
        report_box=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        self._add_brand_intro(report_box)
        report_setup = self._make_card(report_box, padding=dp(10), spacing=dp(5), color=(.16,.12,.30,1))
        report_setup.add_widget(Label(text="[b][color=F5D88B]CHOOSE YOUR REPORT[/color][/b]", markup=True, size_hint_y=None, height=dp(28), halign="center"))
        self.report_mode=ReportModeSelector(
            values=("Overall Prediction","Details Prediction","Forecast Period Specific",
                    "Astrology","Numerology","Palmistry","Integrated Forecast Reading",
                    "Comparative Integrated Prediction","Traditional Remedies & Guidance"),
            height=dp(46))
        self.report_mode.on_value_selected = self._update_report_mode
        report_setup.add_widget(self.report_mode)
        self.forecast_panel=BoxLayout(orientation="vertical",spacing=dp(4),size_hint_y=None,
                                      height=dp(0),opacity=0,disabled=True)
        self.forecast_panel.add_widget(Label(
            text="[b][color=F5D88B]SELECT FORECAST PERIOD[/color][/b]",
            markup=True,size_hint_y=None,height=dp(25),halign="center"))
        self.forecast_period=ReportModeSelector(
            text="Yearly Prediction - Current Year",
            values=("Yearly Prediction - Current Year",
                    "Monthly Prediction - Current Year",
                    "Advanced Forecast - Next 5 Years - Yearly Only",
                    "Advanced Forecast - Next 5 Years (60 Months) - Monthly"),
            height=dp(44),font_size="11sp")
        self.forecast_panel.add_widget(self.forecast_period)
        report_setup.add_widget(self.forecast_panel)
        self._update_report_mode(self.report_mode, self.report_mode.selected_value)
        report_setup.add_widget(Label(text="[b][color=F5D88B]REPORT LANGUAGE[/color][/b]",markup=True,size_hint_y=None,height=dp(26),halign="center"))
        self.lang=Spinner(text=self._saved_report_language,values=("English","Bengali","Hindi"),size_hint_y=None,height=dp(42),background_normal="",background_color=(.48,.34,.20,1),color=(1,1,1,1),font_name="JyotiLatin")
        self.lang_script_preview=Image(source="",size_hint=(None,1),width=dp(72),allow_stretch=True,keep_ratio=True)
        language_row=BoxLayout(orientation="horizontal",size_hint_y=None,height=dp(42),spacing=dp(6))
        language_row.add_widget(self.lang); language_row.add_widget(self.lang_script_preview)
        self.lang.bind(text=self._update_language_spinner_font)
        self.lang.bind(text=self._save_report_language)
        report_setup.add_widget(language_row)
        self._update_language_spinner_font(self.lang,self.lang.text)
        report_generate_row=BoxLayout(orientation="horizontal",size_hint_y=None,height=dp(50),spacing=dp(8))
        self.generate_btn=Button(text="GENERATE REPORT",size_hint=(.5,1),background_normal="",background_color=(.88,.70,.39,1),color=(.08,.08,.12,1),bold=True,font_size="13sp")
        self.generate_btn.bind(on_press=self.generate)
        self.generate_kundali_btn=Button(text="GENERATE KUNDALI",size_hint=(.5,1),background_normal="",background_color=(.24,.35,.52,1),color=(1,1,1,1),bold=True,font_size="13sp")
        self.generate_kundali_btn.bind(on_press=self._generate_kundali)
        report_generate_row.add_widget(self.generate_btn)
        report_generate_row.add_widget(self.generate_kundali_btn)
        report_setup.add_widget(report_generate_row)
        report_setup.bind(minimum_height=report_setup.setter("height"))
        report_actions=BoxLayout(size_hint_y=None,height=dp(38),spacing=dp(6))
        self.copy_report_button=Button(text="Copy text",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1),disabled=True)
        self.copy_report_button.bind(on_press=self.copy_report); report_actions.add_widget(self.copy_report_button)
        self.pdf_export_button=Button(text="PDF (optional)",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1),disabled=True)
        self.pdf_export_button.bind(on_press=lambda *_:self.export_report("pdf")); report_actions.add_widget(self.pdf_export_button)
        history_button=Button(text="Report history",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1))
        history_button.bind(on_press=self.show_history); report_actions.add_widget(history_button)
        palm_button=Button(text="Palm observations",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1))
        palm_button.bind(on_press=lambda *_: self._switch_screen("palm_observations")); report_actions.add_widget(palm_button)
        report_box.add_widget(report_actions)
        report_delivery_row=BoxLayout(size_hint_y=None,height=dp(38),spacing=dp(6))
        self.txt_export_button=Button(text="Download TXT",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1),disabled=True)
        self.txt_export_button.bind(on_press=lambda *_:self.export_report("txt"))
        self.docx_export_button=Button(text="Download DOCX",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1),disabled=True)
        self.docx_export_button.bind(on_press=lambda *_:self.export_report("docx"))
        self.share_report_button=Button(text="Share report",font_size="10sp",background_normal="",background_color=(.14,.28,.43,1),disabled=True)
        self.share_report_button.bind(on_press=self.share_report)
        report_delivery_row.add_widget(self.txt_export_button)
        report_delivery_row.add_widget(self.docx_export_button)
        report_delivery_row.add_widget(self.share_report_button)
        report_box.add_widget(report_delivery_row)
        report_card=self._make_card(report_box,padding=dp(12),spacing=dp(4),color=(.10,.09,.21,1))
        report_card.add_widget(Label(text="[b][color=F5D88B]REPORT • NORMAL TEXT VIEW[/color][/b]",markup=True,
                                     size_hint_y=None,height=dp(28),font_size="12sp",halign="left"))
        report_card.size_hint_y=1
        report_scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        self.report_scroll=report_scroll
        self.output=Label(text="[color=F5D88B]Your comparative report will appear here after calculation.[/color]",markup=True,size_hint_y=None,halign="left",valign="top",padding=(dp(8),dp(8)),font_size="13sp",font_name="JyotiLatin",color=(.93,.95,1,1))
        self.output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(22)))
        self.output.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w-dp(16)),None)))
        report_scroll.add_widget(self.output); report_card.add_widget(report_scroll)
        report_screen.add_widget(report_box)
        history_screen=Screen(name="history")
        add_dashamahavidya_watermark(history_screen)
        history_box=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        self._add_brand_intro(history_box)
        history_title=Label(text="[b][color=F5D88B]LOCAL REPORT HISTORY[/color][/b]",markup=True,size_hint_y=None,height=dp(34),halign="left")
        history_box.add_widget(history_title)
        history_card=self._make_card(history_box,padding=dp(12),color=(.10,.09,.21,1))
        history_card.size_hint_y=1
        history_scroll=ScrollView(do_scroll_x=False)
        self.history_output=Label(text="Your saved reports will appear here.",markup=True,size_hint_y=None,halign="left",valign="top",padding=(dp(8),dp(8)),font_size="13sp",font_name="JyotiLatin",color=(.93,.95,1,1))
        self.history_output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(20)))
        self.history_output.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        history_scroll.add_widget(self.history_output); history_card.add_widget(history_scroll)
        history_screen.add_widget(history_box)
        self.screen_manager.add_widget(home); self.screen_manager.add_widget(report_screen); self.screen_manager.add_widget(history_screen)
        self._build_info_dashboard("palm_observations","PALM OBSERVATIONS",
            "Record optional, guided observations for the left and right hands. This is manual descriptive input; palm photographs are not automatically analysed.",
            [("GUIDED MANUAL OBSERVATIONS","Use the selectors below to record visible hand shape, major lines, thumb and finger features for each hand.")])
        self._build_kundali_dashboard()
        self._build_remedy_dashboard()
        self._build_matching_dashboard()
        self._build_info_dashboard("settings","SETTINGS & PRIVACY",
            "A compact control centre for language, connectivity and privacy.",
            [("LANGUAGE","Choose English, বাংলা or हिन्दी reports, or generate all three together."),
             ("ONLINE BIRTHPLACE LOOKUP","Online lookup resolves the birthplace and local birth time. An active internet connection is required for astrology-based reports."),
             ("PRIVACY & REPORT HISTORY","When enabled, report text and display metadata are stored locally in app-private storage (up to 20 records). Disabling or clearing history removes saved records; PDF exports are stored separately and can be deleted from Settings. Only a typed birthplace query is sent to the place-lookup provider when you search.")],
            ("Back to Home","home"))
        root.add_widget(self.screen_manager)
        self.footer_messages = [
            "All in one: Astrology, Numerology, Palmistry - Integrated and Comparative Reading and Forecast of all methods.",
            "সব একসাথে: জ্যোতিষ, সংখ্যাতত্ত্ব, হস্তরেখা - সকল পদ্ধতির সমন্বিত ও তুলনামূলক পাঠ এবং পূর্বাভাস।",
            "सब एक साथ: ज्योतिष, अंक-ज्योतिष, हस्तरेखा - सभी विधियों का एकीकृत और तुलनात्मक अध्ययन तथा पूर्वानुमान।",
        ]
        self.footer_message_index = 0
        self.footer_message_native = False
        try:
            from kivy.utils import platform
            if platform == "android":
                from core.android_text_renderer import render_android_text_bitmap
                footer_path = os.path.join(self.user_data_dir, "native_text", "footer_0.png")
                footer_height = render_android_text_bitmap(
                    self.footer_messages[0], footer_path,
                    max(240, int(Window.width - dp(48))),
                    font_size_sp=11, text_color="#FFE08C",
                    script_font_overrides={
                        "Bengali": "NotoSansBengaliUI.ttf",
                        "Devanagari": "NotoSansDevanagariUI.ttf",
                    },
                )
                self.footer_message = Image(
                    source=footer_path, size_hint_y=None,
                    # Match the rendered native bitmap height so Bengali
                    # vowel signs and Devanagari matras are not clipped.
                    height=max(dp(58), footer_height + dp(4)),
                    allow_stretch=True, keep_ratio=True,
                )
                self.footer_message_native = True
            else:
                raise RuntimeError("Use Kivy markup fallback outside Android.")
        except Exception:
            self.footer_message = Label(text=self.footer_messages[0],
                markup=False, size_hint_y=None, height=dp(58), color=(1,.88,.55,1),
                font_size="10sp", font_name="JyotiLatin", halign="center", valign="middle", bold=True)
            self.footer_message.bind(width=lambda inst,w:setattr(inst,"text_size",(max(1,w),None)))
        with self.footer_message.canvas.before:
            Color(.24,.15,.34,.98)
            self.footer_message_bg = RoundedRectangle(pos=self.footer_message.pos,size=self.footer_message.size,radius=[dp(12)])
        self.footer_message.bind(pos=lambda inst,*_:setattr(self.footer_message_bg,"pos",inst.pos), size=lambda inst,*_:setattr(self.footer_message_bg,"size",inst.size))
        root.add_widget(self.footer_message)
        Clock.schedule_interval(self._rotate_footer_message, 4.0)
        self.status=Label(text="Ready • Online birthplace lookup is enabled.",size_hint_y=None,height=dp(38),color=PALETTE["muted"],font_size="10sp",halign="center",valign="middle")
        self.status.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        root.add_widget(self.status)
        self.outer_manager = ScreenManager(transition=NoTransition())
        self.outer_manager.add_widget(mantra_welcome_screen(self))
        dashboard = Screen(name="dashboard")
        dashboard.add_widget(root)
        self.outer_manager.add_widget(dashboard)
        self._welcome_shown = False
        self.outer_manager.current = "dashboard"
        return self.outer_manager
    def _rotate_footer_message(self, _dt):
        if hasattr(self, "footer_message"):
            self.footer_message_index = (self.footer_message_index + 1) % len(self.footer_messages)
            message = self.footer_messages[self.footer_message_index]
            if getattr(self, "footer_message_native", False):
                try:
                    from core.android_text_renderer import render_android_text_bitmap
                    path = os.path.join(self.user_data_dir, "native_text",
                                        "footer_" + str(self.footer_message_index) + ".png")
                    footer_height = render_android_text_bitmap(
                        message, path, max(240, int(Window.width - dp(48))),
                        font_size_sp=11, text_color="#FFE08C",
                        script_font_overrides={
                            "Bengali": "NotoSansBengaliUI.ttf",
                            "Devanagari": "NotoSansDevanagariUI.ttf",
                        },
                    )
                    self.footer_message.source = path
                    self.footer_message.height = max(dp(58), footer_height + dp(4))
                    self.footer_message.reload()
                except Exception as exc:
                    self.status.text = "Footer native text fallback: " + str(exc)[:100]
            else:
                self.footer_message.text = message

    # Astrology-based reports require online birthplace resolution.
    def _update_language_spinner_font(self, spinner, value):
        # Keep dropdown choices legible in Latin and render the selected native
        # script label with Android's shaping engine beside the selector.
        code = normalize_language(value)
        spinner.font_name = "JyotiLatin"
        preview = getattr(self, "lang_script_preview", None)
        if preview is None:
            return
        if code == "en":
            preview.source = ""
            preview.reload()
            return
        try:
            from kivy.utils import platform
            if platform == "android":
                from core.android_text_renderer import render_android_text_bitmap
                label = "বাংলা" if code == "bn" else "हिन्दी"
                path = os.path.join(self.user_data_dir, "native_text", "language_" + code + ".png")
                render_android_text_bitmap(label, path, int(dp(78)), font_size_sp=16,
                                           text_color="#FFF3D2")
                preview.source = path
                preview.reload()
            else:
                preview.source = ""
        except Exception as exc:
            preview.source = ""
            self.status.text = "Native language label fallback: " + str(exc)[:100]

    def _on_birthplace_text_changed(self, _field, value):
        """Invalidate cached coordinates whenever the editable place text changes."""
        selected = getattr(self, "_birthplace_verified", None)
        if selected and value.strip() != selected.get("display_name"):
            self._birthplace_verified = None

    def _select_birthplace_from_list(self, place):
        """Resolve a user-confirmed Census settlement once and cache its coordinates."""
        self._birthplace_verified = None
        self.fields["place"].text = place
        self.status.text = "Confirming selected birthplace coordinates…"

        def worker():
            try:
                from core.places import geocode
                lat, lon, _resolved_label = geocode(place)
                candidate = {
                    "display_name": place,
                    "lat": float(lat),
                    "lon": float(lon),
                    "category": "census_settlement",
                    "type": "Indian Census town/village",
                }
                def accept(_dt):
                    # Do not attach coordinates to text the user has since edited.
                    if self.fields["place"].text.strip() != place.strip():
                        return
                    self._birthplace_verified = candidate
                    self.status.text = (
                        f"Birthplace confirmed: {place[:100]} "
                        f"({lat:.5f}, {lon:.5f}). Cached coordinates will be used "
                        "directly for timezone and chart calculations."
                    )
                Clock.schedule_once(accept, 0)
            except Exception as exc:
                message = str(exc)[:160]
                def failed(_dt):
                    if self.fields["place"].text.strip() == place.strip():
                        self._birthplace_verified = None
                        self.status.text = (
                            "Could not confirm coordinates for this Census entry. "
                            "Use Find and Select Birthplace Online to choose an exact result. "
                            + message
                        )
                Clock.schedule_once(failed, 0)

        threading.Thread(target=worker, daemon=True).start()

    def _select_verified_birthplace(self, candidate):
        """Store only the exact worldwide place candidate explicitly chosen by the user."""
        label = str(candidate.get("display_name", "")).strip()
        if not label:
            self.status.text = "The selected place has no readable name. Please search again."
            return
        self.fields["place"].text = label
        self._birthplace_verified = {
            "display_name": label,
            "lat": float(candidate["lat"]),
            "lon": float(candidate["lon"]),
            "category": str(candidate.get("category", ""))[:80],
            "type": str(candidate.get("type", ""))[:80],
        }
        self.status.text = (
            f"Birthplace selected and coordinates verified: {label[:100]} "
            f"({self._birthplace_verified['lat']:.5f}, {self._birthplace_verified['lon']:.5f}). "
            "These selected coordinates will be used for chart calculation."
        )

    def verify_birthplace(self, *_):
        """Open the worldwide place picker; never auto-select the first geocoder hit."""
        place = self.fields["place"].text.strip()
        if len(place) < 3:
            self.status.text = "Enter at least 3 characters of the town, city or village name."
            return
        self.status.text = "Search worldwide places and select the exact birthplace from the results."
        self.birthplace_selector.open_options(initial_query=place)

    def selected_lang(self):
        return normalize_language(self.lang.text)

    def _update_report_mode(self, spinner, value):
        self._kundali_mode_requested = False
        forecast = value == "Forecast Period Specific"
        self.forecast_panel.height = dp(92) if forecast else dp(0)
        self.forecast_panel.opacity = 1 if forecast else 0
        self.forecast_panel.disabled = not forecast
        if hasattr(self, "status"):
            self.status.text = "Report type selected: " + value + "."

    def _update_reading_type(self, spinner, value):
        # Compatibility callback for older callers; the new UI uses one selector.
        self._kundali_mode_requested = False
        if hasattr(self, "status"):
            self.status.text = "Reading type selected: " + value + "."


    def _toggle_palm_photos(self, checkbox, active):
        self.palm_photo_enabled = bool(active)
        self.palm_photo_card.height = dp(288)
        self.palm_photo_card.opacity = 1
        self.palm_photo_card.disabled = not active
        if not active:
            try:
                delete_palm_photo_files(self.user_data_dir)
            except Exception as exc:
                if hasattr(self, "status"):
                    self.status.text = "Could not remove private palm photos: " + str(exc)[:100]
            self.palm_photo_paths = {"left": None, "right": None}
            for hand in ("left", "right"):
                self.palm_photo_preview[hand].source = ""
                self.palm_photo_preview[hand].reload()
                self.palm_photo_status[hand].text = "Optional • not attached"
        if hasattr(self, "status"):
            self.status.text = "Palm photo attachment enabled." if active else "Palm photos are optional."

    def select_palm_photo(self, hand):
        """Use Android's Storage Access Framework so the selected URI is granted to the app."""
        self.palm_photo_status[hand].text = "Opening secure image picker…"
        self.status.text = "Choose the " + hand + " palm image."
        try:
            from kivy.utils import platform
            if platform == "android":
                from android import activity
                from jnius import autoclass
                Intent = autoclass("android.content.Intent")
                intent = Intent(Intent.ACTION_OPEN_DOCUMENT)
                intent.addCategory(Intent.CATEGORY_OPENABLE)
                intent.setType("image/*")
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                intent.addFlags(Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
                self._pending_palm_hand = hand
                self._palm_photo_activity = activity
                if not getattr(self, "_palm_photo_result_bound", False):
                    activity.bind(on_activity_result=self._on_android_photo_result)
                    self._palm_photo_result_bound = True
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                PythonActivity.mActivity.startActivityForResult(intent, 0x4A53)
                return
            from plyer import filechooser
            filechooser.open_file(
                on_selection=lambda selection, selected_hand=hand:
                    self._on_palm_photo_selected(selected_hand, selection),
                filters=["image/*"],
            )
        except Exception as exc:
            self.palm_photo_status[hand].text = "Picker unavailable"
            self.status.text = "Photo picker could not open: " + str(exc)[:150]

    def _on_android_photo_result(self, request_code, result_code, intent):
        """Receive the SAF result and retain its read grant before opening the URI."""
        if request_code != 0x4A53:
            return
        hand = getattr(self, "_pending_palm_hand", None)
        self._pending_palm_hand = None
        if hand not in ("left", "right"):
            return
        if result_code != -1 or intent is None:
            self.palm_photo_status[hand].text = "No image selected"
            self.status.text = "Palm image selection cancelled."
            return
        try:
            uri = intent.getData()
            if uri is None:
                raise ValueError("Android did not return an image URI.")
            uri_text = str(uri.toString())
            try:
                from jnius import autoclass
                Intent = autoclass("android.content.Intent")
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                grant_flags = int(intent.getFlags()) & int(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                if grant_flags:
                    PythonActivity.mActivity.getContentResolver().takePersistableUriPermission(uri, grant_flags)
            except Exception:
                # The transient grant returned by ACTION_OPEN_DOCUMENT remains valid
                # for this callback even when a provider disallows persistable grants.
                pass
            self._on_palm_photo_selected(hand, [uri_text])
        except Exception as exc:
            self.palm_photo_paths[hand] = None
            self.palm_photo_status[hand].text = "Upload failed • choose again"
            self.status.text = "Android image selection failed: " + str(exc)[:150]

    def _copy_selected_photo(self, source, destination):
        """Copy a filesystem image or Android content URI into app-private storage."""
        import mimetypes
        from urllib.parse import unquote
        mime = ""
        if source.startswith("content://"):
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Uri = autoclass("android.net.Uri")
                resolver = PythonActivity.mActivity.getContentResolver()
                uri = Uri.parse(source)
                mime = str(resolver.getType(uri) or "")
                if mime and not mime.startswith("image/"):
                    raise ValueError("Please select an image file, not a document.")
                stream = resolver.openInputStream(uri)
                if stream is None:
                    raise ValueError("Android could not open this image. Please select it again.")
                total = 0
                try:
                    # Read with InputStream.read() rather than importing jnius.jarray.
                    # Some packaged PyJNIus builds do not expose jarray as an import,
                    # which caused valid SAF selections to fail on-device.
                    with open(destination, "wb") as target:
                        while True:
                            value = int(stream.read())
                            if value < 0:
                                break
                            total += 1
                            if total > 20 * 1024 * 1024:
                                raise ValueError("Each palm image must be 20 MB or smaller.")
                            target.write(bytes((value,)))
                finally:
                    stream.close()
            except ImportError as exc:
                raise ValueError("Android image access is unavailable. Reopen the picker and try again.") from exc
        else:
            raw_source = unquote(source.split("?", 1)[0])
            path = raw_source[7:] if raw_source.startswith("file://") else raw_source
            if os.path.isfile(path):
                total = os.path.getsize(path)
                if total <= 0 or total > 20 * 1024 * 1024:
                    raise ValueError("Each palm image must be between 1 byte and 20 MB.")
                mime = mimetypes.guess_type(path)[0] or ""
                if mime and not mime.startswith("image/"):
                    raise ValueError("Please select an image file, not a document.")
                shutil.copyfile(path, destination)
            else:
                # Some Android providers return a URI-like path rather than a
                # readable filesystem path. Resolve it through ContentResolver.
                try:
                    from jnius import autoclass
                    PythonActivity = autoclass("org.kivy.android.PythonActivity")
                    Uri = autoclass("android.net.Uri")
                    resolver = PythonActivity.mActivity.getContentResolver()
                    uri = Uri.parse(raw_source)
                    mime = str(resolver.getType(uri) or "")
                    if mime and not mime.startswith("image/"):
                        raise ValueError("Please select an image file, not a document.")
                    stream = resolver.openInputStream(uri)
                    if stream is None:
                        raise ValueError("Android could not open this image. Please choose it again.")
                    total = 0
                    try:
                        with open(destination, "wb") as target:
                            while True:
                                value = int(stream.read())
                                if value < 0:
                                    break
                                total += 1
                                if total > 20 * 1024 * 1024:
                                    raise ValueError("Each palm image must be 20 MB or smaller.")
                                target.write(bytes((value,)))
                    finally:
                        stream.close()
                except ImportError as exc:
                    raise ValueError("Android image access is unavailable. Please choose the image again.") from exc
        if total <= 0:
            raise ValueError("The selected image is empty.")
        # Verify/decode and normalize common image formats so the in-app preview is reliable.
        try:
            from PIL import Image as PILImage
            with PILImage.open(destination) as image:
                image.seek(0)
                image.convert("RGB").save(destination + ".preview.jpg", "JPEG", quality=90)
            preview_path = destination + ".preview.jpg"
        except Exception:
            preview_path = destination
        extension = mimetypes.guess_extension(mime) if mime else ""
        if not extension:
            extension = os.path.splitext(source.split("?", 1)[0])[1].lower()
        if not extension or len(extension) > 8:
            extension = ".img"
        return extension, total, preview_path

    def _on_palm_photo_selected(self, hand, selection):
        if not selection:
            self.palm_photo_status[hand].text = "No image selected"
            return
        source = str(selection[0] if isinstance(selection, (list, tuple)) else selection)
        self.palm_photo_status[hand].text = "Receiving image…"
        self.status.text = "Receiving " + hand + " palm image…"
        def receive_image(_dt):
            destination = None
            preview_path = None
            try:
                folder = os.path.join(self.user_data_dir, "palm_photos")
                os.makedirs(folder, exist_ok=True)
                destination = os.path.join(folder, hand + "_palm")
                extension, size, preview_path = self._copy_selected_photo(source, destination)
                final_path = destination + extension
                if os.path.exists(final_path):
                    os.remove(final_path)
                os.replace(destination, final_path)
                # Keep the normalized preview as the visible thumbnail; the original
                # image remains the validated attachment used by report generation.
                if preview_path and os.path.isfile(preview_path):
                    preview_final = final_path + ".preview.jpg"
                    if preview_path != preview_final:
                        os.replace(preview_path, preview_final)
                    self.palm_photo_preview[hand].source = preview_final
                else:
                    self.palm_photo_preview[hand].source = final_path
                self.palm_photo_preview[hand].reload()
                self.palm_photo_paths[hand] = final_path
                self.palm_photo_status[hand].text = "✓ Received • " + str(round(size / 1024)) + " KB"
                self.status.text = hand.title() + " palm image received and attached."
            except Exception as exc:
                for path in (destination, preview_path):
                    if path and os.path.exists(path):
                        try: os.remove(path)
                        except OSError: pass
                self.palm_photo_paths[hand] = None
                self.palm_photo_status[hand].text = "Upload failed • choose again"
                self.status.text = "Could not receive " + hand + " palm image: " + str(exc)[:150]
        Clock.schedule_once(receive_image, .05)

    def generate(self,*_):
        data={k:getattr(v, "value", v.text).strip() for k,v in self.fields.items()}
        verified_place = getattr(self, "_birthplace_verified", None)
        if verified_place and verified_place.get("display_name") == data.get("place", "").strip():
            data["birthplace_selection"] = dict(verified_place)
        is_kundali_action = bool(getattr(self, "_kundali_mode_requested", False))
        selected_scope = None if is_kundali_action else self.report_mode.selected_value
        selected_sections = self._selected_kundali_sections() if is_kundali_action else []
        try:
            from core.report_workflow import resolve_generation_workflow
            workflow = resolve_generation_workflow(
                action="kundali" if is_kundali_action else "report",
                report_type=None if is_kundali_action else selected_scope,
                forecast_period=None if is_kundali_action else self.forecast_period.selected_value,
                kundali_sections=selected_sections,
                current_year=datetime.now().year,
            )
        except ValueError as exc:
            self.status.text = str(exc)
            return
        mode = workflow["mode"]
        reading_type = workflow["reading_type"]
        forecast_scope = workflow["forecast_scope"]
        data["kundali_mode"] = workflow["action"] == "kundali"
        data["kundali_sections"] = list(workflow["kundali_sections"])
        data["gender"] = self.gender.text if hasattr(self, "gender") else "Prefer not to say"
        data["report_scope"] = "Kundali Generation" if data["kundali_mode"] else selected_scope
        data["forecast_year"] = workflow["forecast_year"]
        data["forecast_period"] = workflow["forecast_period"]
        if data["kundali_mode"] and not data["kundali_sections"]:
            self.status.text = "Select at least one Kundali section before generating the report."
            return
        required = missing_report_fields(data, mode, reading_type)
        if required:
            self.status.text = "Required for this report: " + ", ".join(required) + "."
            return
        try:
            if data.get("date"):
                datetime.strptime(data["date"], "%Y-%m-%d")
            if data.get("time"):
                try:
                    datetime.strptime(data["time"], "%H:%M:%S")
                except ValueError:
                    datetime.strptime(data["time"], "%H:%M")
                    data["time"] += ":00"
            if mode == "Overall prediction" or reading_type in ("Integrated reading", "Astrology", "Traditional Remedies & Guidance"):
                if not data.get("time"):
                    raise ValueError("Enter birth time in HH:MM or HH:MM:SS format.")
                if not data.get("place"):
                    raise ValueError("Enter birthplace for an astrology-based report.")
        except ValueError as exc:
            self.status.text = "Check birth details: " + str(exc)[:150]
            return

        # Palm photos are optional; if enabled, require both left and right images.
        for hand in (("left", "right") if self.palm_photo_enabled else ()):
            photo_path = (getattr(self, "palm_photo_paths", {}) or {}).get(hand)
            try:
                valid_photo = bool(photo_path and os.path.isfile(photo_path) and
                                   0 < os.path.getsize(photo_path) <= 20 * 1024 * 1024)
            except OSError:
                valid_photo = False
            if not valid_photo:
                if hasattr(self, "palm_photo_status"):
                    self.palm_photo_status[hand].text = "Choose a valid image"
                self.status.text = "Palm photos are enabled: select valid LEFT and RIGHT images (maximum 20 MB each)."
                return
            data[hand + "_palm_photo"] = photo_path

        self._kundali_mode_requested = False
        data["left_palm"] = {
            key: widget.text for key, widget in self.palm_fields["left"].items()
        } if hasattr(self, "palm_fields") else {}
        data["right_palm"] = {
            key: widget.text for key, widget in self.palm_fields["right"].items()
        } if hasattr(self, "palm_fields") else {}
        data["left_palm_photo"] = (getattr(self, "palm_photo_paths", {}) or {}).get("left") if self.palm_photo_enabled else None
        data["right_palm_photo"] = (getattr(self, "palm_photo_paths", {}) or {}).get("right") if self.palm_photo_enabled else None
        data["reading_type"] = reading_type
        data["report_mode"] = mode
        data["forecast_scope"] = forecast_scope
        data["forecast_years"] = workflow["forecast_years"]
        self.generate_btn.disabled = True
        self.generate_kundali_btn.disabled = True
        astrology_required = (
            mode == "Overall prediction" or forecast_scope or
            reading_type in (
                "Integrated reading", "Astrology",
                "Comparative Integrated Predictions",
                "Traditional Remedies & Guidance",
            )
        )
        self.status.text = (
            "Calculating report • Resolving birthplace and historical timezone…"
            if astrology_required else "Calculating report…"
        )
        threading.Thread(
            target=self._calculate,
            args=(data, self.selected_lang(), mode, reading_type),
            daemon=True,
        ).start()

    def _calculate(self,data,lang,mode="Detailed report",reading_type="Integrated reading"):
        stage = "preparing report inputs"
        try:
            code = lang if lang in ("en", "bn", "hi") else "en"
            chart = {}
            report = {}
            remedy_list = []
            numerology, palm_inputs = calculate_report_inputs(
                data.get("name", ""), data.get("date", ""),
                data.get("left_palm"), data.get("right_palm")
            )

            astrology_required = (
                mode == "Overall prediction" or data.get("forecast_scope") or
                reading_type in ("Integrated reading", "Astrology", "Comparative Integrated Predictions", "Traditional Remedies & Guidance")
            )
            if astrology_required:
                stage = "resolving birthplace"
                lat, lon, place_label = resolve_birthplace(
                    data.get("place", ""), selected=data.get("birthplace_selection")
                )
                utc = local_to_utc(
                    data["date"], data["time"], lat, lon, place_label,
                )
                stage = "calculating astrology"
                chart = calculate_chart(utc, lat, lon)
                report = synthesize(chart)
                remedy_list = remedies(chart)
                remedy_list = build_cross_system_remedies(numerology, palm_inputs, remedy_list)

            stage = "building selected report"
            if data.get("forecast_scope"):
                section = build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code,
                    start_year=data.get("forecast_year"), years=data.get("forecast_years", 1),
                    forecast_kind=data.get("forecast_period", "yearly"),
                )
            elif data.get("kundali_mode"):
                section = build_kundali_report(
                    chart, data.get("date", ""), code,
                    selected_sections=data.get("kundali_sections"),
                )
            elif reading_type == "Traditional Remedies & Guidance":
                section = build_traditional_remedy_report(chart, code)
            elif mode == "Overall prediction":
                section = build_overall_prediction(chart, numerology, palm_inputs, remedy_list, code)
                section += "\n\n" + build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code,
                    start_year=datetime.now().year, years=1,
                )
            elif reading_type == "Comparative Integrated Predictions":
                section = ""
            elif reading_type == "Integrated reading":
                unified = build_unified_section(chart, numerology, palm_inputs, remedy_list, code)
                localized_report = self.format_report(
                    data, place_label, chart, report, remedy_list, code, lat, lon,
                    include_summary=False,
                )
                future = build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code
                )
                section = unified + "\n\n" + localized_report + "\n\n" + future
            elif reading_type == "Astrology":
                section = self.format_report(
                    data, place_label, chart, report, remedy_list, code, lat, lon,
                    include_summary=True,
                )
                section += "\n\n" + build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code
                )
            elif reading_type == "Numerology":
                section = build_numerology_report(numerology, code)
            else:
                section = build_palmistry_report(palm_inputs, code, {"left": data.get("left_palm_photo"), "right": data.get("right_palm_photo")})

            if reading_type == "Comparative Integrated Predictions":
                section = build_special_comparative_report(
                    chart, numerology, palm_inputs, remedy_list, code
                )
                section += "\n\n" + build_integrated_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code,
                    start_year=data.get("forecast_year"),
                    years=data.get("forecast_years", 1),
                    forecast_kind=data.get("forecast_period", "both"),
                )
            elif reading_type == "Integrated reading" and not data.get("forecast_scope"):
                section += "\n\n" + build_special_comparative_report(
                    chart, numerology, palm_inputs, remedy_list, code
                )
            section = localize_report_output(section, code)

            if not astrology_required:
                location_heading = {
                    "en": "Birthplace lookup is not required for this reading.",
                    "bn": "এই পাঠের জন্য জন্মস্থানের অনলাইন অনুসন্ধান প্রয়োজন নেই।",
                    "hi": "इस रीडिंग के लिए जन्मस्थान की खोज आवश्यक नहीं है।",
                }[code]
            else:
                location_heading = {
                    "en": "Birthplace coordinates verified; historical local time converted with IANA timezone rules.",
                    "bn": "জন্মস্থানের স্থানাঙ্ক যাচাই করা হয়েছে; ঐতিহাসিক স্থানীয় সময় IANA সময়-অঞ্চলের নিয়মে রূপান্তরিত হয়েছে।",
                    "hi": "जन्मस्थान निर्देशांक सत्यापित; ऐतिहासिक स्थानीय समय IANA समय-क्षेत्र नियमों से बदला गया।",
                }[code]

            attached = [
                hand.title() for hand in ("left", "right")
                if data.get(hand + "_palm_photo")
            ]
            if attached:
                hands = " and ".join(attached)
                photo_note = {
                    "en": "Optional palm photo references attached: " + hands + ". Photos are not automatically interpreted.",
                    "bn": "ঐচ্ছিক হাতের ছবির রেফারেন্স সংযুক্ত: " + hands + "। ছবির স্বয়ংক্রিয় ব্যাখ্যা করা হয় না।",
                    "hi": "वैकल्पिक हथेली फोटो संदर्भ संलग्न: " + hands + "। तस्वीरों का स्वचालित विश्लेषण नहीं होता।",
                }[code]
            else:
                photo_note = {
                    "en": "Palm photographs were not attached; they are optional.",

                    "bn": "হাতের ছবি সংযুক্ত করা হয়নি; এগুলি ঐচ্ছিক।",

                    "hi": "हथेली की तस्वीरें संलग्न नहीं हैं; ये वैकल्पिक हैं।",

                }[code]
            gender_label = data.get("gender", "Prefer not to say")
            gender_note = {"en":"Gender / identity: ","bn":"লিঙ্গ / পরিচয়: ","hi":"लिंग / पहचान: "}[code] + gender_label
            text = apply_script_fonts(location_heading + "\n" + gender_note + "\n\n" + photo_note + "\n\n" + section)
            Clock.schedule_once(lambda dt:self._show_report(text,data,chart,report,lang),0)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            message = stage + ": " + type(exc).__name__ + ": " + str(exc)
            Clock.schedule_once(lambda dt:self._error(message),0)
    def _error(self,message):
        self.generate_btn.disabled=False; self.generate_kundali_btn.disabled=False; self.status.text="Could not calculate: "+message[:180]
    def _display_report_text(self, text):
        """Display readable report text, using Android's native Indic shaping on phones."""
        self.output.text = text
        self.output.markup = True
        self.report_scroll.clear_widgets()
        try:
            from kivy.utils import platform
            if platform == "android":
                from core.android_text_renderer import render_android_text_bitmap, split_markup_pages
                width = max(240, int(self.report_scroll.width or (Window.width - dp(48))))
                folder = os.path.join(self.user_data_dir, "report_previews")
                os.makedirs(folder, exist_ok=True)
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                page_stack = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
                page_stack.bind(minimum_height=page_stack.setter("height"))
                for page_index, page_text in enumerate(split_markup_pages(text)):
                    preview_path = os.path.join(folder, "report_" + stamp + "_" + str(page_index) + ".png")
                    height = render_android_text_bitmap(page_text, preview_path, width, font_size_sp=14)
                    preview = Image(source=preview_path, size_hint=(1, None), height=height,
                                    allow_stretch=True, keep_ratio=False)
                    page_stack.add_widget(preview)
                self.report_scroll.add_widget(page_stack)
                self._report_native_image = page_stack
                return True
        except Exception as exc:
            self._native_report_error = str(exc)
            print("JYOTISANGAM_NATIVE_REPORT_FALLBACK: " + str(exc), flush=True)
        self.report_scroll.add_widget(self.output)
        self._report_native_image = None
        return False

    def _show_report(self,text,data,chart,report,lang):
        # Calculation runs off the UI thread; only report display is scheduled here.
        self.generate_btn.disabled=False; self.generate_kundali_btn.disabled=False; self.report_text=text
        has_report = bool(str(text).strip())
        self.copy_report_button.disabled = not has_report
        self.pdf_export_button.disabled = not has_report
        self.txt_export_button.disabled = not has_report
        self.docx_export_button.disabled = not has_report
        self.share_report_button.disabled = not has_report
        # Normal Text View is compulsory; PDF export is optional. XML view is removed.
        native_shaping = self._display_report_text(text)
        self.status.text = (
            "Report ready • Normal Text View with Android script shaping. PDF export is optional."
            if native_shaping else
            "Report ready • Normal Text View. PDF export is optional."
        )
        self.screen_manager.current="report"
        self.last_report_metadata = {"name": data.get("name", ""), "birth_date": data.get("date", ""), "birth_time": data.get("time", ""), "language": lang, "place": data.get("place", ""), "ayanamsa": chart.get("ayanamsa", ""), "report_scope": data.get("report_scope", ""), "reading_type": data.get("reading_type", ""), "forecast_year": data.get("forecast_year", ""), "forecast_years": data.get("forecast_years", ""), "forecast_period": data.get("forecast_period", ""), "left_palm_photo": os.path.basename(data.get("left_palm_photo", "")), "right_palm_photo": os.path.basename(data.get("right_palm_photo", ""))}
        for key,button in self.nav_buttons.items():
            button.background_color=(.88,.70,.39,1) if key=="report" else (.16,.17,.32,1)
        if self._save_report_history:
            self.report_history.insert(0,{"name":data.get("name", ""),"date":data.get("date", ""),"text":text,"metadata":{key:self.last_report_metadata.get(key,"") for key in ("language","report_scope","reading_type","forecast_year","forecast_years","forecast_period")}})
            del self.report_history[20:]
            try:
                from core.report_history_store import save_history
                save_history(self._report_history_path, self.report_history)
            except Exception as exc:
                self.status.text = "Report ready; history could not be saved: " + str(exc)[:100]
        else:
            self.report_history = []
    def format_report(self,data,place,chart,rep,remedies,lang,lat,lon,include_summary=True):
        headings={
          "en":{"strong":"STRONG POINTS","weak":"WEAK POINTS","problems":"PROBLEMS TO WATCH","systems":"COMPARATIVE ASTROLOGY METHOD SUITE","remedies":"YANTRA & MANTRA REMEDIES","con":"SANGAM CONCORDANCE INDEX","positions":"VEDIC PLANETARY POSITIONS","birth":"Birth","coords":"Coordinates","note":"Note: Interpretations are traditional and reflective, not guaranteed outcomes. Avoid costly or coercive remedies.","approx":"Calculation is approximate; verify important chart details with a precision ephemeris.","karaka":"Chara Karakas"},
          "bn":{"strong":"শক্তিশালী দিক","weak":"দুর্বল দিক","problems":"যে সমস্যাগুলিতে সতর্ক থাকবেন","systems":"তুলনামূলক জ্যোতিষ পদ্ধতি","remedies":"যন্ত্র ও মন্ত্রের প্রতিকার","con":"সঙ্গম সামঞ্জস্য সূচক","positions":"বৈদিক গ্রহের অবস্থান","birth":"জন্ম","coords":"স্থানাঙ্ক","note":"দ্রষ্টব্য: ব্যাখ্যাগুলি ঐতিহ্যভিত্তিক ও চিন্তামূলক; নিশ্চিত ফল নয়। ব্যয়বহুল বা জবরদস্তিমূলক প্রতিকার এড়িয়ে চলুন।","approx":"গণনা আনুমানিক; গুরুত্বপূর্ণ তথ্য নির্ভুল এফেমেরিস দিয়ে যাচাই করুন।","karaka":"চর কারক"},
          "hi":{"strong":"मजबूत पक्ष","weak":"कमज़ोर पक्ष","problems":"ध्यान देने योग्य समस्याएँ","systems":"तुलनात्मक ज्योतिष पद्धति","remedies":"यंत्र और मंत्र उपाय","con":"संगम सहमति सूचकांक","positions":"वैदिक ग्रह स्थिति","birth":"जन्म","coords":"निर्देशांक","note":"नोट: ये पारंपरिक और चिंतनपरक व्याख्याएँ हैं, निश्चित परिणाम नहीं। महँगे या दबावपूर्ण उपायों से बचें।","approx":"गणना अनुमानित है; महत्वपूर्ण कुंडली विवरण को सटीक एफेमेरिस से जाँचें।","karaka":"चर कारक"}}
        h=headings[lang]
        signs_bn=["মেষ","বৃষ","মিথুন","কর্কট","সিংহ","কন্যা","তুলা","বৃশ্চিক","ধনু","মকর","কুম্ভ","মীন"]
        signs_hi=["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
        planets_bn={"Sun":"সূর্য","Moon":"চন্দ্র","Mars":"মঙ্গল","Mercury":"বুধ","Jupiter":"বৃহস্পতি","Venus":"শুক্র","Saturn":"শনি"}
        planets_hi={"Sun":"सूर्य","Moon":"चन्द्र","Mars":"मंगल","Mercury":"बुध","Jupiter":"बृहस्पति","Venus":"शुक्र","Saturn":"शनि"}
        system_names={"en":["Vedic (Sidereal)","Western (Tropical)","KP-inspired","Jaimini-inspired","Vimshottari Dasha","Numerology","Chinese Zodiac"],
          "bn":["বৈদিক (নিরয়ণ)","পাশ্চাত্য (সায়ন)","কেপি-অনুপ্রাণিত","জৈমিনি-অনুপ্রাণিত","বিংশোত্তরী দশা","সংখ্যাতত্ত্ব","চীনা রাশিচক্র"],
          "hi":["वैदिक (निरयण)","पाश्चात्य (ट्रॉपिकल)","केपी-आधारित","जैमिनी-आधारित","विंशोत्तरी दशा","अंक ज्योतिष","चीनी राशि"]}
        key_names={"ascendant":{"bn":"লগ্ন","hi":"लग्न"},"moon_sign":{"bn":"চন্দ্র রাশি","hi":"चन्द्र राशि"},"nakshatra":{"bn":"নক্ষত্র","hi":"नक्षत्र"},"pada":{"bn":"পদ","hi":"पद"},"nakshatra_lord":{"bn":"নক্ষত্র অধিপতি","hi":"नक्षत्र स्वामी"},"sub_lord":{"bn":"সাব লর্ড","hi":"सब लॉर्ड"},"sun_sign":{"bn":"সূর্য রাশি","hi":"सूर्य राशि"},"life_path":{"bn":"জীবনপথ সংখ্যা","hi":"जीवन पथ अंक"},"birth_number":{"bn":"জন্ম সংখ্যা","hi":"जन्मांक"},"animal":{"bn":"প্রাণী","hi":"पशु"},"element":{"bn":"তত্ত্ব","hi":"तत्व"},"birth_mahadasha":{"bn":"জন্মকালীন মহাদশা","hi":"जन्म महादशा"},"balance_years":{"bn":"অবশিষ্ট বছর","hi":"शेष वर्ष"},"sequence":{"bn":"দশার ক্রম","hi":"दशा क्रम"}}
        out=[f"[b][color=F4D27A]JyotiSangam • {safe_markup(data['name'])}[/color][/b]",f"{h['birth']}: {data['date']} {data['time']} • {safe_markup(place)}",f"{h['coords']}: {lat:.3f}, {lon:.3f} • Ayanamsa approx. {chart['ayanamsa']}°",""]
        if include_summary:
            for key in ("strong","weak","problems"):
                out.append(f"[b][color=F4D27A]{h[key]}[/color][/b]")
                relevant=([r for r in chart["strength_rows"] if r["score"]>=2] if key=="strong" else [r for r in chart["strength_rows"] if r["score"]<=-1])
                if relevant:
                    for row in relevant[:4]: out.append("• "+build_astro_bullet(key,row,lang))
                elif key=="strong":
                    out.append("• "+{"en":"Strengths can emerge through consistent effort and context.","bn":"নিয়মিত প্রচেষ্টা ও বাস্তব প্রেক্ষাপটে শক্তি বিকশিত হতে পারে।","hi":"निरंतर प्रयास और परिस्थिति से क्षमताएँ विकसित हो सकती हैं।"}[lang])
                elif key=="weak":
                    out.append("• "+{"en":"No major weakness is flagged by this simplified model.","bn":"এই সরল মডেলে বড় দুর্বলতা চিহ্নিত হয়নি।","hi":"इस सरल मॉडल में कोई बड़ी कमजोरी नहीं दिखी।"}[lang])
                else:
                    out.append("• "+{"en":"No dominant challenge is flagged by this simplified model.","bn":"এই সরল মডেলে প্রধান কোনো সমস্যা চিহ্নিত হয়নি।","hi":"इस सरल मॉडल में कोई प्रमुख समस्या नहीं दिखी।"}[lang])
                out.append("")
            out.append(f"[b][color=F4D27A]{h['con']}[/color][/b]")
        con={"en":rep["concordance_label"],"bn":["পদ্ধতিগুলির মধ্যে কম মিল","কিছু মিল পাওয়া যায়","মাঝারি মাত্রায় মিল","একাধিক পদ্ধতিতে অনুরূপ বিষয়"][rep["concordance"]],"hi":["पद्धतियों में कम समानता","कुछ समानता","मध्यम समानता","कई पद्धतियों में समान संकेत"][rep["concordance"]]}[lang]
        if include_summary:
            out.append(f"{con} ({rep['concordance']}/3) — "+{"en":"thematic agreement, not a probability.","bn":"এটি বিষয়গত মিল, কোনো সম্ভাব্যতার হার নয়।","hi":"यह विषयगत समानता है, कोई संभावना प्रतिशत नहीं।"}[lang])
        out.append(""); out.append(f"[b][color=F4D27A]{h['systems']}[/color][/b]")
        for idx,(name,info) in enumerate(chart["systems"].items()):
            display_name = system_names[lang][idx] if idx < len(system_names[lang]) else name
            out.append(f"• [b]{display_name}[/b]")
            for k,v in info.items():
                if k in ("positions","strengths","chara_karakas","note"): continue
                value=v
                if isinstance(v,list):
                    if k=="sequence" and lang!="en":
                        value=", ".join((planets_bn if lang=="bn" else planets_hi).get(x,x) for x in v)
                    elif v and isinstance(v[0], dict):
                        value="; ".join(", ".join(f"{key}={item}" for key,item in row.items()) for row in v)
                    else:
                        value=", ".join(str(item) for item in v)
                elif isinstance(v,dict):
                    value=", ".join(f"{key}={item}" for key,item in v.items())
                if k=="birth_mahadasha" and lang!="en": value=(planets_bn if lang=="bn" else planets_hi).get(v,v)
                if k in ("ascendant","moon_sign","sun_sign") and lang!="en" and v in SIGNS:
                    value=(signs_bn if lang=="bn" else signs_hi)[SIGNS.index(v)]
                if k in ("animal","element") and lang!="en":
                    animals={"Rat":{"bn":"ইঁদুর","hi":"चूहा"},"Ox":{"bn":"ষাঁড়","hi":"बैल"},"Tiger":{"bn":"বাঘ","hi":"बाघ"},"Rabbit":{"bn":"খরগোশ","hi":"खरगोश"},"Dragon":{"bn":"ড্রাগন","hi":"ड्रैगन"},"Snake":{"bn":"সাপ","hi":"साँप"},"Horse":{"bn":"ঘোড়া","hi":"घोड़ा"},"Goat":{"bn":"ছাগল","hi":"बकरी"},"Monkey":{"bn":"বানর","hi":"बंदर"},"Rooster":{"bn":"মোরগ","hi":"मुर्गा"},"Dog":{"bn":"কুকুর","hi":"कुत्ता"},"Pig":{"bn":"শূকর","hi":"सूअर"}}
                    elements={"Wood":{"bn":"কাঠ","hi":"काष्ठ"},"Fire":{"bn":"অগ্নি","hi":"अग्नि"},"Earth":{"bn":"পৃথিবী","hi":"पृथ्वी"},"Metal":{"bn":"ধাতু","hi":"धातु"},"Water":{"bn":"জল","hi":"जल"}}
                    value=(animals if k=="animal" else elements).get(v,{}).get(lang,v)
                label=key_names.get(k,{}).get(lang,k.replace("_"," ").title())
                out.append(f"   {label}: {value}")
            if name=="Jaimini-inspired":
                role_names={
                    "bn":{"Atmakaraka":"আত্মকারক","Amatyakaraka":"অমাত্যকারক","Bhratrikaraka":"ভ্রাতৃকারক","Matrikaraka":"মাতৃকারক","Putrakaraka":"পুত্রকারক","Gnatikaraka":"জ্ঞাতিকারক","Darakaraka":"দারকারক"},
                    "hi":{"Atmakaraka":"आत्मकारक","Amatyakaraka":"अमात्यकारक","Bhratrikaraka":"भ्रातृकारक","Matrikaraka":"मातृकारक","Putrakaraka":"पुत्रकारक","Gnatikaraka":"ज्ञातिकारक","Darakaraka":"दारकारक"}}
                karakas=", ".join(
                    (role_names.get(lang,{}).get(x["role"],x["role"]) if lang!="en" else x["role"])
                    +"="+((planets_bn if lang=="bn" else planets_hi).get(x["planet"],x["planet"]) if lang!="en" else x["planet"])
                    for x in info["chara_karakas"])
                out.append(f"   {h['karaka']}: "+karakas)
        out.append(""); out.append(f"[b][color=F4D27A]{h['positions']}[/color][/b]")
        from core.astro_engine import sign
        for p,v in chart["positions"].items():
            pname=(planets_bn if lang=="bn" else planets_hi).get(p,p) if lang!="en" else p
            sn=sign(v); sn=(signs_bn if lang=="bn" else signs_hi)[SIGNS.index(sn)] if lang!="en" else sn
            out.append(f"• {pname}: {v:.1f}° {sn}")
        if include_summary:
            out.append(""); out.append(f"[b][color=F4D27A]{h['remedies']}[/color][/b]")
            for r in remedies:
                pname=(planets_bn if lang=="bn" else planets_hi).get(r["planet"],r["planet"]) if lang!="en" else r["planet"]
                yantra=r["yantra"]
                if lang=="bn": yantra="ভক্তিমূলক মনোযোগের জন্য "+pname+" যন্ত্র; শৃঙ্খলা, ধৈর্য ও ইতিবাচক অভ্যাসের স্মারক।"
                if lang=="hi": yantra=pname+" यंत्र: अनुशासन, धैर्य और सकारात्मक आदतों पर ध्यान का पारंपरिक प्रतीक।"
                out.append(f"[b]{pname}[/b] — {yantra}")
                m=r["mantra"]
                out.extend(["1. "+m[0],"2. "+m[1],"3. "+m[2],"4. "+m[3],""])
    
        out.append(h["note"]); out.append(h["approx"])
        return "\n".join(out)
    def export_report(self, format_name):
        if not self.report_text:
            self.status.text = "Generate a report before exporting."
            return
        exporters = {
            "pdf": (export_pdf, "application/pdf"),
            "txt": (export_txt, "text/plain; charset=utf-8"),
            "docx": (export_docx, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        }
        if format_name not in exporters:
            self.status.text = "Unsupported report format."
            return
        exporter, mime_type = exporters[format_name]
        folder = os.path.join(self.user_data_dir, "reports")
        os.makedirs(folder, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(
            ch for ch in self.last_report_metadata.get("name", "report")
            if ch.isalnum() or ch in "-_"
        )[:40] or "report"
        filename = "JyotiSangam_" + safe_name + "_" + stamp + "." + format_name
        path = os.path.join(folder, filename)
        try:
            exporter(
                self.report_text, self.last_report_metadata, path,
                self.last_report_metadata.get("language", "en"),
            )
        except Exception as exc:
            self.status.text = format_name.upper() + " export failed; report remains available in Text View: " + str(exc)[:120]
            return
        try:
            destination = save_to_downloads(path, filename, mime_type)
            self.status.text = format_name.upper() + " downloaded to " + destination
        except RuntimeError:
            self.status.text = format_name.upper() + " saved in app-private reports storage: " + path
        except Exception as exc:
            self.status.text = format_name.upper() + " saved privately, but Downloads delivery failed: " + str(exc)[:100]

    def share_report(self, *_):
        if not self.report_text:
            self.status.text = "Generate a report before sharing."
            return
        from core.report_export import plain_report
        try:
            share_report_text(plain_report(self.report_text))
            self.status.text = "Android share sheet opened with the readable report text."
        except Exception as exc:
            self.status.text = "Report sharing unavailable: " + str(exc)[:120]

    def copy_report(self,*_):
        if self.report_text:
            from core.report_export import plain_report
            Clipboard.copy(plain_report(self.report_text))
            self.status.text="Readable report text copied to clipboard."
        else:
            self.status.text="Generate a report first."

    def show_history(self,*_):
        records=self.report_history
        self.history_output.text="\n\n".join(
            "[b]"+safe_markup(r.get("name",""))+" • "+r.get("date","")+"[/b]\n"+(" • ".join(safe_markup(str(r.get("metadata",{}).get(k,""))) for k in ("report_scope","reading_type") if r.get("metadata",{}).get(k))+"\n" if r.get("metadata") else "")+r.get("text","")
            for r in records
        ) if records else "No saved reports on this device yet."
        self._switch_screen("history")
        self.status.text=f"Showing {len(records)} saved report(s) from this device."
if __name__=="__main__": JyotiSangamApp().run()
