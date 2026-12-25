/**
 * Vlad & Zoe — приём анкет с сайта.
 * Анкета → строка в таблице «Гости» → письмо гостю с PDF-билетами → уведомление вам.
 *
 * Как подключить: см. apps-script/README.md в репозитории.
 */

const CONFIG = {
  SITE_URL: 'https://zoyauvarova98-ux.github.io/vlad-zoe/',
  SENDER_NAME: 'Vlad & Zoe',
  FIRST_TICKET_NO: 716,          // первый номер билета
  NOTIFY: true,                  // присылать вам письмо о каждой новой анкете
  SHEET: 'Гости',
  SHEET_ID: '13dHXouRLFpSqsQgt7CvvZ-sJmlr0BuJuP58BxGp0z0I'   // таблица «Vlad & Zoe — гости»
};

const HEADERS = ['Когда', 'Гость', '№ билета', 'Почта', 'Кто записал', 'Сцена', 'О номере', 'Письмо'];

// --- приём анкеты ---------------------------------------------------------
function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.website) return json_({ ok: true });                       // бот
    const guests = (d.guests || []).map(s => String(s).trim().slice(0, 80)).filter(Boolean).slice(0, 1);
    const mail = String(d.mail || '').trim().slice(0, 120);
    if (!guests.length || !/^\S+@\S+\.\S+$/.test(mail)) return json_({ ok: false, error: 'bad input' });
    const genres = (d.genres || []).map(String).slice(0, 20);
    const act = String(d.act || '').slice(0, 300);

    const tickets = register_(guests, mail, genres, !!d.viewer, act);
    // PDF собирается асинхронно: Apps Script доводит цепочку до конца в этом же запуске
    sendTickets_(mail, tickets, genres, act).then(status => {
      markStatus_(tickets, status);
      if (CONFIG.NOTIFY) notifyOwner_(tickets, mail, genres, act, status);
    });
    return json_({ ok: true, tickets: tickets.map(t => ({ name: t.name, no: t.no })) });
  } catch (err) {
    console.error(err);
    return json_({ ok: false, error: String(err) });
  }
}

function doGet() {
  return ContentService.createTextOutput('Vlad & Zoe: форма работает');
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// --- таблица ---------------------------------------------------------------
function book_() {
  return CONFIG.SHEET_ID ? SpreadsheetApp.openById(CONFIG.SHEET_ID) : SpreadsheetApp.getActive();
}

function sheet_() {
  const ss = book_();
  let sh = ss.getSheetByName(CONFIG.SHEET);
  if (!sh) {
    sh = ss.insertSheet(CONFIG.SHEET);
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold').setBackground('#efe9df');
    sh.setColumnWidths(1, HEADERS.length, 150);
  }
  return sh;
}

function register_(guests, mail, genres, viewer, act) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const props = PropertiesService.getScriptProperties();
    let no = Number(props.getProperty('nextNo') || CONFIG.FIRST_TICKET_NO);
    const sh = sheet_();
    const now = new Date();
    const stage = genres.length ? genres.join(', ') : (viewer ? 'зритель' : '');
    const tickets = guests.map((name, i) => {
      const t = { name, no: String(no++).padStart(4, '0'), row: sh.getLastRow() + 1 + i };
      return t;
    });
    sh.getRange(sh.getLastRow() + 1, 1, tickets.length, HEADERS.length).setValues(
      tickets.map((t, i) => [now, t.name, "'" + t.no, mail, guests[0], i === 0 ? stage : '', i === 0 ? act : '', 'отправляем…']));
    props.setProperty('nextNo', String(no));
    return tickets;
  } finally {
    lock.releaseLock();
  }
}

function markStatus_(tickets, status) {
  const sh = sheet_();
  tickets.forEach(t => sh.getRange(t.row, HEADERS.length).setValue(status));
}

