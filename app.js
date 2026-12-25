// Музыка по пластинке и отправка анкеты-билета.

(function () {
  let audio = null;
  const el = () => (audio = audio || document.getElementById('music'));
  let setPlaying = null;

  // Пластинка в шапке и большая пластинка в финале
  window.__music = function (wantPlay, set) {
    setPlaying = set;
    if (!el()) return;
    if (!audio.dataset.bound) { audio.dataset.bound = 1; audio.addEventListener('error', () => { if (setPlaying) setPlaying(false); }); }
    if (wantPlay) {
      audio.volume = 0;
      const p = audio.play();
      set(true);
      fadeTo(0.85, 900);
      if (p && p.catch) p.catch(() => set(false));
    } else {
      fadeTo(0, 400, () => audio.pause());
      set(false);
    }
  };

  let fadeTimer = null;
  function fadeTo(target, ms, done) {
    clearInterval(fadeTimer);
    const start = audio.volume, t0 = performance.now();
    fadeTimer = setInterval(() => {
      const k = Math.min(1, (performance.now() - t0) / ms);
      audio.volume = start + (target - start) * k;
      if (k >= 1) { clearInterval(fadeTimer); if (done) done(); }
    }, 30);
  }

  // Если вкладку свернули, музыку ставим на паузу
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && el() && !audio.paused) {
      audio.pause();
      if (setPlaying) setPlaying(false);
    }
  });

  // Анкета → Google Таблица → письмо с билетами
  window.__sendForm = async function (comp, form) {
    const st = comp.state;
    const guests = st.guests.map(s => s.trim()).filter(Boolean).slice(0, 10);
    const mail = (form.querySelector('[name=mail]') || {}).value || '';
    const act = (form.querySelector('[name=act]') || {}).value || '';
    const bot = (form.querySelector('[name=website]') || {}).value || '';
    if (!guests.length) return comp.setState({ formError: 'Впишите, пожалуйста, хотя бы одно имя.' });
    if (!/^\S+@\S+\.\S+$/.test(mail.trim())) return comp.setState({ formError: 'Проверьте адрес почты: на него придут билеты.' });

    const genres = Object.keys(st.genres).filter(k => st.genres[k]);
    const payload = {
      guests,
      mail: mail.trim(),
      genres,
      viewer: st.stage === 3 && !genres.length,
      act: act.trim(),
      website: bot,
      sentAt: new Date().toISOString()
    };

    const url = (window.SITE_CONFIG || {}).formUrl;
    if (!url) {
      comp.setState({ formError: 'Форма ещё не подключена к почте. Скоро заработает!' });
      return;
    }
    comp.setState({ sending: true, formError: '' });
    try {
      // text/plain — чтобы Google Apps Script принял запрос без лишних проверок браузера
      const res = await fetch(url, { method: 'POST', body: JSON.stringify(payload) });
      const data = await res.json().catch(() => ({ ok: res.ok }));
      if (!data.ok) throw new Error(data.error || 'fail');
      comp.setState({ sending: false, sent: true });
    } catch (e) {
      comp.setState({ sending: false, formError: 'Не получилось отправить. Попробуйте ещё раз или напишите Александре.' });
    }
  };
})();
