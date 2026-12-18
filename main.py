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
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from kivy.uix.popup import Popup
from core.astro_engine import calculate_chart, synthesize, remedies
from core.places import geocode, local_to_utc
from core.offline_places import offline_geocode
from core.report_policy import missing_report_fields
from core.script_fonts import apply_script_fonts
from core.localization import t, normalize_language
from core.unified_reading import calculate_report_inputs, build_unified_section, build_cross_system_remedies
from core.forecast_engine import build_future_forecast
from core.comparative_readings import palm_input_status
from core.report_modes import build_overall_prediction, build_numerology_report, build_palmistry_report
from core.output_localization import localize_report_output
from core.report_export import export_xml, export_pdf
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
FONT_BENGALI = "assets/fonts/NotoSansBengali.ttf"
FONT_DEVANAGARI = "assets/fonts/NotoSansDevanagari.ttf"

def register_ui_fonts():
    if os.path.isfile(FONT_BENGALI):
        LabelBase.register(name="JyotiBengali", fn_regular=FONT_BENGALI)
    else:
        print("JYOTISANGAM_FONT_MISSING Bengali: " + FONT_BENGALI, flush=True)
    if os.path.isfile(FONT_DEVANAGARI):
        LabelBase.register(name="JyotiDevanagari", fn_regular=FONT_DEVANAGARI)
    else:
        print("JYOTISANGAM_FONT_MISSING Devanagari: " + FONT_DEVANAGARI, flush=True)


class ScriptSpinnerOption(SpinnerOption):
    """Render each native-script language option with its matching font."""
    def __init__(self, **kwargs):
        value = kwargs.get("text", "")
        if value == "বাংলা":
            kwargs["font_name"] = "JyotiBengali"
        elif value in ("हिन्दी", "हिंदी"):
            kwargs["font_name"] = "JyotiDevanagari"
        super().__init__(**kwargs)

def mantra_welcome_screen():
    screen = Screen(name="welcome")
    layout = BoxLayout(orientation="vertical", padding=[dp(24), dp(28)], spacing=dp(16))
    with layout.canvas.before:
        Color(*PALETTE["background"])
        layout._welcome_bg = RoundedRectangle(pos=layout.pos, size=layout.size, radius=[dp(24)])
    layout.bind(pos=lambda *_: setattr(layout._welcome_bg, "pos", layout.pos),
                size=lambda *_: setattr(layout._welcome_bg, "size", layout.size))
    layout.add_widget(Label(text="[color=E6C77A]✦  J Y O T I S A N G A M  ✦[/color]",
        markup=True, font_size="15sp", size_hint_y=.22, halign="center", valign="middle"))
    layout.add_widget(Label(text="[color=F3D58A]ॐ[/color]", markup=True,
        font_size="58sp", size_hint_y=.23, halign="center"))
    layout.add_widget(Label(text="[b][color=FFF3D2]ॐ गं गणपतये नमः[/color][/b]",
        markup=True, font_size="27sp", size_hint_y=.18, font_name="JyotiDevanagari",
        halign="center", valign="middle"))
    layout.add_widget(Label(text="[color=E7C987]ওঁ গং গণপতয়ে নমঃ[/color]",
        markup=True, font_size="23sp", size_hint_y=.15, font_name="JyotiBengali",
        halign="center", valign="middle"))
    layout.add_widget(Label(text="[color=E8E4F4]Om Gam Ganapataye Namah[/color]",
        markup=True, font_size="20sp", size_hint_y=.13, halign="center", valign="middle"))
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

def translated_bullet(kind,row,lang):
    p=row["planet"]; s=row["sign"]; h=row["house"]
    if lang=="bn":
        pn=PLANET_BN[p]; sn=SIGN_BN[SIGNS.index(s)]
        if kind=="strong": return f"ভাব {h}-এ {sn} রাশিতে {pn}-এর অবস্থান সহায়ক হতে পারে।"
        if kind=="weak": return f"ভাব {h}-এ {sn} রাশিতে {pn}-এর ক্ষেত্রে সচেতন প্রচেষ্টা প্রয়োজন হতে পারে।"
        return f"{pn}-সম্পর্কিত বিষয়ে ভাব {h}-এর ক্ষেত্রগুলি—ধৈর্য ও যত্নের সঙ্গে সামলান।"
    if lang=="hi":
        pn=PLANET_HI[p]; sn=SIGN_HI[SIGNS.index(s)]
        if kind=="strong": return f"भाव {h} में {sn} राशि का {pn} सहायक स्थिति दर्शाता है।"
        if kind=="weak": return f"भाव {h} में {sn} राशि के {pn} से जुड़े विषयों पर सचेत प्रयास उपयोगी हो सकता है।"
        return f"{pn} से जुड़े भाव {h} के विषयों में धैर्य और सावधानी रखें।"
    if kind=="strong": return f'{p} has a supportive placement in {s} (house {h}).'
    if kind=="weak": return f'{p} may need conscious development in {s} (house {h}).'
    return f'{p}-related themes in house {h} may call for care and patience.'