// --- письмо и PDF ------------------------------------------------------------
function sendTickets_(mail, tickets, genres, act) {
  return makePdf_(tickets)
    .then(pdf => ({ pdf, pdfErr: '' }), err => { console.error(err); return { pdf: null, pdfErr: String(err) }; })
    .then(({ pdf, pdfErr }) => mailTickets_(mail, tickets, genres, act, pdf, pdfErr))
    .catch(err => { console.error(err); return 'ошибка: ' + String(err).slice(0, 120); });
}

function mailTickets_(mail, tickets, genres, act, pdf, pdfErr) {
  const html = buildLetterHtml({ siteUrl: CONFIG.SITE_URL, tickets, genres, act, hasPdf: !!pdf });
  const many = tickets.length > 1;
  MailApp.sendEmail({
    to: mail,
    name: CONFIG.SENDER_NAME,
    subject: many ? 'Ваши билеты на премьеру · Vlad & Zoe' : 'Ваш билет на премьеру · Vlad & Zoe',
    htmlBody: html,
    body: 'Ваши билеты на концерт Vlad & Zoe 16 июля 2027 — во вложении. Сайт: ' + CONFIG.SITE_URL,
    attachments: pdf ? [pdf] : []
  });
  return pdf ? 'отправлено' : 'отправлено без PDF: ' + pdfErr.slice(0, 120);
}

function makePdf_(tickets) {
  return Promise.resolve().then(() => buildTicketsPdf(tickets, resources_())).then(out => {
    const bytes = Array.from(out, b => (b > 127 ? b - 256 : b));
    return Utilities.newBlob(bytes, 'application/pdf', tickets.length > 1 ? 'Билеты Vlad & Zoe.pdf' : 'Билет Vlad & Zoe.pdf');
  });
}

// Библиотеки и картинки берём с сайта, чтобы дизайн билета менялся в одном месте.
let RES_ = null;
function resources_() {
  if (RES_) return RES_;
  const base = CONFIG.SITE_URL + 'assets/';
  const urls = {
    pdflib: base + 'pdf-lib.min.js', fontkit: base + 'fontkit.min.js', layout: base + 'ticket/layout.json',
    p1: base + 'ticket/page1.jpg', p2: base + 'ticket/page2.jpg', p3: base + 'ticket/page3.jpg',
    hj: base + 'hj.otf', marcellus: base + 'ticket/marcellus.ttf'
  };
  const keys = Object.keys(urls);
  const resp = UrlFetchApp.fetchAll(keys.map(k => ({ url: urls[k], muteHttpExceptions: true })));
  const r = {};
  keys.forEach((k, i) => {
    if (resp[i].getResponseCode() !== 200) throw new Error('не загрузился ' + urls[k]);
    r[k] = resp[i];
  });
  loadLibs_(r.pdflib.getContentText(), r.fontkit.getContentText());
  const u8 = x => new Uint8Array(x.getContent());
  RES_ = {
    PDFLib: globalThis.PDFLib, fontkit: globalThis.fontkit,
    layout: JSON.parse(r.layout.getContentText()),
    pages: { 1: u8(r.p1), 2: u8(r.p2), 3: u8(r.p3) },
    hj: u8(r.hj), marcellus: u8(r.marcellus)
  };
  return RES_;
}

function loadLibs_(pdflibSrc, fontkitSrc) {
  if (globalThis.PDFLib && globalThis.fontkit) return;
  globalThis.setTimeout = globalThis.setTimeout || function (f) { f(); return 0; };
  globalThis.clearTimeout = globalThis.clearTimeout || function () {};
  globalThis.window = globalThis.window || globalThis;
  globalThis.self = globalThis.self || globalThis;
  (0, eval)(pdflibSrc);
  (0, eval)(fontkitSrc);
}

