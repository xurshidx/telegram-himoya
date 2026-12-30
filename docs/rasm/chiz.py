"""Yo'riqnoma rasmlarini chizadi: python docs/rasm/chiz.py"""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).parents[2] / "himoya" / "rasm"
CSS = """
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:Inter,Roboto,sans-serif;background:#0F4C46;color:#fff;overflow:hidden;position:relative}
.top{display:flex;gap:30px;align-items:center;padding:52px 60px 0;height:236px}
.n{flex:none;width:124px;height:124px;border-radius:50%;background:#FFC93C;color:#12302C;font-size:80px;font-weight:800;display:grid;place-items:center}
h1{font-size:58px;line-height:1.14;font-weight:750;letter-spacing:-.5px}
.ph{position:absolute;left:150px;top:270px;width:780px;height:1180px;background:#EDF1F0;border:16px solid #0A2623;border-radius:76px;color:#17211F;padding:54px 34px}
.bar{font-size:36px;font-weight:700;padding:0 14px 30px;color:#17211F}
.card{background:#fff;border-radius:30px;margin-bottom:26px;overflow:hidden}
.row{padding:27px 30px;font-size:34px;display:flex;align-items:center;justify-content:space-between;border-bottom:2px solid #EDF1F0;min-height:92px}.row:last-child{border:0}
.row small{display:block;font-size:26px;color:#6A7774;margin-top:4px}
.dim{color:#5F6C69}.sk{height:24px;border-radius:12px;background:#D9E0DE}
.hot{position:relative;background:#FFF3CC;box-shadow:inset 0 0 0 7px #F0A900;border-radius:28px;font-weight:700}
.sw{flex:none;width:88px;height:50px;border-radius:25px;background:#C2CBC9;position:relative}.sw:after{content:"";position:absolute;width:40px;height:40px;border-radius:50%;background:#fff;top:5px;left:5px}
.sw.on{background:#18A06B}.sw.on:after{left:43px}
.btn{background:#fff;border-radius:22px;padding:28px;text-align:center;font-size:33px;font-weight:600;margin-top:16px;color:#17211F}
.msg{background:#fff;border-radius:30px;padding:32px;font-size:33px;line-height:1.4}
.hand{position:absolute;width:128px;z-index:5;filter:drop-shadow(0 6px 10px rgba(0,0,0,.35))}
.cap{font-size:29px;color:#5F6C69;padding:4px 30px 16px;font-weight:600}
.add{background:#0F7A5C;color:#fff;border-radius:18px;padding:18px 28px;font-size:31px;font-weight:700}
"""
HAND = """<svg class="hand" style="%s" viewBox="0 0 100 130"><path d="M38 8c7 0 11 5 11 11v36c2-5 15-5 17 3 4-5 14-3 15 5 5-3 13 0 13 8v24c0 21-13 33-33 33-17 0-25-8-32-21L10 78c-4-8 5-15 12-9l6 7V19c0-6 4-11 10-11z" fill="#fff" stroke="#12302C" stroke-width="5" stroke-linejoin="round"/></svg>"""
sk = lambda w: f'<div class="row"><div class="sk" style="width:{w}px"></div></div>'
PAGES = {
 1: ("Avval nomni nusxalang, keyin sozlamani oching", f"""<div class="bar">Himoya boti</div>
   <div class="msg"><b>Himoyani yoqish</b><div class="sk" style="width:88%;margin-top:24px"></div><div class="sk" style="width:94%;margin-top:18px"></div><div class="sk" style="width:62%;margin-top:18px"></div></div>
   <div class="btn hot">Bot nomini nusxalash<br><span style="font-size:27px;color:#6B4E00">1-bo'lib shuni bosing</span></div>
   <div class="btn hot">Sozlamani ochish<br><span style="font-size:27px;color:#6B4E00">keyin shuni bosing</span></div>
   <div class="btn dim">Ulandimi? Tekshirish</div>{HAND % 'right:26px;top:560px'}"""),
 2: ("Pastga suring va shu qatorni bosing", f"""<div class="bar">Аккаунт</div>
   <div class="card">{sk(330)}{sk(250)}{sk(390)}</div>
   <div class="card">{sk(290)}{sk(360)}</div>
   <div class="row hot" style="min-height:140px"><div style="font-size:38px">Автоматизация чатов<small style="color:#6B4E00">inglizchada: Chat Automation</small></div></div>
   <div class="card" style="margin-top:26px">{sk(300)}</div>
   <svg style="position:absolute;right:52px;top:190px;width:76px" viewBox="0 0 60 200"><path d="M30 8v170M6 152l24 30 24-30" stroke="#0F7A5C" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>{HAND % 'right:20px;top:790px'}"""),
 3: ("Nomni qo'ying va botni qo'shing", f"""<div class="bar">Автоматизация чатов</div>
   <div class="card" style="height:150px;display:grid;place-items:center"><div class="sk" style="width:470px"></div></div>
   <div class="hot row" style="min-height:124px;font-size:38px"><span>@uzimizgabot</span></div>
   <div class="cap" style="padding-top:18px">Barmog'ingizni bosib turing, keyin «Вставить»</div>
   <div class="card" style="margin-top:14px"><div class="row" style="min-height:150px"><div style="display:flex;gap:24px;align-items:center"><svg width="84" height="84" viewBox="0 0 84 84"><circle cx="42" cy="42" r="42" fill="#0F7A5C"/><path d="M42 18l20 8v15c0 13-9 21-20 26-11-5-20-13-20-26V26z" fill="#fff"/><path d="M33 42l7 7 12-13" stroke="#0F7A5C" stroke-width="5" fill="none" stroke-linecap="round"/></svg><div><b>Himoya boti</b><small>@uzimizgabot</small></div></div><div class="add">Добавить</div></div></div>{HAND % 'right:18px;top:680px'}"""),
 4: ("Hamma chatni tanlang va o'chirishga ruxsat bering", """<div class="bar">Автоматизация чатов</div>
   <div class="cap">Qaysi chatlar</div><div class="card"><div class="row hot"><span>Hamma shaxsiy chatlar</span><svg width="46" height="46" viewBox="0 0 40 40"><path d="M6 21l10 10 18-22" stroke="#18A06B" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div class="row dim">Faqat tanlangan chatlar</div></div>
   <div class="cap">Ruxsatlar</div><div class="card"><div class="row hot"><span>Kelgan xabarni o'chirish<small style="color:#6B4E00">удаление полученных</small></span><i class="sw on"></i></div><div class="row dim">Xabarga javob yozish<i class="sw"></i></div><div class="row dim">Profilni o'zgartirish<i class="sw"></i></div></div>
   <div style="position:absolute;left:34px;right:34px;bottom:104px;background:#D8F3E6;color:#0B5B42;border-radius:28px;padding:30px;font-size:34px;font-weight:700;text-align:center">Tayyor! Bot «Himoya yoqildi» deb yozadi</div>"""),
}
OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for n, (title, body) in PAGES.items():
        pg.set_content(f"<style>{CSS}</style><div class=top><div class=n>{n}</div><h1>{title}</h1></div><div class=ph>{body}</div>")
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(OUT / f"{n}.png"))
    b.close()
