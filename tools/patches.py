# Edits applied to the design before conversion (DC syntax). Runs inside convert.py.

def rep(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)

# --- logic ---
script = rep(script, "playing: false, menu: false,", "playing: false, sending: false, formError: '', menu: false,")
script = rep(script, "toggleMusic: () => this.setState({ playing: !playing }),",
             "toggleMusic: () => window.__music(!playing, p => this.setState({ playing: p })),")
script = rep(script, "send: e => { e.preventDefault(); this.setState({ sent: true }); }",
             "send: e => { e.preventDefault(); if (!this.state.sending) window.__sendForm(this, e.target); },\n"
             "      sending: this.state.sending, formError: this.state.formError")
script = rep(script, "sendLabel: G.length > 1 ? 'Получить билеты' : 'Получить билет',",
             "sendLabel: this.state.sending ? 'Выписываем…' : (G.length > 1 ? 'Получить билеты' : 'Получить билет'),")
script = rep(script, "label: i === 0 ? 'Ваше имя' : 'Гость ' + (i + 1), canDel: i > 0,",
             "label: i === 0 ? 'Ваше имя' : 'Гость ' + (i + 1), canDel: i > 0, req: i === 0,")

# --- template ---
tpl = rep(tpl, '<input id="{{g.id}}" value="{{g.val}}" onInput="{{g.input}}" placeholder="имя и фамилия">',
          '<input id="{{g.id}}" value="{{g.val}}" onInput="{{g.input}}" required="{{g.req}}" autocomplete="name" placeholder="имя и фамилия">')
tpl = rep(tpl, '<input id="v3-mail" name="mail" type="email" autocomplete="email" placeholder="name@mail.ru">',
          '<input id="v3-mail" name="mail" type="email" autocomplete="email" required placeholder="name@mail.ru">')
# honeypot against bots, invisible to people
tpl = rep(tpl, '<label class="l">Почта для билетов',
          '<label aria-hidden="true" style="position:absolute;left:-9999px">Не заполняйте<input name="website" tabindex="-1" autocomplete="off"></label>\n'
          '            <label class="l">Почта для билетов')
tpl = rep(tpl, '<button type="submit" class="l" style="align-self:flex-start;min-height:52px;padding:0 34px;background:#fdfcfa;color:#4a0710;border:0;border-radius:99px;cursor:pointer">{{sendLabel}}</button>',
          '<button type="submit" disabled="{{sending}}" class="l" style="align-self:flex-start;min-height:52px;padding:0 34px;background:#fdfcfa;color:#4a0710;border:0;border-radius:99px;cursor:pointer">{{sendLabel}}</button>\n'
          '            <sc-if value="{{formError}}"><p role="alert" style="margin:0;font-size:14px;color:#ffd9d9;max-width:440px">{{formError}}</p></sc-if>')
tpl = rep(tpl, 'Билеты выписаны. Пришлём их&nbsp;на&nbsp;почту ближе к&nbsp;премьере.',
          'Билеты выписаны и&nbsp;уже летят к&nbsp;вам на&nbsp;почту. Если письма нет через пару минут, загляните в&nbsp;папку «Спам».')

# self-hosted fonts (Google Fonts can be slow or blocked for some guests)
import re as _re
helmet = _re.sub(r'<link rel="preconnect"[^>]*>\s*', '', helmet)
helmet = _re.sub(r'<link href="https://fonts.googleapis.com[^>]*>', '<link href="assets/fonts/fonts.css" rel="stylesheet">', helmet)
assert 'googleapis' not in helmet

# ======== round 2: animations that work in every browser ========
# scroll-driven CSS (Chrome-only) is replaced by assets/anim.js
helmet = _re.sub(r'@supports \(animation-timeline: view\(\)\)\{.*?\n\}\n', '', helmet, flags=_re.S)
assert 'animation-timeline' not in helmet

# ticker: lighter and smaller
tpl = rep(tpl, '<div class="run h" style="display:inline-block;font-size:clamp(18px,2vw,26px);letter-spacing:.14em;text-transform:uppercase">',
          '<div class="run" style="display:inline-block;font:400 clamp(13px,1.25vw,16px)/1.4 Forum,serif;letter-spacing:.24em;text-transform:uppercase;color:#3a302d">')