class JyotiSangamApp(App):
    def on_start(self):
        # App access is available without a network. Online lookup is the default,
        # while the user may switch to the bundled offline location gazetteer.
        if hasattr(self, "status"):
            self.status.text = "Ready • Online mode is default; Offline mode is available."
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

    def _internet_available(self):
        try:
            return internet_is_available() is True
        except Exception:
            return False

    def _format_connectivity_diagnostics(self, diagnostics):
        if not diagnostics:
            return "Diagnostics are not available yet."
        lines = [
            "Android detected: " + ("YES" if diagnostics.get("android_detected") else "NO"),
            "Android network: " + str(diagnostics.get("android_validation", "not checked")),
            "HTTPS probe: " + ("reachable" if diagnostics.get("https_reachable") else "failed"),
        ]
        if diagnostics.get("https_status") is not None:
            lines.append("HTTPS status: " + str(diagnostics["https_status"]))
        if diagnostics.get("android_error"):
            lines.append("Android API error: " + diagnostics["android_error"][:220])
        if diagnostics.get("https_error"):
            lines.append("HTTPS error: " + diagnostics["https_error"][:220])
        return "\n".join(lines)

    def _copy_connectivity_diagnostics(self, *_):
        text = self._format_connectivity_diagnostics(getattr(self, "_last_connectivity_diagnostics", None))
        Clipboard.copy("JyotiSangam connectivity diagnostics\n" + text)
        self._connection_label.text = "Diagnostics copied. Share this text for troubleshooting.\n\n" + text

    def _show_connection_gate(self, message):
        popup = getattr(self, "_connection_popup", None)
        display = message
        diagnostics = getattr(self, "_last_connectivity_diagnostics", None)
        if diagnostics and not diagnostics.get("connected"):
            display += "\n\n" + self._format_connectivity_diagnostics(diagnostics)
        if popup is not None and getattr(self, "_connection_popup_open", False):
            if getattr(self, "_connection_message", None) != display:
                self._connection_message = display
                self._connection_label.text = display
            return
        if getattr(self, "root", None) is None:
            return
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(14))
        self._connection_label = Label(
            text=display, halign="center", valign="middle", font_size="12sp",
            color=(.12,.16,.23,1),
        )
        content.add_widget(self._connection_label)
        retry = Button(text="Retry connection", size_hint_y=None, height=dp(44))
        copy_button = Button(text="Copy diagnostics", size_hint_y=None, height=dp(40))
        content.add_widget(retry)
        content.add_widget(copy_button)
        popup = Popup(
            title="Internet connection required", content=content,
            size_hint=(.94,.68), auto_dismiss=False,
        )
        retry.bind(on_release=lambda *_: self._refresh_connectivity())
        copy_button.bind(on_release=self._copy_connectivity_diagnostics)
        popup.bind(
            on_open=lambda *_: setattr(self, "_connection_popup_open", True),
            on_dismiss=lambda *_: setattr(self, "_connection_popup_open", False),
        )
        self._connection_popup = popup
        self._connection_message = display
        popup.open()

    def _apply_connectivity_result(self, connected, generation=None, diagnostics=None):
        if diagnostics is not None:
            self._last_connectivity_diagnostics = diagnostics
        if generation is not None:
            if generation != self._connectivity_generation:
                return
            self._connectivity_check_running = False
        popup = getattr(self, "_connection_popup", None)
        if connected:
            if popup is not None and getattr(self, "_connection_popup_open", False):
                popup.dismiss()
            self._connection_popup = None
            self._connection_popup_open = False
            self._connection_message = None
            if hasattr(self, "status") and self.status.text.startswith("Internet connection required"):
                self.status.text = "Internet connected. JyotiSangam is ready."
            if not getattr(self, "_welcome_shown", False) and hasattr(self, "outer_manager"):
                self._welcome_shown = True
                Clock.schedule_once(lambda dt: self._begin_welcome(), .15)
            return
        self._show_connection_gate(
            "JyotiSangam requires an active, validated internet connection. "
            "Turn on Wi-Fi or mobile data, then tap Retry."
        )
        if hasattr(self, "status"):
            self.status.text = "Internet connection required • Connect and retry."

    def _refresh_connectivity(self, *_):
        # Never run a desktop HTTPS probe on Kivy's UI thread or overlap probes.
        if getattr(self, "_connectivity_check_running", False):
            return
        self._connectivity_generation += 1
        generation = self._connectivity_generation
        self._connectivity_check_running = True

        def check():
            try:
                diagnostics = internet_diagnostics()
                connected = diagnostics.get("connected") is True
            except Exception as exc:
                diagnostics = {
                    "connected": False, "android_detected": False,
                    "android_validation": "diagnostic check failed",
                    "android_error": type(exc).__name__ + ": " + str(exc),
                    "https_reachable": False, "https_status": None,
                    "https_error": "",
                }
                connected = False
            print("JYOTISANGAM_CONNECTIVITY " + repr(diagnostics), flush=True)
            Clock.schedule_once(
                lambda dt: self._apply_connectivity_result(connected, generation, diagnostics), 0
            )

        threading.Thread(target=check, daemon=True).start()

    def _require_internet(self):
        if self._internet_available():
            # Invalidate any slower, older background result.
            self._connectivity_generation += 1
            self._connectivity_check_running = False
            self._apply_connectivity_result(True)
            return True
        # A failed direct check supersedes any earlier in-flight success.
        self._connectivity_generation += 1
        self._connectivity_check_running = False
        self._show_connection_gate(
            "JyotiSangam requires an active, validated internet connection. "
            "Turn on Wi-Fi or mobile data, then tap Retry."
        )
        self._refresh_connectivity()
        return False

    def _begin_welcome(self):
        if hasattr(self, "outer_manager"):
            self.outer_manager.current = "welcome"
            Clock.schedule_once(lambda dt: self._enter_dashboard(), 3.8)

    def _enter_dashboard(self):
        if hasattr(self, "outer_manager"):
            self.outer_manager.current = "dashboard"
            if hasattr(self, "status"):
                self.status.text = "Welcome to JyotiSangam. Online is default; Offline is optional."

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
    def _switch_screen(self, name, *_):
        self.screen_manager.current=name
        for key,button in self.nav_buttons.items():
            button.background_color=(.88,.70,.39,1) if key==name else (.16,.17,.32,1)
    def _build_info_dashboard(self, name, title, subtitle, sections, action=None):
        screen=Screen(name=name)
        add_dashamahavidya_watermark(screen)
        outer=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        content=BoxLayout(orientation="vertical",spacing=dp(11),size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        intro=self._make_card(content,color=(.16,.12,.30,1))
        intro.add_widget(Label(text="[b][color=F5D88B]"+title+"[/color][/b]",markup=True,
                               font_size="16sp",size_hint_y=None,height=dp(30),halign="left"))
        intro.add_widget(Label(text=subtitle,color=(.82,.87,.96,1),font_size="12sp",
                               size_hint_y=None,height=dp(46),halign="left",valign="middle"))
        intro.height=dp(100)
        for heading,description in sections:
            card=self._make_card(content,color=(.10,.09,.21,1))
            card.add_widget(Label(text="[b][color=F5D88B]"+heading+"[/color][/b]",markup=True,
                                  size_hint_y=None,height=dp(27),font_size="13sp",halign="left"))
            card.add_widget(Label(text=description,color=(.86,.90,.97,1),font_size="12sp",
                                  size_hint_y=None,height=dp(72),halign="left",valign="top"))
            card.height=dp(118)
        if name in ("palmistry", "insights"):
            from core.comparative_readings import PALM_FEATURES
            self.palm_fields = {"left": {}, "right": {}}
            palm_card = self._make_card(content, color=(.10,.09,.21,1))
            palm_card.add_widget(Label(text="[b][color=F5D88B]GUIDED HAND OBSERVATIONS[/color][/b]",
                                       markup=True, size_hint_y=None, height=dp(30), halign="left"))
            palm_card.add_widget(Label(text="REQUIRED: record at least one clearly observed feature for BOTH hands. This guided form uses manual observations; photo recognition is not active.",
                                       color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None, height=dp(48),
                                       halign="left", valign="middle"))
            for hand, heading in (("left", "LEFT HAND"), ("right", "RIGHT HAND")):
                palm_card.add_widget(Label(text="[b][color=F5D88B]"+heading+"[/color][/b]",
                                           markup=True, size_hint_y=None, height=dp(26), halign="left"))
                hand_grid = GridLayout(cols=2, spacing=dp(5), size_hint_y=None,
                                       row_default_height=dp(40), row_force_default=True)
                hand_grid.bind(minimum_height=hand_grid.setter("height"))
                for feature in ("hand_shape", "life_line", "head_line", "heart_line",
                                "fate_line", "thumb", "fingers"):
                    hand_grid.add_widget(Label(text=feature.replace("_", " ").title(),
                                               color=(.88,.91,.98,1), font_size="11sp",
                                               halign="left", valign="middle"))
                    choices = PALM_FEATURES[feature]
                    selector = Spinner(text="not_observed", values=choices, size_hint_y=None,
                                       height=dp(40), font_size="11sp",
                                       background_normal="", background_color=(.16,.17,.32,1),
                                       color=(1,1,1,1))
                    self.palm_fields[hand][feature] = selector
                    hand_grid.add_widget(selector)
                palm_card.add_widget(hand_grid)
            palm_card.height = dp(680)
        if action:
            button=Button(text=action[0],size_hint_y=None,height=dp(48),background_normal="",
                          background_color=(.88,.70,.39,1),color=(.08,.08,.12,1),bold=True)
            button.bind(on_press=lambda instance,target=action[1]:self._switch_screen(target))
            content.add_widget(button)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        self.screen_manager.add_widget(screen)
    def build(self):
        self.title="JyotiSangam"
        self.report_text=""
        self.report_history=[]
        self.last_report_metadata={}
        # Online is the default; Offline is an optional user-selected mode.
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
        nav_items=(("home","Home"),("insights","Insights"),("report","Reports"),("history","History"),("settings","Settings"))
        for name,label in nav_items:
            b=Button(text=label,size_hint=(None,None),size=(dp(104),dp(43)),font_size="11sp",bold=True,
                     background_normal="",background_color=(.88,.70,.39,1) if name=="home" else (.16,.17,.32,1),color=(1,1,1,1))
            if name=="history": b.bind(on_press=self.show_history)
            else: b.bind(on_press=lambda instance,n=name:self._switch_screen(n))
            self.nav_buttons[name]=b; nav.add_widget(b)
        nav_scroll.add_widget(nav)
        root.add_widget(nav_scroll)
        home=Screen(name="home")
        add_dashamahavidya_watermark(home)
        home_box=BoxLayout(orientation="vertical",spacing=dp(10))
        home_scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        home_content=BoxLayout(orientation="vertical",spacing=dp(12),size_hint_y=None)
        home_content.bind(minimum_height=home_content.setter("height"))
        intro=self._make_card(home_content,color=(.16,.12,.30,1))
        intro_title=Label(text="[b][color=F5D88B]Your life, viewed as one connected picture[/color][/b]",markup=True,font_size="17sp",size_hint_y=None,height=dp(34),halign="center",valign="middle")
        intro_title.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        intro.add_widget(intro_title)
        intro_desc=Label(text="Astrology • Numerology • Palmistry — connected insights, clear forecasts and practical guidance in one premium experience.",color=(.82,.87,.96,1),font_size="12sp",size_hint_y=None,height=dp(48),halign="center",valign="middle")
        intro_desc.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        intro.add_widget(intro_desc)
        intro.height=dp(110)
        spec_card=self._make_card(home_content,color=(.10,.09,.21,1))
        spec_card.add_widget(Label(
            text="[b][color=F5D88B]APP SPECIFICATIONS & INNOVATIONS[/color][/b]",
            markup=True, size_hint_y=None, height=dp(28), halign="left"))
        spec_text = (
            "• Comparative astrology: Vedic, Western, KP-inspired, Jaimini-inspired, "
            "Vimshottari, D9, aspects, dignity and annual profection.\\n"
            "• Multi-method numerology with name numbers, life cycles and Lo Shu.\\n"
            "• Bilateral guided palmistry; palm photos are optional references, not AI readings.\\n"
            "• Unified comparison tables, evidence coverage, transparent limitations and remedies.\\n"
            "• Annual/monthly and long-range forecasts with practical action guidance.\\n"
            "• English, বাংলা and हिन्दी reports; Sanskrit mantras use Devanagari script."
        )
        spec_body=Label(text=spec_text,color=(.84,.89,.97,1),font_size="11sp",
                        size_hint_y=None,height=dp(142),halign="left",valign="top")
        spec_body.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        spec_card.add_widget(spec_body)
        spec_card.height=dp(182)

        mode_card=self._make_card(home_content,color=(.16,.12,.30,1))
        mode_card.add_widget(Label(text="[b][color=F5D88B]LOCATION & CONNECTIVITY MODE[/color][/b]",
                                   markup=True,size_hint_y=None,height=dp(28),halign="left"))
        self.location_mode=Spinner(text="Online",values=("Online","Offline"),
                                   size_hint_y=None,height=dp(44),background_normal="",
                                   background_color=(.48,.34,.20,1),color=(1,1,1,1),font_size="13sp")
        self.location_mode.bind(text=self._update_location_mode)
        mode_card.add_widget(self.location_mode)
        self.location_note=Label(text="",color=(.82,.87,.96,1),font_size="10sp",
                                 size_hint_y=None,height=dp(38),halign="left",valign="middle")
        self.location_note.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        mode_card.add_widget(self.location_note)
        mode_card.height=dp(132)
        self._update_location_mode(self.location_mode,self.location_mode.text)

        form_card=self._make_card(home_content,color=(.10,.09,.21,1))
        form_card.bind(minimum_height=form_card.setter("height"))
        form_card.add_widget(Label(text="[b][color=F5D88B]BIRTH DETAILS[/color][/b]",markup=True,size_hint_y=None,height=dp(30),halign="center"))
        compact_layout = Window.width < dp(520)
        form=GridLayout(cols=1 if compact_layout else 2,spacing=dp(8),size_hint_y=None,row_default_height=dp(48),row_force_default=True)
        form.bind(minimum_height=form.setter("height"))
        self.fields={}
        for key,hint,default in [
            ("name","Name",""),("date","Date of Birth (YYYY-MM-DD)",""),
            ("time","Time of Birth (HH:MM:SS, 24h)",""),("place","Place of Birth (City, Country)","")]:
            field_label=Label(text=hint,color=(.88,.91,.98,1),halign="left",valign="middle",font_size="12sp",size_hint_y=None,height=dp(28) if compact_layout else 1)
            field_label.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
            field=TextInput(text=default,multiline=False,write_tab=False,size_hint_y=None,height=dp(48),background_normal="",background_active="",background_color=(.16,.17,.32,1),foreground_color=(1,1,1,1),cursor_color=(.98,.82,.48,1),hint_text=hint,padding=[dp(9),dp(13)],font_size="13sp")
            self.fields[key]=field
            if compact_layout:
                form.add_widget(field_label); form.add_widget(field)
            else:
                form.add_widget(field_label); form.add_widget(field)
        form_card.add_widget(form)

        # Palm photographs are optional and appear immediately below birth details.
        self.palm_photo_paths = {"left": None, "right": None}
        palm_photo_card = self._make_card(form_card, color=(.10,.09,.21,1))
        palm_photo_card.add_widget(Label(
            text="[b][color=F5D88B]OPTIONAL PALM PHOTOGRAPHS[/color][/b]",
            markup=True, size_hint_y=None, height=dp(30), halign="center"))
        palm_photo_card.add_widget(Label(
            text="You may attach clear left- and right-hand photos as report references. Photos are optional; automatic palm-line recognition is not performed.",
            color=(.78,.84,.94,1), font_size="11sp", size_hint_y=None,
            height=dp(48), halign="center", valign="middle"))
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
            status_label = Label(text="Not selected", color=(.78,.84,.94,1),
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
        palm_photo_card.height = dp(260)
        form_card.add_widget(Label(text="[b][color=F5D88B]CHOOSE YOUR REPORT[/color][/b]",markup=True,size_hint_y=None,height=dp(30),halign="center"))
        self.report_mode=Spinner(text="Overall prediction",values=("Overall prediction","Detailed report"),size_hint_y=None,height=dp(45),background_normal="",background_color=(.48,.34,.20,1),color=(1,1,1,1),font_size="13sp")
        self.report_mode.bind(text=self._update_report_mode)
        form_card.add_widget(self.report_mode)
        form_card.add_widget(Label(text="[b][color=F5D88B]REPORT LANGUAGE[/color][/b]",markup=True,size_hint_y=None,height=dp(30),halign="center"))
        self.lang=Spinner(text="English",values=("English","বাংলা","हिन्दी"),size_hint_y=None,height=dp(45),background_normal="",background_color=(.48,.34,.20,1),color=(1,1,1,1),option_cls=ScriptSpinnerOption,font_name="Roboto")
        self.lang.bind(text=self._update_language_spinner_font)
        form_card.add_widget(self.lang)
        self.report_type_panel=BoxLayout(orientation="vertical",spacing=dp(5),size_hint_y=None,height=dp(0))
        self.report_type_panel.add_widget(Label(text="[b][color=F5D88B]TYPE OF READING[/color][/b]",markup=True,size_hint_y=None,height=dp(28),halign="center"))
        self.reading_type=Spinner(text="Integrated reading",values=("Integrated reading","Astrology","Numerology","Palmistry"),size_hint_y=None,height=dp(45),background_normal="",background_color=(.16,.17,.32,1),color=(1,1,1,1),font_size="13sp")
        self.report_type_panel.add_widget(self.reading_type)
        form_card.add_widget(self.report_type_panel)
        self.generate_btn=Button(text="✦   Generate Report",size_hint_y=None,height=dp(52),background_normal="",background_color=(.88,.70,.39,1),color=(.08,.08,.12,1),bold=True,font_size="14sp")
        self.generate_btn.bind(on_press=self.generate); form_card.add_widget(self.generate_btn)
        hint=Label(text="Birth time and place are needed for Astrology, Integrated and Overall reports. Numerology needs name and date. Palmistry observations and photos are optional.",color=(.68,.75,.88,1),font_size="11sp",size_hint_y=None,height=dp(48),halign="left",valign="middle")
        form_card.add_widget(hint)
        home_scroll.add_widget(home_content); home_box.add_widget(home_scroll); home.add_widget(home_box)
        report_screen=Screen(name="report")
        add_dashamahavidya_watermark(report_screen)
        report_box=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        report_actions=BoxLayout(size_hint_y=None,height=dp(42),spacing=dp(8))
        copy=Button(text="Copy report",background_normal="",background_color=(.14,.28,.43,1))
        copy.bind(on_press=self.copy_report); report_actions.add_widget(copy)
        xml_button=Button(text="Export XML",background_normal="",background_color=(.14,.28,.43,1))
        xml_button.bind(on_press=lambda *_:self.export_report("xml")); report_actions.add_widget(xml_button)
        pdf_button=Button(text="Export PDF",background_normal="",background_color=(.14,.28,.43,1))
        pdf_button.bind(on_press=lambda *_:self.export_report("pdf")); report_actions.add_widget(pdf_button)
        report_box.add_widget(report_actions)
        report_card=self._make_card(report_box,padding=dp(12),spacing=dp(4),color=(.10,.09,.21,1))
        report_card.size_hint_y=1
        report_scroll=ScrollView(do_scroll_x=False,bar_width=dp(3))
        self.output=Label(text="[color=F5D88B]Your comparative report will appear here after calculation.[/color]",markup=True,size_hint_y=None,halign="left",valign="top",padding=(dp(8),dp(8)),font_size="13sp",color=(.93,.95,1,1))
        self.output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(22)))
        self.output.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        report_scroll.add_widget(self.output); report_card.add_widget(report_scroll)
        report_screen.add_widget(report_box)
        history_screen=Screen(name="history")
        add_dashamahavidya_watermark(history_screen)
        history_box=BoxLayout(orientation="vertical",spacing=dp(8),padding=[dp(2),dp(4)])
        history_title=Label(text="[b][color=F5D88B]SESSION REPORT HISTORY[/color][/b]",markup=True,size_hint_y=None,height=dp(34),halign="left")
        history_box.add_widget(history_title)
        history_card=self._make_card(history_box,padding=dp(12),color=(.10,.09,.21,1))
        history_card.size_hint_y=1
        history_scroll=ScrollView(do_scroll_x=False)
        self.history_output=Label(text="Your saved reports will appear here.",markup=True,size_hint_y=None,halign="left",valign="top",padding=(dp(8),dp(8)),font_size="13sp",color=(.93,.95,1,1))
        self.history_output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(20)))
        self.history_output.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        history_scroll.add_widget(self.history_output); history_card.add_widget(history_scroll)
        history_screen.add_widget(history_box)
        self.screen_manager.add_widget(home); self.screen_manager.add_widget(report_screen); self.screen_manager.add_widget(history_screen)
        self._build_info_dashboard("insights","INTEGRATED INSIGHTS",
            "A single destination for the complete comparative reading. Detailed methods stay available here without crowding the home screen.",
            [("ASTROLOGY • INDIAN & INTERNATIONAL","Vedic sidereal, Western tropical, KP-inspired, Jaimini-inspired, Vimshottari, Navamsa D9, planetary aspects, dignity and annual profection lenses. Approximation and partial methods remain clearly labelled."),
             ("NUMEROLOGY • MULTI-METHOD","Pythagorean, Chaldean, Indian Ank Jyotish, Chinese Lo Shu, weekday correspondences, name numbers, life cycles, pinnacles and challenges. Hebrew/Greek calculations remain Latin-letter proxies."),
             ("PALMISTRY • LEFT + RIGHT HAND","Guided observations for both hands, covering shape, major lines, thumb and fingers. Descriptive manual input only; automatic palm-photo recognition is not claimed."),
             ("COMBINED SANGAM ANALYSIS","One integrated summary of strengths, growth areas, practical concerns, cross-system themes, evidence coverage and transparent disagreements. No false probability score."),
             ("PREMIUM REPORT EXPERIENCE","Generate multilingual reports with detailed charts, annual and monthly forecasts, five-year outlook, remedies and practical action plans.")],
            ("Return to Home","home"))
        self._build_info_dashboard("settings","SETTINGS & PRIVACY",
            "A compact control centre for language, connectivity and privacy.",
            [("LANGUAGE","Choose English, বাংলা or हिन्दी reports, or generate all three together."),
             ("ONLINE-ONLY EXPERIENCE","An active validated internet connection is required for app access, place lookup and report generation."),
             ("PRIVACY & REPORT HISTORY","Reports remain in memory for this session and are cleared when the app closes. Only the birthplace query is sent to the place-lookup service.")],
            ("Back to Home","home"))
        root.add_widget(self.screen_manager)
        self.status=Label(text="Checking internet connection…",size_hint_y=None,height=dp(38),color=PALETTE["muted"],font_size="10sp",halign="center",valign="middle")
        self.status.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        root.add_widget(self.status)
        self.outer_manager = ScreenManager(transition=NoTransition())
        self.outer_manager.add_widget(mantra_welcome_screen())
        dashboard = Screen(name="dashboard")
        dashboard.add_widget(root)
        self.outer_manager.add_widget(dashboard)
        self._welcome_shown = False
        self.outer_manager.current = "dashboard"
        return self.outer_manager
    # Astrology-based reports resolve birthplace online or from the offline gazetteer.
    def _update_language_spinner_font(self, spinner, value):
        code = normalize_language(value)
        spinner.font_name = "JyotiBengali" if code == "bn" else "JyotiDevanagari" if code == "hi" else "Roboto"

    def selected_lang(self):
        return normalize_language(self.lang.text)

    def _update_location_mode(self, spinner, value):
        if value == "Offline":
            note = ("Offline mode: use a supported city name or latitude, longitude. "
                    "No internet is used; city coverage and time-zone handling are approximate.")
        else:
            note = ("Online mode (default): resolves the birthplace using the online place service. "
                    "Internet is needed only for online place lookup.")
        if hasattr(self, "location_note"):
            self.location_note.text = note
        if hasattr(self, "status"):
            self.status.text = "Location mode: " + value + "."

    def _update_report_mode(self, spinner, value):
        detailed = value == "Detailed report"
        self.report_type_panel.height = dp(78) if detailed else dp(0)
        self.report_type_panel.opacity = 1 if detailed else 0
        self.report_type_panel.disabled = not detailed
        if not detailed:
            self.reading_type.text = "Integrated reading"

    def select_palm_photo(self, hand):
        """Open the native document picker and retain a bounded private app copy."""
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=lambda selection, selected_hand=hand:
                    self._on_palm_photo_selected(selected_hand, selection),
                filters=["*.jpg", "*.jpeg", "*.png"],
            )
        except Exception as exc:
            self.status.text = "Photo picker could not open: " + str(exc)[:120]

    def _copy_selected_photo(self, source, destination):
        """Copy either a filesystem path or Android content:// URI to private storage."""
        if source.startswith("content://"):
            try:
                from jnius import autoclass, jarray
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Uri = autoclass("android.net.Uri")
                activity = PythonActivity.mActivity
                uri = Uri.parse(source)
                resolver = activity.getContentResolver()
                mime = resolver.getType(uri) or ""
                extension = ".png" if "png" in mime.lower() else ".jpg" if "jpeg" in mime.lower() else ""
                if not extension:
                    raise ValueError("The selected item is not a JPG or PNG photo.")
                stream = resolver.openInputStream(uri)
                if stream is None:
                    raise ValueError("Android could not open the selected photo.")
                total = 0
                buffer = jarray("b")(8192)
                try:
                    with open(destination, "wb") as target:
                        while True:
                            count = stream.read(buffer)
                            if count < 0:
                                break
                            total += count
                            if total > 12 * 1024 * 1024:
                                raise ValueError("Each palm photo must be 12 MB or smaller.")
                            target.write(bytes((value & 255 for value in buffer[:count])))
                finally:
                    stream.close()
                if total <= 0:
                    raise ValueError("The selected photo is empty.")
                return extension, total
            except ImportError as exc:
                raise ValueError("Android photo access is unavailable in this build.") from exc
        extension = os.path.splitext(source.split("?", 1)[0])[1].lower()
        if extension not in (".jpg", ".jpeg", ".png"):
            raise ValueError("Choose a JPG or PNG image.")
        if not os.path.isfile(source):
            raise ValueError("Android did not provide access to the selected photo. Try selecting it again.")
        size = os.path.getsize(source)
        if size <= 0 or size > 12 * 1024 * 1024:
            raise ValueError("Each palm photo must be between 1 byte and 12 MB.")
        shutil.copyfile(source, destination)
        return extension, size

    def _on_palm_photo_selected(self, hand, selection):
        if not selection:
            return
        destination = None
        try:
            source = selection[0] if isinstance(selection, (list, tuple)) else selection
            source = str(source)
            folder = os.path.join(self.user_data_dir, "palm_photos")
            os.makedirs(folder, exist_ok=True)
            destination = os.path.join(folder, hand + "_palm")
            extension, _size = self._copy_selected_photo(source, destination)
            final_path = destination + extension
            if final_path != destination:
                if os.path.exists(final_path):
                    os.remove(final_path)
                os.replace(destination, final_path)
            self.palm_photo_paths[hand] = final_path
            self.palm_photo_preview[hand].source = final_path
            self.palm_photo_preview[hand].reload()
            self.palm_photo_status[hand].text = "Photo selected"
            self.status.text = hand.title() + " palm photo attached."
        except Exception as exc:
            if destination and os.path.exists(destination):
                try:
                    os.remove(destination)
                except OSError:
                    pass
            self.palm_photo_paths[hand] = None
            self.palm_photo_status[hand].text = "Not selected"
            self.status.text = "Could not attach " + hand + " palm photo: " + str(exc)[:140]

    def generate(self,*_):
        data={k:v.text.strip() for k,v in self.fields.items()}
        mode = self.report_mode.text
        reading_type = "Integrated reading" if mode == "Overall prediction" else self.reading_type.text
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
            if mode == "Overall prediction" or reading_type in ("Integrated reading", "Astrology"):
                if not data.get("time"):
                    raise ValueError("Enter birth time in HH:MM or HH:MM:SS format.")
                if not data.get("place"):
                    raise ValueError("Enter birthplace for an astrology-based report.")
        except ValueError as exc:
            self.status.text = "Check birth details: " + str(exc)[:150]
            return

        # Palm photographs are optional references. A missing photo never blocks a report.
        for hand in ("left", "right"):
            photo_path = (getattr(self, "palm_photo_paths", {}) or {}).get(hand)
            if photo_path:
                if not os.path.isfile(photo_path):
                    self.status.text = hand.title() + " palm photo is no longer accessible; remove or select it again."
                    return
                if os.path.getsize(photo_path) > 12 * 1024 * 1024:
                    self.status.text = hand.title() + " palm photo exceeds the 12 MB limit."
                    return
                data[hand + "_palm_photo"] = photo_path

        data["location_mode"] = self.location_mode.text if hasattr(self, "location_mode") else "Online"
        data["left_palm"] = {
            key: widget.text for key, widget in self.palm_fields["left"].items()
        } if hasattr(self, "palm_fields") else {}
        data["right_palm"] = {
            key: widget.text for key, widget in self.palm_fields["right"].items()
        } if hasattr(self, "palm_fields") else {}
        data["reading_type"] = reading_type
        data["report_mode"] = mode
        self.generate_btn.disabled=True
        self.status.text="Calculating report • " + data["location_mode"] + " mode…"
        threading.Thread(target=self._calculate,args=(data,self.selected_lang(),mode,reading_type),daemon=True).start()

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
                mode == "Overall prediction" or
                reading_type in ("Integrated reading", "Astrology")
            )
            if astrology_required:
                stage = "resolving birthplace"
                if data.get("location_mode", "Online") == "Offline":
                    lat, lon, place_label, utc_offset = offline_geocode(data.get("place", ""))
                    utc = local_to_utc(
                        data["date"], data["time"], lat, lon, place_label,
                        utc_offset_hours=utc_offset,
                    )
                else:
                    lat, lon, place_label = geocode(data.get("place", ""))
                    utc = local_to_utc(data["date"], data["time"], lat, lon, place_label)

                stage = "calculating astrology"
                chart = calculate_chart(utc, lat, lon)
                report = synthesize(chart)
                remedy_list = remedies(chart)
                remedy_list = build_cross_system_remedies(numerology, palm_inputs, remedy_list)

            stage = "building selected report"
            if mode == "Overall prediction":
                section = build_overall_prediction(chart, numerology, palm_inputs, remedy_list, code)
                section += "\\n\\n" + build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code
                )
            elif reading_type == "Integrated reading":
                unified = build_unified_section(chart, numerology, palm_inputs, remedy_list, code)
                localized_report = self.format_report(
                    data, place_label, chart, report, remedy_list, code, lat, lon,
                    include_summary=False,
                )
                future = build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code
                )
                section = unified + "\\n\\n" + localized_report + "\\n\\n" + future
            elif reading_type == "Astrology":
                section = self.format_report(
                    data, place_label, chart, report, remedy_list, code, lat, lon,
                    include_summary=True,
                )
                section += "\\n\\n" + build_future_forecast(
                    chart, data["date"], numerology, palm_inputs, remedy_list, code
                )
            elif reading_type == "Numerology":
                section = build_numerology_report(numerology, code)
            else:
                section = build_palmistry_report(palm_inputs, code)

            special_comparison = build_special_comparative_report(
                chart, numerology, palm_inputs, remedy_list, code
            )
            section += "\\n\\n" + special_comparison
            section = localize_report_output(section, code)

            if not astrology_required:
                location_heading = {
                    "en": "Birthplace lookup is not required for this reading.",
                    "bn": "এই পাঠের জন্য জন্মস্থানের অনলাইন অনুসন্ধান প্রয়োজন নেই।",
                    "hi": "इस रीडिंग के लिए जन्मस्थान की खोज आवश्यक नहीं है।",
                }[code]
            elif data.get("location_mode", "Online") == "Offline":
                location_heading = {
                    "en": "Location mode: Offline bundled city/coordinate lookup (time-zone estimate may be approximate).",
                    "bn": "অবস্থান মোড: অফলাইন শহর/স্থানাঙ্ক তালিকা (সময়-অঞ্চলের হিসাব আনুমানিক হতে পারে)।",
                    "hi": "स्थान मोड: ऑफलाइन शहर/निर्देशांक सूची (समय-क्षेत्र का अनुमान लगभग हो सकता है)।",
                }[code]
            else:
                location_heading = {
                    "en": "Location mode: Online place lookup.",
                    "bn": "অবস্থান মোড: অনলাইন স্থান অনুসন্ধান।",
                    "hi": "स्थान मोड: ऑनलाइन स्थान खोज।",
                }[code]

            attached = [
                hand.title() for hand in ("left", "right")
                if data.get(hand + "_palm_photo")
            ]
            if attached:
                hands = " and ".join(attached)
                photo_note = {
                    "en": "Optional palm photo reference(s) attached: " + hands + ". Photos are not automatically interpreted.",
                    "bn": "ঐচ্ছিক হাতের ছবির রেফারেন্স সংযুক্ত: " + hands + "। ছবির স্বয়ংক্রিয় ব্যাখ্যা করা হয় না।",
                    "hi": "वैकल्पिक हथेली फोटो संदर्भ संलग्न: " + hands + "। तस्वीरों का स्वचालित विश्लेषण नहीं होता।",
                }[code]
            else:
                photo_note = {
                    "en": "No palm photos attached. Photos are optional; manual palm observations are used when supplied.",
                    "bn": "কোনো হাতের ছবি সংযুক্ত নেই। ছবি ঐচ্ছিক; ব্যবহারকারীর দেওয়া হস্তরেখার পর্যবেক্ষণ থাকলে তা ব্যবহার করা হয়।",
                    "hi": "हथेली की कोई फोटो संलग्न नहीं है। फोटो वैकल्पिक हैं; दिए गए मैन्युअल अवलोकन उपयोग किए जाते हैं।",
                }[code]
            text = apply_script_fonts(location_heading + "\\n\\n" + photo_note + "\\n\\n" + section)
            Clock.schedule_once(lambda dt:self._show_report(text,data,chart,report,lang),0)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            message = stage + ": " + type(exc).__name__ + ": " + str(exc)
            Clock.schedule_once(lambda dt:self._error(message),0)
    def _error(self,message):
        self.generate_btn.disabled=False; self.status.text="Could not calculate: "+message[:180]
    def _show_report(self,text,data,chart,report,lang):
        # The worker has already verified connectivity immediately before scheduling
        # this callback. Never perform a blocking network request on the UI thread.
        self.generate_btn.disabled=False; self.report_text=text; self.output.text=text; self.status.text="Report ready • Kept for this session only"; self.screen_manager.current="report"
        self.last_report_metadata = {"name": data.get("name", ""), "birth_date": data.get("date", ""), "birth_time": data.get("time", ""), "language": lang, "place": data.get("place", ""), "location_mode": data.get("location_mode", "Not required"), "ayanamsa": chart.get("ayanamsa", ""), "left_palm_photo": os.path.basename(data.get("left_palm_photo", "")), "right_palm_photo": os.path.basename(data.get("right_palm_photo", ""))}
        for key,button in self.nav_buttons.items():
            button.background_color=(.88,.70,.39,1) if key=="report" else (.16,.17,.32,1)
        self.report_history.insert(0,{"name":data.get("name", ""),"date":data.get("date", ""),"text":text})
        del self.report_history[20:]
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
                    for row in relevant[:4]: out.append("• "+translated_bullet(key,row,lang))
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
    def _show_xml_fallback(self, folder, safe_name, stamp, pdf_error):
        """Display the complete XML report when PDF generation is unavailable."""
        xml_path = os.path.join(folder, "JyotiSangam_" + safe_name + "_" + stamp + ".xml")
        try:
            export_xml(self.report_text, self.last_report_metadata, xml_path)
            with open(xml_path, "r", encoding="utf-8") as handle:
                xml_text = handle.read()
            self.output.text = xml_text
            self.screen_manager.current = "report"
            for key, button in self.nav_buttons.items():
                button.background_color = (.88, .70, .39, 1) if key == "report" else (.16, .17, .32, 1)
            self.status.text = "PDF unavailable; showing XML report. XML saved: " + xml_path
        except Exception as xml_error:
            self.status.text = (
                "PDF failed: " + str(pdf_error)[:90]
                + " • XML fallback failed: " + str(xml_error)[:90]
            )

    def export_report(self, format_name):
        if not self.report_text:
            self.status.text = "Generate a report before exporting."
            return
        folder = os.path.join(self.user_data_dir, "reports")
        os.makedirs(folder, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(ch for ch in self.last_report_metadata.get("name", "report") if ch.isalnum() or ch in "-_")[:40] or "report"
        path = os.path.join(folder, "JyotiSangam_" + safe_name + "_" + stamp + "." + format_name)
        if format_name == "xml":
            try:
                export_xml(self.report_text, self.last_report_metadata, path)
                with open(path, "r", encoding="utf-8") as handle:
                    self.output.text = handle.read()
                self.screen_manager.current = "report"
                self.status.text = "XML report saved and displayed: " + path
            except Exception as exc:
                self.status.text = "XML export failed: " + str(exc)[:140]
        elif format_name == "pdf":
            try:
                export_pdf(self.report_text, self.last_report_metadata, path, self.last_report_metadata.get("language", "en"))
                self.status.text = "PDF saved: " + path
            except Exception as exc:
                self._show_xml_fallback(folder, safe_name, stamp, exc)
        else:
            self.status.text = "Unsupported report format."

    def copy_report(self,*_):
        if not self._require_internet(): return
        if self.report_text: Clipboard.copy(self.report_text); self.status.text="Report copied to clipboard."
        else: self.status.text="Generate a report first."
    def show_history(self,*_):
        if not self._require_internet(): return
        records=self.report_history
        self.history_output.text="\n\n".join("[b]"+safe_markup(r.get("name",""))+" • "+r.get("date","")+"[/b]\n"+r.get("text","") for r in records) if records else "No reports in this session yet. Generate a report while connected to the internet."
        self._switch_screen("history")
        self.status.text=f"Showing {len(records)} session report(s)."
if __name__=="__main__": JyotiSangamApp().run()
