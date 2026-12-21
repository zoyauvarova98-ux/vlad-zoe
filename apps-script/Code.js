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
  SHEET: 'Гости'
};

const HEADERS = ['Когда', 'Гость', '№ билета', 'Почта', 'Кто записал', 'Сцена', 'О номере', 'Письмо'];

// --- приём анкеты ---------------------------------------------------------
function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.website) return json_({ ok: true });                       // бот
    const guests = (d.guests || []).map(s => String(s).trim().slice(0, 80)).filter(Boolean).slice(0, 15);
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
function sheet_() {
  const ss = SpreadsheetApp.getActive();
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
      '\n\nПисьмо гостю: ' + status + '\nТаблица: ' + SpreadsheetApp.getActive().getUrl()
  });
}

// --- для проверки и ручной работы ----------------------------------------------
/** Запустите один раз из редактора: даст разрешения и пришлёт тестовое письмо вам. */
function testSend() {
  const me = Session.getEffectiveUser().getEmail();
  sendTickets_(me, [{ name: 'Анна Иванова', no: '0000' }, { name: 'Пётр Иванов', no: '0001' }], ['Песня'], 'песня под гитару')
    .then(status => Logger.log('Тестовое письмо на ' + me + ': ' + status));
}

/** Меню в таблице: повторно отправить билеты гостям из выделенных строк. */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Концерт')
    .addItem('Отправить билеты повторно (выделенные строки)', 'resendSelected')
    .addToUi();
}

function resendSelected() {
  const sh = sheet_();
  const range = sh.getActiveRange();
  if (!range || range.getRow() < 2) return SpreadsheetApp.getUi().alert('Выделите строки с гостями.');
  const rows = sh.getRange(range.getRow(), 1, range.getNumRows(), HEADERS.length).getValues();
  const byMail = {};
  rows.forEach((r, i) => {
    const mail = r[3]; if (!mail) return;
    (byMail[mail] = byMail[mail] || []).push({ name: r[1], no: String(r[2]).replace(/^'/, ''), row: range.getRow() + i });
  });
  Object.keys(byMail).forEach(mail => sendTickets_(mail, byMail[mail], [], '').then(st => markStatus_(byMail[mail], st + ' (повторно)')));
  SpreadsheetApp.getActive().toast('Отправляем на ' + Object.keys(byMail).length + ' адрес(а). Статус появится в колонке «Письмо».');
}