tpl = rep(tpl, 'border-block:1px solid #1f1b1a;overflow:hidden;white-space:nowrap;padding:14px 0">',
          'border-block:1px solid rgba(31,27,26,.35);overflow:hidden;white-space:nowrap;padding:11px 0">')

# calendar rings: drawn by anim.js when the calendar comes into view
tpl = rep(tpl, '<path class="{{d.lnc}}" pathLength="1" d="{{d.ring}}" stroke-width="{{d.sw}}" vector-effect="non-scaling-stroke"></path>',
          '<path data-d="{{d.ring}}" data-draw="cal" data-delay="{{d.dly}}" stroke-width="{{d.sw}}"></path>')
tpl = rep(tpl, '<path class="{{d.lnc}}" pathLength="1" d="{{d.ring2}}" stroke-width=".9" opacity=".55" vector-effect="non-scaling-stroke"></path>',
          '<path data-d="{{d.ring2}}" data-draw="cal" data-delay="{{d.dly2}}" stroke-width="1.1" opacity=".55"></path>')
script = rep(script, "ring: rg[0], ring2: rg[1],", "ring: rg[0], ring2: rg[1], dly: n === 7 ? '2.3' : '0', dly2: n === 7 ? '3.4' : '1.4', sw: n === 7 ? '1.4' : '2.6',")
script = rep(script, "sw: n === 7 ? '1' : '1.8', ", "")

# afisha route line and backstage line: thicker, drawn with the scroll
tpl = rep(tpl, '<path class="ln" pathLength="1" d="M700 60C900 70 1020 150 900 235S380 230 300 300 420 420 640 470 1080 520 1000 640 520 720 420 780 380 900 560 960" stroke-width=".8" vector-effect="non-scaling-stroke"></path><path class="ln" pathLength="1" d="M704 66C906 78 1026 158 904 243S386 238 306 308 426 428 646 478" stroke-width=".5" opacity=".6" vector-effect="non-scaling-stroke"></path>',
          '<path data-draw="scroll" data-d="M700 60C900 70 1020 150 900 235S380 230 300 300 420 420 640 470 1080 520 1000 640 520 720 420 780 380 900 560 960" stroke-width="3.2"></path><path data-draw="scroll" data-d="M704 66C906 78 1026 158 904 243S386 238 306 308 426 428 646 478" stroke-width="1.4" opacity=".6"></path>')
tpl = rep(tpl, 'filter="url(#pencil)" opacity=".5"><path data-draw', 'filter="url(#pencil)" opacity=".85"><path data-draw')
tpl = rep(tpl, '<path class="ln" pathLength="1" d="M60 20C260 10 420 60 560 80S760 120 600 150" stroke-width="1.4" vector-effect="non-scaling-stroke"></path><path class="ln" pathLength="1" d="M64 26C264 16 424 66 564 86S764 126 604 156" stroke-width=".7" opacity=".5" vector-effect="non-scaling-stroke"></path>',
          '<path data-draw="scroll" data-d="M60 20C260 10 420 60 560 80S760 120 600 150" stroke-width="3.2"></path><path data-draw="scroll" data-d="M64 26C264 16 424 66 564 86S764 126 604 156" stroke-width="1.4" opacity=".5"></path>')

# doors: drawn one after another, then filled
tpl = rep(tpl, '<path d="M10 10H190V290H10Z" fill="{{d.door}}" filter="url(#brush)"></path><g fill="none" stroke="#1f1b1a" stroke-linecap="round" filter="url(#brush)"><path d="M8 8H192V292H8Z" stroke-width="6"></path><path d="M30 34H170V130H30Z" stroke-width="4"></path><path d="M30 156H170V268H30Z" stroke-width="4"></path><path d="M152 148v12" stroke-width="7"></path></g>',
          '<path d="M10 10H190V290H10Z" fill="{{d.door}}" filter="url(#brush)" data-door-fill="{{d.i}}"></path><g fill="none" stroke="#1f1b1a" stroke-linecap="round" stroke-linejoin="round" filter="url(#brush)"><path data-draw="door" data-door="{{d.i}}" data-part="0" data-d="M8 8L192 8L192 292L8 292L8 8" stroke-width="6"></path><path data-draw="door" data-door="{{d.i}}" data-part="1" data-d="M30 34L170 34L170 130L30 130L30 34" stroke-width="4"></path><path data-draw="door" data-door="{{d.i}}" data-part="2" data-d="M30 156L170 156L170 268L30 268L30 156" stroke-width="4"></path><path data-draw="door" data-door="{{d.i}}" data-part="3" data-d="M152 148L152 160" stroke-width="7"></path></g>')
