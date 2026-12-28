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

# ======== round 4 ========
# afisha: no subtitle line
tpl = rep(tpl, '\n      <span class="l" style="flex:1 0 100%;margin-top:10px;opacity:.6">16 июля · места сообщим позже</span>', '')
# afisha copy; times are approximate for now
script = rep(script, "{ img: 'assets/church.webp', time: '16:00', t: 'Венчание', d: nb('Храм Всех святых, в земле Российской просиявших. Только для своих.'), side: 'flex-start' }",
                     "{ img: 'assets/church.webp', time: '~16:00', t: 'Венчание', d: nb('Храм Всех святых, в земле Российской просиявших. Для самых близких'), heart: true, side: 'flex-start' }")
script = rep(script, "time: '17:30', t: 'Фойе', d: nb('Собираемся, поднимаем первые бокалы и закусываем бутербродом с икрой.'),",
                     "time: '~17:30', t: 'Фойе', d: nb('Встречаемся, обнимаемся и ждём третьего звонка. Адрес сообщим позже.'),")
script = rep(script, "time: '18:00', t: 'Концерт', d: nb('Третий звонок, гаснет свет, поднимается занавес. Три отделения, около двух часов.'),",
                     "time: '~18:00', t: 'Концерт', d: nb('Третий звонок, гаснет свет, поднимается занавес: три отделения вместе с вами. Адрес сообщим позже.'),")
script = rep(script, "time: '20:00', t: 'Вечер для своих', d: nb('Музыка, разговоры, танцы для тех, кто захочет. Просто побыть вместе.'),",
                     "time: '~20:00', t: 'Вечер для своих', d: nb('Когда стихнут аплодисменты, остаёмся вместе: танцы, разговоры и вкусный торт.'),")
tpl = rep(tpl, '<p style="margin:8px 0 0;max-width:320px">{{r.d}}</p>',
          '<p style="margin:8px 0 0;max-width:320px">{{r.d}}<sc-if value="{{r.heart}}" hint-placeholder-val="{{ false }}">&nbsp;<svg viewBox="0 0 24 22" aria-label="с любовью" role="img" style="display:inline-block;width:17px;height:16px;vertical-align:-2px"><path d="M12 20C6 15.6 2 12 2 7.6 2 4.6 4.4 2.4 7.2 2.4 9.4 2.4 11 3.6 12 5.4 13 3.6 14.6 2.4 16.8 2.4 19.6 2.4 22 4.6 22 7.6 22 12 18 15.6 12 20Z" fill="none" stroke="#4a0710" stroke-width="1.5" stroke-linejoin="round" filter="url(#pencil)"></path></svg></sc-if></p>')
# programme intro: one flowing sentence instead of three short ones
tpl = rep(tpl, 'Вечер в&nbsp;трёх отделениях с&nbsp;двумя антрактами. Живая музыка, номера друзей и&nbsp;семьи. Программа пополняется до&nbsp;самой премьеры.',
          'Три отделения и&nbsp;два антракта, живая музыка и&nbsp;номера друзей и&nbsp;семьи, а&nbsp;программа будет пополняться до&nbsp;самой премьеры.')

# backstage: the heading no longer slides with the scroll
tpl = rep(tpl, '<div class="stick-col" style="flex:1 1 260px;align-self:flex-start;position:sticky;top:110px;padding-top:clamp(20px,4vw,60px)">',
          '<div style="flex:1 1 260px;align-self:flex-start;padding-top:clamp(20px,4vw,60px)">')

# lamps: standing on headings and lines, softly glowing; no more floating
tpl = _re.sub(r'\s*<img class="lamp lamp-[abc]"[^>]*>', '', tpl)
assert 'class="lamp ' not in tpl
helmet = rep(helmet, '@keyframes lampin', '.lamp-in{display:block;flex:none;width:auto;animation:glow 3.4s ease-in-out infinite alternate}\n@keyframes lampin')
helmet = rep(helmet, '.lamp,.rec,', '.lamp,.lamp-in,.rec,')
tpl = rep(tpl, '<p class="h" style="margin:0;font-size:clamp(44px,6vw,92px);line-height:.95;letter-spacing:.06em;text-transform:uppercase">Закулисье</p>',
          '<p class="h" style="margin:0;font-size:clamp(44px,6vw,92px);line-height:.95;letter-spacing:.06em;text-transform:uppercase;display:flex;align-items:flex-end;gap:.18em">Закулисье<img class="lamp-in" src="assets/lamp-a.webp" alt="" aria-hidden="true" style="height:1.1em;transform:translateY(.06em)"></p>')
tpl = rep(tpl, '<p class="h" style="margin:0;font-size:clamp(56px,8vw,128px);line-height:.92;letter-spacing:.02em">Костюмерная</p>',
          '<p class="h" style="margin:0;font-size:clamp(56px,8vw,128px);line-height:.92;letter-spacing:.02em;display:flex;justify-content:center;align-items:flex-end;gap:.14em"><img class="lamp-in hide-m" src="assets/lamp-b.webp" alt="" aria-hidden="true" style="height:.9em;transform:translateY(.04em)">Костюмерная</p>')
