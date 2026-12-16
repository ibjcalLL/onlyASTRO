"""JyotiSangam Kivy Android application."""
import json, os, threading
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label\nfrom kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from core.astro_engine import calculate_chart, synthesize, remedies
from core.places import geocode, local_to_utc
from core.localization import t

PLANET_BN={"Sun":"সূর্য","Moon":"চন্দ্র","Mars":"মঙ্গল","Mercury":"বুধ","Jupiter":"বৃহস্পতি","Venus":"শুক্র","Saturn":"শনি"}
PLANET_HI={"Sun":"सूर्य","Moon":"चन्द्र","Mars":"मंगल","Mercury":"बुध","Jupiter":"बृहस्पति","Venus":"शुक्र","Saturn":"शनि"}
SIGN_BN=["মেষ","বৃষ","মিথুন","কর্কট","সিংহ","কন্যা","তুলা","বৃশ্চিক","ধনু","মকর","কুম্ভ","মীন"]
SIGN_HI=["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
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
    def build(self):
        self.title="JyotiSangam"
        self.report_text=""
        root=BoxLayout(orientation="vertical",padding=dp(12),spacing=dp(8))
        with root.canvas.before:
            Color(.025,.055,.13,1); self.bg=RoundedRectangle(pos=root.pos,size=root.size,radius=[dp(0)])
        root.bind(pos=lambda *_:setattr(self.bg,"pos",root.pos),size=lambda *_:setattr(self.bg,"size",root.size))
        header=BoxLayout(orientation="horizontal",size_hint_y=None,height=dp(96),spacing=dp(8))
        logo=Image(source="assets/jyotisangam_logo.png",size_hint=(None,1),width=dp(88),allow_stretch=True,keep_ratio=True)
        brand=BoxLayout(orientation="vertical",spacing=dp(2))
        title=Label(text="[b][color=F4D27A]JyotiSangam[/color][/b]",markup=True,font_size="26sp",halign="left")
        subtitle=Label(text="[color=C7D7F4]Six traditions • One comparative view[/color]",markup=True,font_size="12sp",halign="left")
        brand.add_widget(title); brand.add_widget(subtitle); header.add_widget(logo); header.add_widget(brand); root.add_widget(header)
        form=GridLayout(cols=2,spacing=dp(7),size_hint_y=None,row_default_height=dp(45),row_force_default=True)
        form.bind(minimum_height=form.setter("height"))
        self.fields={}
        for key,hint,default in [
            ("name","Name",""),("date","Date of Birth (YYYY-MM-DD)","1990-01-01"),
            ("time","Time of Birth (HH:MM, 24h)","12:00"),("place","Place of Birth (City, Country)","Kolkata, India")]:
            form.add_widget(Label(text=hint,color=(.9,.93,1,1),halign="left",valign="middle"))
            field=TextInput(text=default,multiline=False,write_tab=False,background_color=(.09,.15,.27,1),foreground_color=(1,1,1,1),hint_text=hint,padding=[dp(9),dp(10)])
            self.fields[key]=field; form.add_widget(field)
        form.add_widget(Label(text="Report Language",color=(.9,.93,1,1),halign="left",valign="middle"))
        self.lang=Spinner(text="English",values=("English","বাংলা","हिन्दी"),background_color=(.65,.43,.13,1),color=(1,1,1,1))
        form.add_widget(self.lang); root.add_widget(form)
        self.generate_btn=Button(text="Generate comparative report",size_hint_y=None,height=dp(48),background_normal="",background_color=(.72,.48,.13,1),bold=True)
        self.generate_btn.bind(on_press=self.generate); root.add_widget(self.generate_btn)
        actions=BoxLayout(size_hint_y=None,height=dp(38),spacing=dp(8))
        copy=Button(text="Copy report",background_normal="",background_color=(.12,.25,.43,1)); copy.bind(on_press=self.copy_report)
        history=Button(text="View saved reports",background_normal="",background_color=(.12,.25,.43,1)); history.bind(on_press=self.show_history)
        actions.add_widget(copy); actions.add_widget(history); root.add_widget(actions)
        self.status=Label(text="Enter birth details in English. Choose the language for the report.",size_hint_y=None,height=dp(34),color=(.85,.88,.95,1),font_size="12sp")
        root.add_widget(self.status)
        scroll=ScrollView(do_scroll_x=False)
        self.output=Label(text="[color=F4D27A]Your comparative birth report will appear here.[/color]",markup=True,size_hint_y=None,halign="left",valign="top",padding=(dp(10),dp(10)),font_size="14sp")
        self.output.bind(texture_size=lambda inst,size:setattr(inst,"height",size[1]+dp(22)))
        self.output.text_size=(None,None)\n        self.output.bind(width=lambda inst,w:setattr(inst,"text_size",(w,None)))
        scroll.add_widget(self.output); root.add_widget(scroll)
        return root
    def selected_lang(self):
        return {"English":"en","বাংলা":"bn","हिन्दी":"hi"}.get(self.lang.text,"en")
    def generate(self,*_):
        data={k:v.text.strip() for k,v in self.fields.items()}
        if not all(data.values()):
            self.status.text="Please complete all four birth-detail fields."; return
        try: datetime.strptime(data["date"],"%Y-%m-%d"); datetime.strptime(data["time"],"%H:%M")
        except ValueError:
            self.status.text="Use YYYY-MM-DD for date and HH:MM (24-hour) for time."; return
        self.generate_btn.disabled=True; self.status.text="Looking up place and calculating six traditions…"
        threading.Thread(target=self._calculate,args=(data,self.selected_lang()),daemon=True).start()
    def _calculate(self,data,lang):
        try:
            lat,lon,place_label=geocode(data["place"])
            utc=local_to_utc(data["date"],data["time"],lat,lon,place_label)
            chart=calculate_chart(utc,lat,lon); report=synthesize(chart); remedy_list=remedies(chart)
            text=self.format_report(data,place_label,chart,report,remedy_list,lang,lat,lon)
            Clock.schedule_once(lambda dt:self._show_report(text,data,chart,report,lang),0)
        except Exception as exc:
            Clock.schedule_once(lambda dt:self._error(str(exc)),0)
    def _error(self,message):
        self.generate_btn.disabled=False; self.status.text="Could not calculate: "+message[:180]
    def _show_report(self,text,data,chart,report,lang):
        self.generate_btn.disabled=False; self.report_text=text; self.output.text=text; self.status.text="Report generated • Saved on this device"
        path=os.path.join(self.user_data_dir,"reports.json")
        try:
            records=json.load(open(path,encoding="utf-8")) if os.path.exists(path) else []
            records.insert(0,{"name":data["name"],"date":data["date"],"text":text})
            with open(path,"w",encoding="utf-8") as f: json.dump(records[:20],f,ensure_ascii=False,indent=2)
        except Exception: pass
    def format_report(self,data,place,chart,rep,remedies,lang,lat,lon):
        heading={"en":{"strong":"STRONG POINTS","weak":"WEAK POINTS","problems":"PROBLEMS TO WATCH","systems":"SIX-SYSTEM COMPARISON","remedies":"YANTRA & MANTRA REMEDIES","con":"SANGAM CONCORDANCE INDEX","positions":"VEDIC PLANETARY POSITIONS"},
                 "bn":{"strong":"শক্তিশালী দিক","weak":"দুর্বল দিক","problems":"যে সমস্যাগুলিতে সতর্ক থাকবেন","systems":"ছয়-পদ্ধতির তুলনা","remedies":"যন্ত্র ও মন্ত্রের প্রতিকার","con":"সঙ্গম সামঞ্জস্য সূচক","positions":"বৈদিক গ্রহের অবস্থান"},
                 "hi":{"strong":"मजबूत पक्ष","weak":"कमज़ोर पक्ष","problems":"ध्यान देने योग्य समस्याएँ","systems":"छह-पद्धति तुलना","remedies":"यंत्र और मंत्र उपाय","con":"संगम सहमति सूचकांक","positions":"वैदिक ग्रह स्थिति"}}[lang]
        out=[f"[b][color=F4D27A]JyotiSangam • {data['name']}[/color][/b]",f"Birth: {data['date']} {data['time']} • {place}",f"Coordinates: {lat:.3f}, {lon:.3f} • Ayanamsa approx. {chart['ayanamsa']}°",""]
        for key,label in (("strong",heading["strong"]),("weak",heading["weak"]),("problems",heading["problems"])):
            out.append(f"[b][color=F4D27A]{label}[/color][/b]")
            rows=chart["strength_rows"]; relevant=([r for r in rows if r["score"]>=2] if key=="strong" else [r for r in rows if r["score"]<=-1])
            if relevant:
                for row in relevant[:4]: out.append("• "+translated_bullet(key,row,lang))
            else:
                fallback={"strong":{"en":"• Strengths can emerge through consistent effort and context.","bn":"• নিয়মিত প্রচেষ্টা ও বাস্তব প্রেক্ষাপটে শক্তি বিকশিত হতে পারে।","hi":"• निरंतर प्रयास और परिस्थिति से क्षमताएँ विकसित हो सकती हैं।"},
                          "weak":{"en":"• No major weakness is flagged by this simplified model.","bn":"• এই সরল মডেলে বড় দুর্বলতা চিহ্নিত হয়নি।","hi":"• इस सरल मॉडल में कोई बड़ी कमजोरी नहीं दिखी।"}}
                if key=="problems": out.append("• "+({"en":"No dominant challenge is flagged by this simplified model.","bn":"এই সরল মডেলে প্রধান কোনো সমস্যা চিহ্নিত হয়নি।","hi":"इस सरल मॉडल में कोई प्रमुख समस्या नहीं दिखी।"}[lang]))
                else: out.append(fallback[key][lang])
            out.append("")
        out.append(f"[b][color=F4D27A]{heading['con']}[/color][/b]")
        con={"en":rep["concordance_label"],"bn":["পদ্ধতিগুলির মধ্যে কম মিল","কিছু মিল পাওয়া যায়","মাঝারি মাত্রায় মিল","একাধিক পদ্ধতিতে অনুরূপ বিষয়"][rep["concordance"]],"hi":["पद्धतियों में कम समानता","कुछ समानता","मध्यम समानता","कई पद्धतियों में समान संकेत"][rep["concordance"]]}[lang]
        out.append(f"{con} ({rep['concordance']}/3) — this is thematic agreement, not a probability.")
        out.append(""); out.append(f"[b][color=F4D27A]{heading['systems']}[/color][/b]")
        for name,info in chart["systems"].items():
            out.append(f"• [b]{name}[/b]")
            for k,v in info.items():
                if k in ("positions","strengths","chara_karakas","note"): continue
                out.append(f"   {k.replace('_',' ').title()}: {v}")
            if name=="Jaimini-inspired":
                out.append("   Chara Karakas: "+", ".join(x["role"]+"="+x["planet"] for x in info["chara_karakas"]))
        out.append(""); out.append(f"[b][color=F4D27A]{heading['positions']}[/color][/b]")
        for p,v in chart["positions"].items(): out.append(f"• {p}: {v:.1f}° {__import__('core.astro_engine',fromlist=['sign']).sign(v)}")
        out.append(""); out.append(f"[b][color=F4D27A]{heading['remedies']}[/color][/b]")
        for r in remedies:
            out.append(f"[b]{r['planet']}[/b] — {r['yantra']}")
            m=r["mantra"]
            out.extend(["1. "+m[0],"2. "+m[1],"3. "+m[2],"4. "+m[3],""])
        out.append({"en":"Note: Interpretations are traditional and reflective, not guaranteed outcomes. Avoid costly or coercive remedies.","bn":"দ্রষ্টব্য: ব্যাখ্যাগুলি ঐতিহ্যভিত্তিক ও চিন্তামূলক; নিশ্চিত ফল নয়। ব্যয়বহুল বা জবরদস্তিমূলক প্রতিকার এড়িয়ে চলুন।","hi":"नोट: ये पारंपरिक और चिंतनपरक व्याख्याएँ हैं, निश्चित परिणाम नहीं। महँगे या दबावपूर्ण उपायों से बचें।"}[lang])
        out.append({"en":"Calculation is approximate; verify important chart details with a precision ephemeris.","bn":"গণনা আনুমানিক; গুরুত্বপূর্ণ তথ্য নির্ভুল এফেমেরিস দিয়ে যাচাই করুন।","hi":"गणना अनुमानित है; महत्वपूर्ण कुंडली विवरण को सटीक एफेमेरिस से जाँचें।"}[lang])
        return "\n".join(out)
    def copy_report(self,*_):
        if self.report_text: Clipboard.copy(self.report_text); self.status.text="Report copied to clipboard."
        else: self.status.text="Generate a report first."
    def show_history(self,*_):
        path=os.path.join(self.user_data_dir,"reports.json")
        try:
            records=json.load(open(path,encoding="utf-8"))
            self.output.text="\n\n".join(r["text"] for r in records) if records else "No saved reports yet."
            self.report_text=self.output.text; self.status.text=f"Showing {len(records)} saved report(s)."
        except Exception: self.status.text="No saved reports yet."
if __name__=="__main__": JyotiSangamApp().run()