script = rep(script, "return { ...d, open: String(o),", "return { ...d, i: String(i), open: String(o),")
tpl = rep(tpl, '<div class="doors" style=', '<div class="doors" data-doors style=')

# lamps: in the side margins, drifting with the scroll, never over text
tpl = rep(tpl, 'class="lamp lamp-a" src="assets/lamp-a.webp" alt="" aria-hidden="true" style="--r:-14deg;left:36%;top:clamp(20px,3vw,50px);width:clamp(64px,6.4vw,100px)"',
          'class="lamp lamp-a" data-parallax="60" src="assets/lamp-a.webp" alt="" aria-hidden="true" style="--r:-8deg;right:max(12px,calc((100% - 1200px) / 2 - 104px));top:24px;width:clamp(54px,5.4vw,84px)"')
tpl = rep(tpl, 'class="lamp lamp-b" src="assets/lamp-b.webp" alt="" aria-hidden="true" style="--r:12deg;left:24%;top:clamp(40px,5vw,80px);width:clamp(70px,7vw,110px)"',
          'class="lamp lamp-b" data-parallax="70" src="assets/lamp-b.webp" alt="" aria-hidden="true" style="--r:8deg;left:max(12px,calc((100% - 1200px) / 2 - 110px));top:40px;width:clamp(56px,5.6vw,88px)"')
tpl = rep(tpl, 'class="lamp lamp-c" src="assets/lamp-c.webp" alt="" aria-hidden="true" style="--r:-10deg;right:20%;top:-36px;width:clamp(56px,5.4vw,84px)"',
          'class="lamp lamp-c" data-parallax="50" src="assets/lamp-c.webp" alt="" aria-hidden="true" style="--r:-6deg;right:max(12px,calc((100% - 1200px) / 2 - 100px));top:-60px;width:clamp(50px,5vw,78px)"')
helmet = rep(helmet, ' .lamp{width:58px!important}', ' .lamp{width:34px!important}.lamp-c{display:none}')
helmet = rep(helmet, ' .lamp-a{left:auto!important;right:6%!important;top:18px!important}\n .lamp-b{left:8%!important;top:20px!important}\n .lamp-c{right:10%!important;top:-24px!important}\n',
             ' .lamp-a{right:8px!important;top:4px!important}\n .lamp-b{left:8px!important;top:4px!important}\n')
# lamps: sway lives on the img, scroll drift on a wrapper transform set by anim.js (translate var)
helmet = rep(helmet, '.lamp{position:absolute;pointer-events:none;z-index:0;transform-origin:50% 0;transform:rotate(var(--r,0deg));',
             '.lamp{position:absolute;pointer-events:none;z-index:0;transform-origin:50% 0;translate:0 var(--py,0px);transform:rotate(var(--r,0deg));')

# ticket column no longer slides with the scroll
tpl = rep(tpl, '<div class="stick-col" style="flex:1 1 440px;max-width:640px;position:sticky;top:12vh;display:grid;padding:{{stackPad}}">',
          '<div style="flex:1 1 440px;max-width:640px;display:grid;padding:{{stackPad}}">')

# curtains: soft inner edge, deep fold shading
helmet = rep(helmet, '.cl{animation:curL 2.4s cubic-bezier(.7,0,.2,1) .5s both}',
             '.cl{animation:curL 2.6s cubic-bezier(.65,0,.25,1) .5s both}\n'
             '.cl::after{content:"";position:absolute;inset:0;pointer-events:none}\n'
             '.cl-l{-webkit-mask:linear-gradient(90deg,#000 calc(100% - 16px),transparent);mask:linear-gradient(90deg,#000 calc(100% - 16px),transparent)}\n'
             '.cl-r{-webkit-mask:linear-gradient(-90deg,#000 calc(100% - 16px),transparent);mask:linear-gradient(-90deg,#000 calc(100% - 16px),transparent)}\n'
             '.cl-l::after{background:linear-gradient(90deg,transparent calc(100% - 140px),rgba(20,0,4,.35) calc(100% - 50px),rgba(255,190,190,.12) calc(100% - 22px),rgba(20,0,4,.5))}\n'
             '.cl-r::after{background:linear-gradient(-90deg,transparent calc(100% - 140px),rgba(20,0,4,.35) calc(100% - 50px),rgba(255,190,190,.12) calc(100% - 22px),rgba(20,0,4,.5))}')
