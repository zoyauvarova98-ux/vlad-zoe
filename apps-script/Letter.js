/**
 * Письмо гостю с билетами — в стиле сайта: винная шапка как блок «Ваш билет»,
 * дальше белый лист как программка: всё по центру, карандашные разделители, без жёстких линий.
 * Рукописные надписи — картинками (их почта показывает везде одинаково), остальное — текстом
 * шрифтами сайта; где почта шрифты не грузит (Gmail), будет аккуратный гротеск.
 *
 * d: { siteUrl, tickets: [{name, no}], genres: [], act: '', hasPdf: bool }
 */
function buildLetterHtml(d) {
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nb = s => s.replace(/(^|[\s(«])([а-яёА-ЯЁ]{1,2})\s/g, '$1$2&nbsp;');
  const site = d.siteUrl.replace(/\/?$/, '/');
  const img = site + 'assets/mail/';
  const v = '?v=3';   // новая версия картинок — почта не покажет старые из кэша
  const wine = '#4a0710', ink = '#1f1b1a', soft = '#7b726c';
  const head = "Marcellus, Forum, 'Helvetica Neue', Helvetica, Arial, sans-serif";
  const body = "'Wix Madefor Text', Rubik, 'Helvetica Neue', Helvetica, Arial, sans-serif";
  const label = `font:500 10px/1.6 ${body};letter-spacing:2px;text-transform:uppercase;color:${soft}`;
  const first = (d.tickets[0] && d.tickets[0].name || '').trim().split(/\s+/)[0] || '';
  const many = d.tickets.length > 1;
  const pic = (file, alt, w, h) => `<img src="${img}${file}${v}" width="${w}" alt="${alt}" style="display:block;width:100%;max-width:${w}px;height:auto;border:0;margin:0 auto">`;
  const divider = `<tr><td align="center" style="padding:0 40px">${pic('card-divider.png', '', 520, 16)}</td></tr>`;

  const guests = d.tickets.map((t, i) => `
    ${i ? divider : ''}
    <tr><td align="center" style="padding:20px 40px 22px">
      <p style="margin:0;${label}">билет №&nbsp;${esc(t.no)}</p>
      <p style="margin:8px 0 0;font:400 26px/1.15 ${head};letter-spacing:1px;color:${ink}">${esc(t.name)}</p>
    </td></tr>`).join('');

  const stage = d.genres && d.genres.length
    ? `${divider}
    <tr><td align="center" style="padding:20px 56px 6px">
      <p style="margin:0;${label};color:${wine}">выход на&nbsp;сцену</p>
      <p style="margin:8px 0 0;font:400 14px/1.6 ${body};color:${soft}">${nb('Вы записались: ')}${esc(d.genres.join(', ').toLowerCase())}.${d.act ? ' ' + esc(d.act.charAt(0).toUpperCase() + d.act.slice(1)).replace(/\.$/, '') + '.' : ''} ${nb('Номер до 3 минут. Мы напишем вам ближе к премьере, чтобы поставить его в программу.')}</p>
    </td></tr>` : '';

  const afisha = [['~16:00', 'Венчание', 'Храм Всех святых, в земле Российской просиявших. Для самых близких'], ['~17:30', 'Фойе', 'Встречаемся и поднимаем первые бокалы'], ['~18:00', 'Концерт', 'Три отделения музыки и творчества'], ['~20:00', 'Вечер для своих', 'Танцы, разговоры и музыка без спешки']]
    .map(([t, h, s], i) => `
    ${i ? divider : ''}
    <tr><td align="center" style="padding:18px 56px 20px">
      <p style="margin:0;font:400 30px/1 ${head};color:${ink}">${t}</p>
      <p style="margin:10px 0 0;font:400 19px/1.15 ${head};letter-spacing:2px;text-transform:uppercase;color:${ink}">${h}</p>
      <p style="margin:6px 0 0;font:400 13px/1.55 ${body};color:${soft}">${nb(s)}</p>
    </td></tr>`).join('');

  return `<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light">
<title>${many ? 'Ваши билеты' : 'Ваш билет'} на премьеру</title>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Forum&family=Wix+Madefor+Text:wght@400;500&display=swap" rel="stylesheet">
<style>@import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Forum&family=Wix+Madefor+Text:wght@400;500&display=swap');</style>
</head>
<body style="margin:0;padding:0;background:#ffffff">
<div style="display:none;max-height:0;overflow:hidden">${many ? 'Ваши именные билеты' : 'Ваш именной билет'} на концерт Vlad &amp; Zoe — во вложении.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#ffffff"><tr><td align="center" style="padding:0">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff">
  <tr><td style="background:#3a050c"><a href="${site}"><img src="${img}${many ? 'header' : 'header-1'}.jpg${v}" width="600" alt="Vlad &amp; Zoe — ${many ? 'ваши билеты' : 'ваш билет'} на премьеру" style="display:block;width:100%;height:auto;border:0;color:#fdfcfa;font:22px ${head}"></a></td></tr>

  <tr><td align="center" style="padding:40px 48px 0">
    <p style="margin:0;font:400 22px/1.3 ${head};letter-spacing:1px;color:${ink}">${first ? esc(first) + ', з' : 'З'}дравствуйте!</p>
    <p style="margin:12px 0 0;font:400 15px/1.7 ${body};color:${ink}">${nb(many ? 'Ваши именные билеты на концерт и вечер талантов выписаны. Они в PDF во вложении: распечатайте или просто покажите на телефоне у входа.' : 'Ваш именной билет на концерт и вечер талантов выписан. Он в PDF во вложении: распечатайте или просто покажите на телефоне у входа.')}</p>
    ${d.hasPdf ? '' : `<p style="margin:10px 0 0;font:400 13px/1.5 ${body};color:${wine}">${nb('PDF не успел приложиться к этому письму, мы пришлём его отдельно.')}</p>`}
  </td></tr>

  <tr><td align="center" style="padding:40px 40px 0">${pic('card-guests.png', 'В зале ждём — Vlad &amp; Zoe, 16.07.27, Академгородок', 520, 170)}</td></tr>
  ${guests}
  ${stage}

  <tr><td align="center" style="padding:44px 40px 0">${pic('card-afisha.png', 'Афиша дня, 16 июля 2027', 520, 120)}</td></tr>
  ${afisha}

  <tr><td align="center" style="padding:30px 40px 0">
    <a href="${site}" style="display:inline-block;padding:16px 34px;background:${wine};border-radius:99px;font:500 11px/1 ${body};letter-spacing:2px;text-transform:uppercase;color:#ffffff;text-decoration:none">Открыть сайт концерта</a>
  </td></tr>

  <tr><td align="center" style="padding:44px 48px 0">
    <p style="margin:0;${label}">организатор вечера</p>
    <p style="margin:6px 0 0;font:400 24px/1.2 ${head};letter-spacing:1px;color:${wine}">Александра</p>
    <p style="margin:8px 0 0;font:400 13px/1.6 ${body};color:${soft}">${nb('С вопросами о дороге, времени и номерах пишите ей')}<br><a href="https://wa.me/79994502695" style="color:${wine}">+7&nbsp;999&nbsp;450-26-95 · WhatsApp</a></p>
  </td></tr>

  <tr><td style="padding:18px 0 0"><img src="${img}sign.jpg${v}" width="600" alt="До встречи в зале!" style="display:block;width:100%;height:auto;border:0;color:${wine};font:24px ${head};text-align:center"></td></tr>
  <tr><td align="center" style="padding:0 40px 32px;${label}">Влад и&nbsp;Зоя</td></tr>
</table>
</td></tr></table>
</body></html>`;
}

if (typeof module !== 'undefined') module.exports = { buildLetterHtml };
