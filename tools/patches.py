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