tpl = rep(tpl, '<div class="cl" aria-hidden="true" style="position:absolute;left:0;top:-80px;bottom:0;width:50.5%;',
          '<div class="cl cl-l" aria-hidden="true" style="position:absolute;left:0;top:-80px;bottom:0;width:53%;')
tpl = rep(tpl, '<div class="cl" aria-hidden="true" style="position:absolute;right:0;top:-80px;bottom:0;width:50.5%;',
          '<div class="cl cl-r" aria-hidden="true" style="position:absolute;right:0;top:-80px;bottom:0;width:53%;')
helmet = rep(helmet, '@keyframes curL{from{transform:translateX(0)}}', '@keyframes curL{from{transform:translateX(0)}}')

# record in the header: always turning, faster while music plays; handwritten hint that fades
helmet = rep(helmet, '.spin{animation:spin 6s linear infinite}\n.spin.paused{animation-play-state:paused}',
             '.spin{animation:spin 6s linear infinite}\n.rec{animation:spin 9s linear infinite}.rec.fast{animation-duration:2.2s}\n'
             '.rec-hint{position:absolute;top:calc(100% + 2px);right:clamp(22px,4vw,64px);display:flex;align-items:flex-start;gap:4px;pointer-events:none;color:#4a0710;opacity:0;animation:hintIn 7s ease 3.6s both}\n'
             '.rec-hint.gone{animation:none;opacity:0;transition:opacity .4s}\n'
             '@keyframes hintIn{0%{opacity:0;transform:translateY(6px)}10%,78%{opacity:1;transform:none}100%{opacity:0}}')
script = rep(script, "playing: String(playing), spinCls: playing ? 'spin' : 'spin paused',", "playing: String(playing), spinCls: playing ? 'rec fast' : 'rec', hintCls: this.state.hinted || playing ? 'rec-hint gone' : 'rec-hint',")
script = rep(script, "toggleMusic: () => window.__music(", "toggleMusic: () => this.setState({ hinted: true }) || window.__music(")
OLD_H = '''      </button>
    </div>
  </div>
  <sc-if value="{{menuIsOpen}}" hint-placeholder-val="{{ false }}">'''
HINT = '''  <div class="{{hintCls}}" aria-hidden="true"><span class="s" style="font-size:clamp(34px,3vw,44px);white-space:nowrap;margin-top:24px">включите музыку</span><svg viewBox="0 0 60 60" style="width:44px;height:44px;overflow:visible"><path d="M6 52C20 50 36 40 44 14M36 20l8-8 5 10" fill="none" stroke="#4a0710" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#pencil)"></path></svg></div>
'''
tpl = rep(tpl, OLD_H, OLD_H.replace('  <sc-if value="{{menuIsOpen}}"', HINT + '  <sc-if value="{{menuIsOpen}}"'))
# the reduced-motion rule names .lamp etc.; add new pieces
helmet = rep(helmet, '.lamp,.open-up,', '.lamp,.rec,.rec-hint,.open-up,')