tpl = rep(tpl, '<div class="rv" style="border-top:1px solid #1f1b1a;padding-top:18px"><p class="h" style="margin:0;font-size:clamp(24px,2.2vw,30px);letter-spacing:.06em;text-transform:uppercase">Буфет</p>',
          '<div class="rv" style="position:relative;border-top:1px solid #1f1b1a;padding-top:18px"><img class="lamp-in" src="assets/lamp-c.webp" alt="" aria-hidden="true" style="position:absolute;right:4px;bottom:100%;height:clamp(64px,6vw,86px)"><p class="h" style="margin:0;font-size:clamp(24px,2.2vw,30px);letter-spacing:.06em;text-transform:uppercase">Буфет</p>')

# doors: same drawing animation, ragged hand-made edge like before
tpl = rep(tpl, '<filter id="wc"', '<filter id="rough" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency=".08" numOctaves="3" seed="11"></feTurbulence><feDisplacementMap in="SourceGraphic" scale="6"></feDisplacementMap></filter>\n  <filter id="wc"')
tpl = rep(tpl, '<g fill="none" stroke="#1f1b1a" stroke-linecap="round" stroke-linejoin="round" filter="url(#pencil)"><path data-draw="door"',
          '<g fill="none" stroke="#1f1b1a" stroke-linecap="round" stroke-linejoin="round" filter="url(#rough)"><path data-draw="door"')
tpl = rep(tpl, 'data-d="M6 9C60 7 130 9.5 194 7.5L192.5 293C130 294.5 70 292 7.5 294L6 9" stroke-width="1.6"', 'data-d="M6 9C60 7 130 9.5 194 7.5L192.5 293C130 294.5 70 292 7.5 294L6 9" stroke-width="2.6"')
tpl = rep(tpl, 'data-d="M11 5C70 4 140 6 190 4.6L196 288" stroke-width=".8" opacity=".55"', 'data-d="M11 5C70 4 140 6 190 4.6L196 288" stroke-width="1.1" opacity=".6"')
tpl = rep(tpl, ' 29.4 130.4L30 34" stroke-width="1.1"', ' 29.4 130.4L30 34" stroke-width="1.9"')
tpl = rep(tpl, ' 30.4 268.4L29.6 156" stroke-width="1.1"', ' 30.4 268.4L29.6 156" stroke-width="1.9"')
tpl = rep(tpl, '152.6 148 154 146 156 146" stroke-width="1.3"', '152.6 148 154 146 156 146" stroke-width="2"')
tpl = rep(tpl, 'data-d="M10 10L190 10L190 290L10 290Z" fill="{{d.door}}" data-door-fill', 'data-d="M10 10L190 10L190 290L10 290Z" fill="{{d.door}}" filter="url(#rough)" data-door-fill')

# music hint: lives inside the record button so the arrow lands on the record
tpl = _re.sub(r'  <div class="\{\{hintCls\}\}" aria-hidden="true">.*?</svg></div>\n', '', tpl, flags=_re.S)
tpl = rep(tpl, '<button onClick="{{toggleMusic}}" aria-pressed="{{playing}}" aria-label="{{musicLabel}}" style="min-width:44px;min-height:44px;display:flex;',
          '<button onClick="{{toggleMusic}}" aria-pressed="{{playing}}" aria-label="{{musicLabel}}" style="position:relative;min-width:44px;min-height:44px;display:flex;')
tpl = rep(tpl, '<span class="l" style="font-size:9px">{{musicShort}}</span>\n      </button>',
          '<span class="l" style="font-size:9px">{{musicShort}}</span>\n'
          '        <span class="{{hintCls}}" aria-hidden="true"><span class="s" style="font-size:clamp(34px,3vw,44px);white-space:nowrap;margin-top:26px">включите музыку</span><svg viewBox="0 0 60 60" style="width:40px;height:40px;overflow:visible;flex:none"><path d="M4 54C22 52 34 42 40 10M31 17l9-9 6 11" fill="none" stroke="#4a0710" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" filter="url(#pencil)"></path></svg></span>\n'
          '      </button>')
helmet = rep(helmet, '.rec-hint{position:absolute;top:calc(100% + 2px);right:clamp(22px,4vw,64px);', '.rec-hint{position:absolute;top:calc(100% - 4px);right:calc(100% - 30px);')
helmet = rep(helmet, ' .host-row>div{flex:none!important}', ' .pin-d .lamp-in{height:46px!important}.host-row>div{flex:none!important}')
# afisha drawings: no paper box behind them, so the line shows through the white
tpl = rep(tpl, 'object-fit:contain;flex:0 0 auto;background:#fdfcfa;mix-blend-mode:multiply">', 'object-fit:contain;flex:0 0 auto;mix-blend-mode:multiply">')


