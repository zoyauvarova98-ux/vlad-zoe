/**
 * Письмо гостю с билетами — в стиле сайта: белый фон, тонкие чёрные линии, винный акцент,
 * шрифты сайта (Marcellus/Forum, Wix Madefor Text). Где почта не умеет подгружать шрифты
 * (Gmail), заголовки остаются в аккуратном прописном гротеске, рукописные надписи — картинками.
 *
 * d: { siteUrl, tickets: [{name, no}], genres: [], act: '', hasPdf: bool }
 */
function buildLetterHtml(d) {
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nb = s => s.replace(/(^|[\s(«])([а-яёА-ЯЁ]{1,2})\s/g, '$1$2&nbsp;');
  const site = d.siteUrl.replace(/\/?$/, '/');
  const wine = '#4a0710', ink = '#1f1b1a', soft = '#7b726c', line = '#1f1b1a';
  const head = "Marcellus, Forum, 'Helvetica Neue', Helvetica, Arial, sans-serif";
  const body = "'Wix Madefor Text', Rubik, 'Helvetica Neue', Helvetica, Arial, sans-serif";
  const label = `font:500 11px/1.5 ${body};letter-spacing:2px;text-transform:uppercase;color:${soft}`;
  const h2 = `font:400 26px/1.1 ${head};letter-spacing:3px;text-transform:uppercase;color:${ink}`;
  const first = (d.tickets[0] && d.tickets[0].name || '').trim().split(/\s+/)[0] || '';
  const many = d.tickets.length > 1;

  const rows = d.tickets.map(t => `
      <tr>
        <td style="padding:15px 0;border-bottom:1px solid ${line};font:400 19px/1.25 ${head};letter-spacing:1.5px;text-transform:uppercase;color:${wine}">${esc(t.name)}</td>
        <td align="right" style="padding:15px 0;border-bottom:1px solid ${line};${label};white-space:nowrap">билет №&nbsp;<span style="font:400 17px ${head};letter-spacing:1px;color:${ink}">${esc(t.no)}</span></td>
      </tr>`).join('');

  const stage = d.genres && d.genres.length
    ? `<tr><td style="padding:30px 40px 0">
         <p style="margin:0 0 8px;${label};color:${wine}">Выход на&nbsp;сцену</p>
         <p style="margin:0;padding:14px 0 0;border-top:1px solid ${line};font:400 15px/1.6 ${body};color:${ink}">${nb('Вы записались: ')}${esc(d.genres.join(', ').toLowerCase())}.${d.act ? ' ' + esc(d.act.charAt(0).toUpperCase() + d.act.slice(1)).replace(/\.$/, '') + '.' : ''} ${nb('Номер до 3 минут. Мы напишем вам ближе к премьере, чтобы поставить его в программу.')}</p>
       </td></tr>` : '';

  const afisha = [['~16:00', 'Венчание', 'Храм Всех святых, в земле Российской просиявших. Для самых близких'], ['~17:30', 'Фойе', 'Встречаемся и поднимаем первые бокалы'], ['~18:00', 'Концерт', 'Три отделения музыки и творчества'], ['~20:00', 'Вечер для своих', 'Танцы, разговоры и музыка без спешки']]
    .map(([t, h, s]) => `
      <tr>
        <td valign="top" style="padding:14px 14px 14px 0;width:76px;border-bottom:1px solid #e3ded8;font:400 18px/1.2 ${head};color:${wine}">${t}</td>
        <td valign="top" style="padding:14px 0;border-bottom:1px solid #e3ded8"><span style="font:400 16px/1.2 ${head};letter-spacing:2px;text-transform:uppercase;color:${ink}">${h}</span><br><span style="font:400 14px/1.55 ${body};color:${soft}">${nb(s)}</span></td>
      </tr>`).join('');

  return `<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light">
<title>${many ? 'Ваши билеты' : 'Ваш билет'} на премьеру</title>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Forum&family=Wix+Madefor+Text:wght@400;500&display=swap" rel="stylesheet">
<style>@import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Forum&family=Wix+Madefor+Text:wght@400;500&display=swap');</style>
</head>
<body style="margin:0;padding:0;background:#ffffff">
<div style="display:none;max-height:0;overflow:hidden">${many ? 'Ваши именные билеты' : 'Ваш именной билет'} на концерт Vlad &amp; Zoe — во вложении.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#ffffff"><tr><td align="center" style="padding:12px 0">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff">
  <tr><td><a href="${site}"><img src="${site}assets/mail/${many ? 'header' : 'header-1'}.jpg" width="600" alt="Vlad &amp; Zoe — браво! ${many ? 'Билеты выписаны' : 'Билет выписан'}" style="display:block;width:100%;height:auto;border:0;color:${ink};font:20px ${head}"></a></td></tr>
  <tr><td style="padding:10px 40px 0">
    <p style="margin:0;font:400 24px/1.25 ${head};letter-spacing:1px;color:${ink}">${first ? esc(first) + ', з' : 'З'}дравствуйте!</p>
    <p style="margin:14px 0 0;font:400 16px/1.65 ${body};color:${ink}">${nb(many ? 'Ваши именные билеты на концерт и вечер талантов выписаны. Они в PDF во вложении: распечатайте или просто покажите на телефоне у входа.' : 'Ваш именной билет на концерт и вечер талантов выписан. Он в PDF во вложении: распечатайте или просто покажите на телефоне у входа.')}</p>
    ${d.hasPdf ? '' : `<p style="margin:12px 0 0;font:400 14px/1.5 ${body};color:${wine}">${nb('PDF не успел приложиться к этому письму, мы пришлём его отдельно.')}</p>`}
  </td></tr>
  <tr><td style="padding:32px 40px 0">
    <p style="margin:0 0 8px;${label}">В зале ждём</p>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid ${line}">${rows}</table>
  </td></tr>
  ${stage}
  <tr><td style="padding:40px 40px 0">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-bottom:1px solid ${line}"><tr>
      <td style="padding-bottom:10px;${h2}">Афиша дня</td>
      <td align="right" style="padding-bottom:10px;${label}">16 июля 2027<br>Академгородок</td>
    </tr></table>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0">${afisha}</table>
  </td></tr>
  <tr><td align="center" style="padding:34px 40px 0">
    <a href="${site}" style="display:inline-block;padding:16px 34px;background:${wine};border-radius:99px;font:500 12px/1 ${body};letter-spacing:2px;text-transform:uppercase;color:#ffffff;text-decoration:none">Открыть сайт концерта</a>
  </td></tr>
  <tr><td style="padding:38px 40px 0">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid ${line}"><tr><td style="padding-top:16px">
      <p style="margin:0;${label}">Организатор вечера</p>
      <p style="margin:6px 0 0;font:400 22px/1.2 ${head};letter-spacing:2px;text-transform:uppercase;color:${wine}">Александра</p>
      <p style="margin:8px 0 0;font:400 14px/1.6 ${body};color:${ink}">${nb('С вопросами о дороге, времени и номерах пишите ей:')} <a href="https://wa.me/79994502695" style="color:${wine}">+7&nbsp;999&nbsp;450-26-95 · WhatsApp</a></p>
    </td></tr></table>
  </td></tr>
  <tr><td style="padding:14px 0 0"><img src="${site}assets/mail/sign.jpg" width="600" alt="До встречи в зале!" style="display:block;width:100%;height:auto;border:0;color:${wine};font:24px ${head};text-align:center"></td></tr>
  <tr><td align="center" style="padding:0 40px 30px;${label}">Влад и&nbsp;Зоя · <a href="${site}" style="color:${soft};text-decoration:none">${site.replace(/^https?:\/\//, '').replace(/\/$/, '')}</a></td></tr>
</table>
</td></tr></table>
</body></html>`;
}

if (typeof module !== 'undefined') module.exports = { buildLetterHtml };