// --- уведомление вам -----------------------------------------------------------
function notifyOwner_(tickets, mail, genres, act, status) {
  const me = Session.getEffectiveUser().getEmail();
  if (!me) return;
  const names = tickets.map(t => t.name + ' (№ ' + t.no + ')').join('\n');
  MailApp.sendEmail({
    to: me,
    name: 'Сайт Vlad & Zoe',
    subject: 'Новый гость: ' + tickets.map(t => t.name).join(', '),
    body: 'Анкета с сайта.\n\nГости:\n' + names + '\n\nПочта: ' + mail +
      (genres.length ? '\nСцена: ' + genres.join(', ') : '') + (act ? '\nО номере: ' + act : '') +
      '\n\nПисьмо гостю: ' + status + '\nТаблица: ' + book_().getUrl()
  });
}

// --- для проверки и ручной работы ----------------------------------------------
/** Запустите один раз из редактора: даст разрешения и пришлёт тестовое письмо вам. */
function testSend() {
  const me = Session.getEffectiveUser().getEmail();
  sendTickets_(me, [{ name: 'Анна Иванова', no: '0000' }], ['Песня'], 'песня под гитару')
    .then(status => Logger.log('Тестовое письмо на ' + me + ': ' + status));
}

/** Повторно отправить билет: впишите номера строк из таблицы и нажмите «Выполнить». */
function resendRows() {
  const ROWS = [2];   // например [5, 7]
  const sh = sheet_();
  ROWS.forEach(row => {
    const r = sh.getRange(row, 1, 1, HEADERS.length).getValues()[0];
    if (!r[3]) return;
    const t = [{ name: r[1], no: String(r[2]).replace(/^'/, ''), row }];
    sendTickets_(r[3], t, [], '').then(st => markStatus_(t, st + ' (повторно)'));
  });
}


// ===== Письмо =====
/**
 * Письмо гостю с билетами. Таблицы и встроенные стили — так письмо одинаково выглядит
 * в Gmail, Яндекс Почте, Mail.ru и на телефоне.
 *
 * d: { siteUrl, tickets: [{name, no}], genres: [], viewer: bool, act: '', hasPdf: bool }
 */
function buildLetterHtml(d) {
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const nb = s => s.replace(/(^|[\s(«])([а-яёА-ЯЁ]{1,2})\s/g, '$1$2&nbsp;');
  const site = d.siteUrl.replace(/\/?$/, '/');
  const wine = '#4a0710', ink = '#1f1b1a', soft = '#7b726c', paper = '#efe9df', card = '#fdfcfa';
  const serif = "Forum, Georgia, 'Times New Roman', serif";
  const sans = "Rubik, 'Helvetica Neue', Arial, sans-serif";
  const label = `font:500 11px/1.5 ${sans};letter-spacing:2px;text-transform:uppercase;color:${soft}`;
  const first = (d.tickets[0] && d.tickets[0].name || '').trim().split(/\s+/)[0] || '';
  const many = d.tickets.length > 1;

  const rows = d.tickets.map(t => `
      <tr>
        <td style="padding:14px 0;border-bottom:1px dotted #b9afa6;font:italic 22px/1.2 ${serif};color:${wine}">${esc(t.name)}</td>
        <td align="right" style="padding:14px 0;border-bottom:1px dotted #b9afa6;${label};white-space:nowrap">билет №&nbsp;<span style="font:17px ${serif};letter-spacing:1px;color:${ink}">${esc(t.no)}</span></td>
      </tr>`).join('');

  const stage = d.genres && d.genres.length
    ? `<tr><td style="padding:26px 40px 0">
         <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${paper}"><tr><td style="padding:18px 22px">
           <p style="margin:0;${label};color:${wine}">Выход на&nbsp;сцену</p>
           <p style="margin:8px 0 0;font:300 15px/1.55 ${sans};color:${ink}">${nb('Вы записались: ')}${esc(d.genres.join(', ').toLowerCase())}.${d.act ? ' ' + esc(d.act.charAt(0).toUpperCase() + d.act.slice(1)).replace(/\.$/, '') + '.' : ''} ${nb('Номер до 3 минут. Мы напишем вам ближе к премьере, чтобы поставить его в программу.')}</p>
         </td></tr></table>
       </td></tr>` : '';

  const afisha = [['~16:00', 'Венчание', 'Храм Всех святых, в земле Российской просиявших. Для самых близких'], ['~17:30', 'Фойе', 'Встречаемся и поднимаем первые бокалы'], ['~18:00', 'Концерт', 'Три отделения музыки и творчества'], ['~20:00', 'Вечер для своих', 'Танцы, разговоры и музыка без спешки']]
    .map(([t, h, s]) => `
      <tr>
        <td valign="top" style="padding:10px 16px 10px 0;width:74px;font:22px/1 ${serif};color:${wine}">${t}</td>
        <td valign="top" style="padding:10px 0;border-bottom:1px solid #e4ddd3"><span style="font:17px/1.2 ${serif};letter-spacing:1px;text-transform:uppercase;color:${ink}">${h}</span><br><span style="font:300 14px/1.5 ${sans};color:${soft}">${nb(s)}</span></td>
      </tr>`).join('');

  return `<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>Ваши билеты на премьеру</title></head>
<body style="margin:0;padding:0;background:${paper}">
<div style="display:none;max-height:0;overflow:hidden">${many ? 'Билеты' : 'Билет'} на концерт Vlad &amp; Zoe 16 июля 2027 — во вложении.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${paper}"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:${card}">
  <tr><td><a href="${site}"><img src="${site}assets/mail/header.jpg" width="600" alt="Vlad &amp; Zoe — Браво! Ваши билеты на премьеру выписаны" style="display:block;width:100%;height:auto;border:0;background:#3a050c;color:#fdfcfa;font:20px ${serif}"></a></td></tr>
  <tr><td style="padding:38px 40px 0">
    <p style="margin:0;font:26px/1.25 ${serif};color:${ink}">${first ? esc(first) + ', з' : 'З'}дравствуйте!</p>
    <p style="margin:14px 0 0;font:300 16px/1.6 ${sans};color:${ink}">${nb(many ? 'Ваши именные билеты на концерт и вечер талантов выписаны. Они в PDF во вложении: распечатайте или просто покажите на телефоне у входа.' : 'Ваш именной билет на концерт и вечер талантов выписан. Он в PDF во вложении: распечатайте или просто покажите на телефоне у входа.')}</p>
    ${d.hasPdf ? '' : `<p style="margin:12px 0 0;font:300 14px/1.5 ${sans};color:${wine}">${nb('PDF не успел приложиться к этому письму, мы пришлём его отдельно.')}</p>`}
  </td></tr>
  <tr><td style="padding:26px 40px 0">
    <p style="margin:0 0 4px;${label}">${many ? 'В зале ждём' : 'В зале ждём'}</p>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid ${ink}">${rows}</table>
  </td></tr>
  ${stage}
  <tr><td style="padding:36px 40px 0">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
      <td style="font:32px/1 ${serif};letter-spacing:3px;text-transform:uppercase;color:${ink}">Афиша дня</td>
      <td align="right" style="${label}">16 июля 2027<br>Академгородок</td>
    </tr></table>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:12px;border-top:1px solid ${ink}">${afisha}</table>
  </td></tr>
  <tr><td align="center" style="padding:32px 40px 0">
    <a href="${site}" style="display:inline-block;padding:16px 34px;background:${wine};border-radius:99px;font:500 12px/1 ${sans};letter-spacing:2px;text-transform:uppercase;color:#fdfcfa;text-decoration:none">Открыть сайт концерта</a>
  </td></tr>
  <tr><td style="padding:34px 40px 0">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid ${ink}"><tr><td style="padding-top:16px">
      <p style="margin:0;${label}">Организатор вечера</p>
      <p style="margin:6px 0 0;font:24px/1.2 ${serif};color:${wine}">Александра</p>
      <p style="margin:6px 0 0;font:300 14px/1.55 ${sans};color:${ink}">${nb('С вопросами о дороге, времени и номерах пишите ей:')} <a href="https://wa.me/79994502695" style="color:${wine}">+7&nbsp;999&nbsp;450-26-95 · WhatsApp</a></p>
    </td></tr></table>
  </td></tr>
  <tr><td style="padding:18px 0 0"><img src="${site}assets/mail/sign.jpg" width="600" alt="До встречи в зале!" style="display:block;width:100%;height:auto;border:0;color:${wine};font:italic 24px ${serif};text-align:center"></td></tr>
  <tr><td align="center" style="padding:0 40px 30px;font:300 12px/1.6 ${sans};color:${soft}">Влад и&nbsp;Зоя · <a href="${site}" style="color:${soft}">${site.replace(/^https?:\/\//, '')}</a></td></tr>
</table>
</td></tr></table>
</body></html>`;
}

if (typeof module !== 'undefined') module.exports = { buildLetterHtml };


// ===== PDF-билет =====
/**
 * Собирает PDF с именными билетами: фон страницы (готовый рисунок билетов) + имена и номера.
 * Работает и в Google Apps Script, и в Node (для проверки).
 *
 * tickets: [{ name: 'Анна Иванова', no: '0716' }, ...]
 * res: { PDFLib, fontkit, pages: {1: bytes, 2: bytes, 3: bytes}, layout, hj: bytes, marcellus: bytes }
 */
async function buildTicketsPdf(tickets, res) {
  const { PDFDocument, rgb } = res.PDFLib;
  const doc = await PDFDocument.create();
  doc.registerFontkit(res.fontkit);
  doc.setTitle('Vlad & Zoe — билеты на премьеру');
  doc.setAuthor('Vlad & Zoe');
  const hj = await doc.embedFont(res.hj, { subset: false });
  const marcellus = await doc.embedFont(res.marcellus, { subset: false });
  const MM = 72 / 25.4, H = 297 * MM;
  const wine = rgb(0x4a / 255, 0x07 / 255, 0x10 / 255);
  const ink = rgb(0x1f / 255, 0x1b / 255, 0x1a / 255);

  // по 3 билета на лист, последний лист — сколько осталось
  for (let i = 0; i < tickets.length; i += 3) {
    const chunk = tickets.slice(i, i + 3);
    const n = chunk.length;
    const page = doc.addPage([210 * MM, H]);
    const bg = await doc.embedJpg(res.pages[n]);
    page.drawImage(bg, { x: 0, y: 0, width: 210 * MM, height: H });
    chunk.forEach((t, k) => {
      const L = res.layout[n][k];
      // имя рукописным шрифтом; если длинное — чуть уменьшаем
      let size = L.name.size * MM;
      const maxW = (L.name.maxW - 2) * MM;
      const name = String(t.name || '').trim();
      // у рукописного шрифта широкий пробел: рисуем слова сами, пробел уже (как на сайте)
      const words = name.split(/\s+/).filter(Boolean);
      const gap = s => hj.widthOfTextAtSize(' ', s) * 0.45;
      const widthAt = s => words.reduce((w, wd) => w + hj.widthOfTextAtSize(wd, s), 0) + (words.length - 1) * gap(s);
      while (size > 4 * MM && widthAt(size) > maxW) size *= 0.94;
      let x = L.name.x * MM;
      words.forEach(wd => {
        page.drawText(wd, { x, y: H - L.name.baseline * MM, size, font: hj, color: wine });
        x += hj.widthOfTextAtSize(wd, size) + gap(size);
      });
      const no = String(t.no);
      const ns = L.num.size * MM;
      page.drawText(no, { x: L.num.cx * MM - marcellus.widthOfTextAtSize(no, ns) / 2, y: H - L.num.baseline * MM, size: ns, font: marcellus, color: ink });
    });
  }
  return await doc.save();
}

if (typeof module !== 'undefined') module.exports = { buildTicketsPdf };