# up to 10 guests per form (the script takes 10); the add button hides at 10
script = rep(script, "addGuest: () => this.setState({ guests: [...this.state.guests, ''] }),",
             "addGuest: () => this.state.guests.length < 10 && this.setState({ guests: [...this.state.guests, ''] }), hideAdd: G.length >= 10,")
tpl = rep(tpl, '<button type="button" onClick="{{addGuest}}" class="l"', '<button type="button" onClick="{{addGuest}}" hidden="{{hideAdd}}" class="l"')

# ticket on the site: no "presents", July 2027, guest label centred, lighter paper
tpl = rep(tpl, '<div style="display:flex;background:#efe9df;color:#1f1b1a;filter:drop-shadow', '<div style="display:flex;background:#f7f3ee;color:#1f1b1a;filter:drop-shadow')
tpl = rep(tpl, '<p class="l" style="margin:0;font-size:9px">Vlad &amp; Zoe представляют</p>\n              <p class="h" style="margin:8px 0 0;', '<p class="h" style="margin:4px 0 0;')
tpl = rep(tpl, '<p class="h" style="margin:2px 0 0;font-size:14px">16.07.27</p>', '<p class="h" style="margin:2px 0 0;font-size:14px">июль 2027</p>')
tpl = rep(tpl, '<p class="s" style="margin:8px 0 0;font-size:clamp(34px,3.6vw,48px);color:#4a0710;min-height:1em">{{t.name}}</p>',
          '<p class="l" style="margin:10px 0 0;font-size:8px;opacity:.6">гость</p><p class="s" style="margin:0;font-size:clamp(34px,3.6vw,48px);color:#4a0710;min-height:1em">{{t.name}}</p>')

# organizer: polite wording
tpl = rep(tpl, 'Наш организатор. С&nbsp;любыми вопросами о&nbsp;дороге, времени, номерах и&nbsp;сюрпризах смело пишите ей.',
          'Наш организатор. О&nbsp;дороге, времени, номерах и&nbsp;сюрпризах пишите в&nbsp;WhatsApp.')

# ======== round 6 (28 Dec) ========
# video: frame both of us a bit higher and more to the centre
tpl = rep(tpl, '<video src="assets/perform.mp4" poster="assets/perform-poster.jpg" autoplay="" muted="" loop="" playsinline="" aria-label="Зоя поёт на сцене под гитару" style="display:block;width:100%;aspect-ratio:4 / 5;object-fit:cover;filter:contrast(1.05)"></video>',
          '<div style="overflow:hidden;aspect-ratio:4 / 5"><video src="assets/perform.mp4" poster="assets/perform-poster.jpg" autoplay="" muted="" loop="" playsinline="" aria-label="Зоя и Влад на сцене: песня под гитару" style="display:block;width:100%;height:100%;object-fit:cover;filter:contrast(1.05);transform:scale(1.14);transform-origin:72% 92%"></video></div>')
tpl = rep(tpl, 'зрители нам так&nbsp;же дороги.', 'зрители нам также дороги.')
tpl = rep(tpl, 'Как мы&nbsp;готовим премьеру: репетиции, примерки, ткани и&nbsp;эскизы.', 'Мы уже готовим программу!')
tpl = rep(tpl, 'Три двери и&nbsp;три образа: светлое венчание, вечерний концерт и&nbsp;детали, которые соберут зал в&nbsp;одну сцену',
          'Три двери для образов: светлое венчание, вечерний концерт и&nbsp;детали, которые помогут нам быть красивыми на&nbsp;фотографиях)')
script = rep(script, "d: nb('Храм Всех святых, в земле Российской просиявших. Для самых близких'),",
                     "d: nb('Храм Всех святых, ул. Терешковой, 35, Академгородок, Новосибирск. Для самых близких'),")
# buffet lamp: stands next to the title instead of floating at the edge
tpl = rep(tpl, '<img class="lamp-in" src="assets/lamp-c.webp" alt="" aria-hidden="true" style="position:absolute;right:4px;bottom:100%;height:clamp(64px,6vw,86px)"><p class="h" style="margin:0;font-size:clamp(24px,2.2vw,30px);letter-spacing:.06em;text-transform:uppercase">Буфет</p>',
          '<p class="h" style="margin:0;font-size:clamp(24px,2.2vw,30px);letter-spacing:.06em;text-transform:uppercase;display:flex;align-items:flex-end;gap:.3em">Буфет<img class="lamp-in" src="assets/lamp-c.webp" alt="" aria-hidden="true" style="height:1.9em;margin-top:-1em;transform:translateY(.12em)"></p>')
helmet = rep(helmet, ' .pin-d .lamp-in{height:46px!important}', '')
# phones and in-app browsers (Telegram): no endlessly repainting glow filters while scrolling
helmet = rep(helmet, '.lamp-in{display:block;flex:none;width:auto;animation:glow 3.4s ease-in-out infinite alternate}',
             '.lamp-in{display:block;flex:none;width:auto;animation:glow 3.4s ease-in-out infinite alternate}\n@media (hover:none),(max-width:700px){.lamp-in{animation:none;filter:drop-shadow(0 4px 12px rgba(255,190,110,.55))}}')