# ======== round 3: light pencil doors, smaller ========
tpl = rep(tpl, '<g fill="none" stroke="#1f1b1a" stroke-linecap="round" stroke-linejoin="round" filter="url(#brush)"><path data-draw="door" data-door="{{d.i}}" data-part="0" data-d="M8 8L192 8L192 292L8 292L8 8" stroke-width="6"></path><path data-draw="door" data-door="{{d.i}}" data-part="1" data-d="M30 34L170 34L170 130L30 130L30 34" stroke-width="4"></path><path data-draw="door" data-door="{{d.i}}" data-part="2" data-d="M30 156L170 156L170 268L30 268L30 156" stroke-width="4"></path><path data-draw="door" data-door="{{d.i}}" data-part="3" data-d="M152 148L152 160" stroke-width="7"></path></g>',
          '<g fill="none" stroke="#1f1b1a" stroke-linecap="round" stroke-linejoin="round" filter="url(#pencil)">'
          '<path data-draw="door" data-door="{{d.i}}" data-part="0" data-d="M6 9C60 7 130 9.5 194 7.5L192.5 293C130 294.5 70 292 7.5 294L6 9" stroke-width="1.6"></path>'
          '<path data-draw="door" data-door="{{d.i}}" data-part="1" data-d="M11 5C70 4 140 6 190 4.6L196 288" stroke-width=".8" opacity=".55"></path>'
          '<path data-draw="door" data-door="{{d.i}}" data-part="1" data-d="M30 34C80 33 130 35 170 33.6L170.6 130C120 131 80 129.4 29.4 130.4L30 34" stroke-width="1.1"></path>'
          '<path data-draw="door" data-door="{{d.i}}" data-part="2" data-d="M29.6 156C80 155 130 157 170.4 155.6L170 268C120 269 80 267.4 30.4 268.4L29.6 156" stroke-width="1.1"></path>'
          '<path data-draw="door" data-door="{{d.i}}" data-part="3" data-d="M156 146C160.6 146 162 150 160 153C157.6 156.4 152.6 154.6 152.6 151C152.6 148 154 146 156 146" stroke-width="1.3"></path>'
          '</g>')
tpl = rep(tpl, 'fill="{{d.door}}" filter="url(#brush)" data-door-fill="{{d.i}}"', 'fill="{{d.door}}" data-door-fill="{{d.i}}"')
tpl = rep(tpl, '<path d="M6 6H194V294H6Z" fill="{{d.inner}}" filter="url(#brush)"></path>', '<path d="M6 6H194V294H6Z" fill="{{d.inner}}"></path>')
tpl = rep(tpl, '<div style="flex:1 1 240px;max-width:330px;display:flex;flex-direction:column;align-items:center">',
          '<div style="flex:0 1 230px;max-width:230px;display:flex;flex-direction:column;align-items:center">')
helmet = rep(helmet, '.doors>div{flex:none!important;width:min(230px,64vw)}', '.doors>div{flex:none!important;width:min(190px,52vw)}')
tpl = rep(tpl, 'gap:clamp(20px,3vw,40px);margin-top:clamp(40px,5vw,70px)">', 'gap:clamp(28px,4vw,64px);margin-top:clamp(40px,5vw,70px)">')

# ======== organizer phone, centred on phones ========
tpl = rep(tpl, '<a href="https://wa.me/70000000000" class="l" style="min-height:44px;display:inline-flex;align-items:center;gap:10px;color:inherit;text-decoration:none;border-bottom:1px solid currentColor">+7 000 000-00-00 · WhatsApp</a>',
          '<a href="https://wa.me/79994502695" class="l" style="min-height:44px;display:inline-flex;align-items:center;gap:10px;color:inherit;text-decoration:none;border-bottom:1px solid currentColor">+7&nbsp;999&nbsp;450-26-95 · WhatsApp</a>')
tpl = rep(tpl, '<div style="display:flex;flex-wrap:wrap;gap:10px 24px;margin-top:22px;align-items:center">', '<div class="host-links" style="display:flex;flex-wrap:wrap;gap:10px 24px;margin-top:22px;align-items:center">')
helmet = rep(helmet, ' .host-row{text-align:center}', ' .host-row{text-align:center}.host-links{justify-content:center}')
# phone: column flex turned the 520px basis into a 520px-tall hole under the organizer
helmet = rep(helmet, ' .host-row{text-align:center}', ' .host-row>div{flex:none!important}.host-row{text-align:center}')
# door leaf must be refitted together with its drawn outline
tpl = rep(tpl, '<path d="M10 10H190V290H10Z" fill="{{d.door}}" data-door-fill="{{d.i}}"></path>',
          '<path d="M10 10H190V290H10Z" data-fit data-d="M10 10L190 10L190 290L10 290Z" fill="{{d.door}}" data-door-fill="{{d.i}}"></path>')
