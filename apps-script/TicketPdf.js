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
      // имя рукописным шрифтом по центру; если длинное — чуть уменьшаем
      let size = L.name.size * MM;
      const maxW = (L.name.maxW - 2) * MM;
      const name = String(t.name || '').trim();
      // у рукописного шрифта широкий пробел: рисуем слова сами, пробел уже (как на сайте)
      const words = name.split(/\s+/).filter(Boolean);
      const gap = s => hj.widthOfTextAtSize(' ', s) * 0.45;
      const widthAt = s => words.reduce((w, wd) => w + hj.widthOfTextAtSize(wd, s), 0) + (words.length - 1) * gap(s);
      while (size > 4 * MM && widthAt(size) > maxW) size *= 0.94;
      let x = L.name.x * MM + (L.name.maxW * MM - widthAt(size)) / 2;   // имя по центру строки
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
