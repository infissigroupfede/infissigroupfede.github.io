/* INFISSI GROUP: script comune a tutte le pagine, IT e EN.
   Dopo una modifica aumentare ?v= nelle pagine: python3 _sorgenti/versione.py */
const COOKIE_BANNER_ENABLED = true;
const FORM_ENDPOINT = "/api/preventivo.php";

(() => {
  "use strict";

  /* Testi scritti dallo script, nella lingua della pagina (<html lang>) */
  const EN = document.documentElement.lang.toLowerCase().startsWith("en");
  const T = EN ? {
    back: "Back", close: "Close", quote: "Request a quote", visit: "Book an appointment",
    required: "Please fill in this field.", summary: "Summary", send: "Send request", sending: "Sending",
    toSummary: "Back to summary", next: "Continue", yes: "Yes", edit: "Edit",
    step: (n, tot) => `Step ${n} of ${tot}`,
    range: (min, max) => `Enter a whole number from ${min} to ${max}.`,
    tooBig: (mb) => `The file is larger than ${mb}\u00A0MB. Reduce its size or send it by email after your request.`,
    sent: "Message sent", sentText: "Thank you: we will get back to you within one working day.",
    sentJob: "Application sent", sentJobText: "Thank you: we will contact you if your profile matches what we are looking for.",
    failed: "Your message was not sent. Please try again in a moment or call us on +39 051 781570.",
  } : {
    back: "Indietro", close: "Chiudi", quote: "Richiedi preventivo", visit: "Fissa un appuntamento",
    required: "Compila questo campo.", summary: "Riepilogo", send: "Invia richiesta", sending: "Invio in corso",
    toSummary: "Torna al riepilogo", next: "Continua", yes: "Sì", edit: "Modifica",
    step: (n, tot) => `Passo ${n} di ${tot}`,
    range: (min, max) => `Inserisci un numero intero da ${min} a ${max}.`,
    tooBig: (mb) => `Il file supera i ${mb}\u00A0MB. Riduci le dimensioni oppure invialo per email dopo la richiesta.`,
    sent: "Messaggio inviato", sentText: "Grazie: ti rispondiamo entro un giorno lavorativo.",
    sentJob: "Candidatura inviata", sentJobText: "Grazie: ti ricontattiamo se il tuo profilo è in linea con le nostre ricerche.",
    failed: "Il messaggio non è stato inviato. Riprova tra qualche istante o chiamaci allo 051\u00A0781570.",
  };

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
  const root = document.documentElement;
  const desktop = matchMedia("(min-width: 1200px)");
  const icon = (name, cls = "") => `<svg class="icon ${cls}" aria-hidden="true"><use href="#i-${name}"/></svg>`;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  root.classList.add("js");

  const header = $("#header");
  const heroEl = $(".hero") || $(".page-head");
  const overlayFrame = header.classList.contains("header--overlay") ? $(".hero__frame") : null;
  const desktopMq = window.matchMedia("(min-width: 1200px)");
  let heroEnd = 0;
  let lastY = window.scrollY;
  let ticking = false;

  function measureHero() {
    heroEnd = heroEl ? heroEl.getBoundingClientRect().bottom + window.scrollY - header.offsetHeight : 0;
  }

  function updateHeader() {
    const y = Math.max(0, window.scrollY);
    header.classList.toggle("is-compact", y > 24);
    if (overlayFrame) header.classList.toggle("is-solid", overlayFrame.getBoundingClientRect().bottom <= header.offsetHeight);
    if (Math.abs(y - lastY) > 6) {
      const locked = root.classList.contains("menu-open") || $(".nav__item.is-open");
      const down = !!overlayFrame && y > lastY && y > 320 && !locked;
      header.classList.toggle("is-hidden", desktopMq.matches ? down && y < heroEnd : down);
      lastY = y;
    }
    ticking = false;
  }
  window.addEventListener("scroll", () => {
    if (!ticking) { ticking = true; requestAnimationFrame(updateHeader); }
  }, { passive: true });
  window.addEventListener("resize", measureHero, { passive: true });
  window.addEventListener("load", measureHero);
  desktopMq.addEventListener("change", () => { measureHero(); header.classList.remove("is-hidden"); });
  measureHero();
  header.addEventListener("focusin", () => header.classList.remove("is-hidden"));
  updateHeader();

  const nav = $("#site-nav");
  const toggle = $(".menu-toggle");
  const items = [];
  let current = null;
  let byHover = false;
  let hoverTimer = 0;

  $$(".nav__link[data-panel]", nav).forEach((link) => {
    const panel = document.getElementById(link.dataset.panel);
    const label = link.textContent.trim();
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "nav__link";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", panel.id);
    btn.innerHTML = `<span>${label}</span>${icon("chevron-right", "nav__chev")}`;
    link.replaceWith(btn);
    panel.insertAdjacentHTML("afterbegin",
      `<div class="nav__level-head"><button type="button" class="nav__back">${icon("chevron-left")}${T.back}</button><p class="nav__level-title">${label}</p></div>`);
    items.push({ li: btn.parentElement, btn, panel });
  });

  function openItem(item, hover = false) {
    if (current && current !== item) closeItem(current);
    current = item;
    byHover = hover;
    item.li.classList.add("is-open");
    item.btn.setAttribute("aria-expanded", "true");
    if (!desktop.matches) {
      nav.classList.add("has-level");
      item.panel.scrollTop = 0;
      $(".nav__back", item.panel).focus();
    }
  }
  function closeItem(item, focusButton = false) {
    item.li.classList.remove("is-open");
    item.btn.setAttribute("aria-expanded", "false");
    nav.classList.remove("has-level");
    if (current === item) current = null;
    if (focusButton) item.btn.focus();
  }

  items.forEach((item) => {
    item.btn.addEventListener("click", () => {
      if (current === item && !(byHover && desktop.matches)) closeItem(item);
      else openItem(item);
    });
    $(".nav__back", item.panel).addEventListener("click", () => closeItem(item, true));
    item.li.addEventListener("pointerenter", (e) => {
      if (e.pointerType !== "mouse" || !desktop.matches) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(() => { if (current !== item) openItem(item, true); }, 120);
    });
    item.li.addEventListener("pointerleave", (e) => {
      if (e.pointerType !== "mouse" || !desktop.matches) return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(() => { if (current === item && byHover) closeItem(item); }, 300);
    });
    item.li.addEventListener("focusout", (e) => {
      if (!desktop.matches || current !== item || item.li.contains(e.relatedTarget)) return;
      if (!e.relatedTarget && item.li.matches(":hover")) return;
      closeItem(item);
    });
  });

  document.addEventListener("pointerdown", (e) => {
    if (current && desktop.matches && !current.li.contains(e.target)) closeItem(current);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (root.classList.contains("menu-open")) closeMenu();
    else if (current) closeItem(current, true);
  });

  nav.insertAdjacentHTML("afterbegin",
    `<div class="nav__top"><span class="logo" aria-hidden="true"><svg class="logo__svg" width="112" height="40"><use href="#logo"/></svg></span><button type="button" class="nav__close"><span class="burger" aria-hidden="true"><span></span><span></span><span></span></span><span>${T.close}</span></button></div>`);
  const closeBtn = $(".nav__close", nav);
  const outside = () => [$(".skip-link"), $(".header__tools"), $(".header__bar > .logo"), $(".header__cta"), toggle, $("#main"), $(".footer"), $(".cookie-fab")];

  function openMenu() {
    root.classList.add("menu-open");
    nav.classList.add("is-open");
    toggle.setAttribute("aria-expanded", "true");
    outside().forEach((el) => { if (el) el.inert = true; });
    closeBtn.focus();
  }
  function closeMenu(restoreFocus = true) {
    if (current) closeItem(current);
    root.classList.remove("menu-open");
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
    outside().forEach((el) => { if (el) el.inert = false; });
    if (restoreFocus) toggle.focus();
  }
  toggle.hidden = false;
  toggle.addEventListener("click", openMenu);
  closeBtn.addEventListener("click", () => closeMenu());
  nav.addEventListener("keydown", (e) => {
    if (e.key !== "Tab" || !nav.classList.contains("is-open")) return;
    const list = $$("a[href], button:not([disabled])", nav)
      .filter((el) => el.getClientRects().length && getComputedStyle(el).visibility !== "hidden");
    const first = list[0];
    const last = list[list.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  nav.addEventListener("click", (e) => {
    if (root.classList.contains("menu-open") && e.target.closest('a[href^="#"]')) closeMenu(false);
  });
  desktop.addEventListener("change", () => {
    if (root.classList.contains("menu-open")) closeMenu(false);
    if (current) closeItem(current);
  });

  const dlg = $("#qd");
  const form = $("#qd-form");
  if (dlg && form && typeof dlg.showModal === "function") {
    const KEY = "ig-preventivo";
    const TITLES = { quote: T.quote, visit: T.visit };
    const title = $("#qd-title");
    const count = $("#qd-count");
    const progress = $(".qd__progress", dlg);
    const fill = $(".qd__bar-fill", dlg);
    const summary = $("#qd-summary");
    const alertBox = $("#qd-alert");
    const btnBack = $("[data-back]", dlg);
    const btnNext = $("[data-next]", dlg);
    const allSteps = $$(".qd__step", form);
    const fieldsOf = (el) => $$("input, select, textarea", el);
    const inMode = (el, m) => el.dataset.mode.split(" ").includes(m);
    const isSummary = (s) => s.hasAttribute("data-summary");
    const isDone = (s) => s.hasAttribute("data-done");
    const textOf = (el) => (el ? el.textContent.replace(/\s+/g, " ").trim() : "");
    let mode = "quote";
    let idx = 0;
    let editing = false;
    let opener = null;
    let restored = false;
    const steps = () => allSteps.filter((s) => inMode(s, mode));

    function save() {
      const data = {};
      fieldsOf(form).forEach((el) => {
        if (!el.name || el.type === "file" || el.name === "website") return;
        if (el.type === "checkbox" || el.type === "radio") {
          if (el.checked) (data[el.name] = data[el.name] || []).push(el.value);
        } else if (el.value) data[el.name] = el.value;
      });
      try { sessionStorage.setItem(KEY, JSON.stringify({ mode, idx, data })); } catch (err) {  }
    }
    function load() {
      let saved = null;
      try { saved = JSON.parse(sessionStorage.getItem(KEY)); } catch (err) {  }
      if (!saved || !saved.data) return null;
      fieldsOf(form).forEach((el) => {
        const v = saved.data[el.name];
        if (v == null || el.type === "file") return;
        if (el.type === "checkbox" || el.type === "radio") el.checked = v.includes(el.value);
        else el.value = v;
      });
      return saved;
    }

    function toggleBlock(block, on) {
      block.hidden = !on;
      fieldsOf(block).forEach((el) => { el.disabled = !on; });
    }
    function applyConditions() {
      const cats = $$('[name="categorie[]"]:checked', form).map((el) => el.value);
      const profile = ($('[name="profilo"]:checked', form) || {}).value;
      const active = (b) => inMode(b.closest(".qd__step"), mode);
      $$("[data-if-cat]", form).forEach((b) => toggleBlock(b, active(b) && b.dataset.ifCat.split(" ").some((c) => cats.includes(c))));
      $$("[data-if-profile]", form).forEach((b) => toggleBlock(b, active(b) && b.dataset.ifProfile.split(" ").includes(profile)));
    }
    function setMode(m) {
      mode = m;
      allSteps.forEach((s) => fieldsOf(s).forEach((el) => { el.disabled = !inMode(s, m); }));
      $$("[data-only]", form).forEach((b) => toggleBlock(b, b.dataset.only === m));
      applyConditions();
      title.textContent = TITLES[m];
      $$("[data-mode-text]", form).forEach((el) => { el.hidden = el.dataset.modeText !== m; });
    }

    function setError(el, box, msg) {
      const id = `${el.id}-err`;
      let err = document.getElementById(id);
      const ids = (el.getAttribute("aria-describedby") || "").split(" ").filter((x) => x && x !== id);
      if (msg) {
        if (!err) {
          err = document.createElement("p");
          err.className = "field__error";
          err.id = id;
          box.append(err);
        }
        err.innerHTML = `${icon("alert")}<span>${msg}</span>`;
        el.setAttribute("aria-invalid", "true");
        ids.push(id);
      } else {
        if (err) err.remove();
        el.removeAttribute("aria-invalid");
      }
      if (ids.length) el.setAttribute("aria-describedby", ids.join(" "));
      else el.removeAttribute("aria-describedby");
    }
    function check(el) {
      const v = el.value.trim();
      if (el.type === "checkbox") return el.required && !el.checked ? el.dataset.error : "";
      if (el.type === "file") {
        const f = el.files && el.files[0];
        if (!f) return "";
        const ext = f.name.split(".").pop().toLowerCase();
        if (el.dataset.types && !el.dataset.types.split(" ").includes(ext)) return el.dataset.typeError;
        if (f.size > el.dataset.maxMb * 1048576) return T.tooBig(el.dataset.maxMb);
        return "";
      }
      if (!v) return el.required ? el.dataset.error || T.required : "";
      if (el.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return el.dataset.error;
      if (el.type === "tel" && (!/^[0-9 +().\/-]+$/.test(v) || v.replace(/\D/g, "").length < 6)) return el.dataset.error;
      if (el.type === "number" && (!Number.isInteger(+v) || +v < +el.min || +v > +el.max)) return T.range(el.min, el.max);
      if (el.type === "date" && el.min && v < el.min) return el.dataset.error;
      return "";
    }
    function validate(step) {
      let first = null;
      const mark = (el, box, msg) => { setError(el, box, msg); if (msg && !first) first = el; };
      $$("fieldset[data-required]", step).forEach((fs) => {
        mark(fs, fs, $$("input:checked", fs).length ? "" : fs.dataset.error);
      });
      fieldsOf(step).forEach((el) => {
        if (el.disabled || el.name === "website" || el.type === "radio" || (el.type === "checkbox" && !el.required)) return;
        mark(el, el.closest(".field, .check-field"), check(el));
      });
      if (first) (first.matches("fieldset") ? $("input", first) : first).focus();
      return !first;
    }

    function show(i, focus = true) {
      const list = steps();
      idx = Math.max(0, Math.min(i, list.length - 1));
      const step = list[idx];
      const numbered = list.filter((s) => !isSummary(s) && !isDone(s)).length;
      allSteps.forEach((s) => { s.hidden = s !== step; });
      progress.hidden = isDone(step);
      count.textContent = isSummary(step) ? T.summary : T.step(idx + 1, numbered);
      fill.style.width = `${isSummary(step) ? 100 : ((idx + 1) / numbered) * 100}%`;
      btnBack.hidden = idx === 0 || isDone(step);
      btnNext.textContent = isDone(step) ? T.close : isSummary(step) ? T.send : editing ? T.toSummary : T.next;
      alertBox.textContent = "";
      if (isSummary(step)) buildSummary(list);
      if (!isDone(step)) save();
      if (focus) $(".qd__step-title", step).focus();
    }
    function buildSummary(list) {
      summary.innerHTML = list.filter((s) => !isSummary(s) && !isDone(s)).map((s, i) => {
        const rows = [];
        $$(".field-group, .field, .check-field", s).forEach((box) => {
          if (box.classList.contains("field-group")) {
            const vals = $$("input:checked:enabled", box).map((el) => textOf($(".tile__title", el.closest("label"))));
            if (vals.length) rows.push([box.dataset.sum, vals.join(", ")]);
            return;
          }
          const el = $("input, select, textarea", box);
          if (!el || el.disabled) return;
          if (el.type === "checkbox") { rows.push([el.dataset.sum, el.checked ? T.yes : "No"]); return; }
          let v = el.value.trim();
          if (el.type === "file") v = el.files[0] ? el.files[0].name : "";
          if (el.tagName === "SELECT") v = textOf(el.selectedOptions[0]);
          if (el.type === "date" && v) v = v.split("-").reverse().join("/");
          if (v) rows.push([textOf($("label", box)), v]);
        });
        const label = s.dataset.label;
        return `<div class="qd__sum"><div class="qd__sum-head"><h4>${label}</h4><button type="button" class="link" data-goto="${i}">${T.edit}<span class="sr-only"> ${label.toLowerCase()}</span></button></div><dl>${rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl></div>`;
      }).join("");
    }
    summary.addEventListener("click", (e) => {
      const b = e.target.closest("[data-goto]");
      if (b) { editing = true; show(+b.dataset.goto); }
    });

    async function send() {
      const fd = new FormData(form);
      fd.append("modalita", mode);
      fd.append("lingua", EN ? "en" : "it");
      fd.append("pagina", location.pathname);
      btnNext.disabled = true;
      btnNext.textContent = T.sending;
      alertBox.textContent = "";
      try {
        if (!fd.get("website")) {
          const res = await fetch(FORM_ENDPOINT, { method: "POST", body: fd, headers: { Accept: "application/json" } });
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
        }
        try { sessionStorage.removeItem(KEY); } catch (err) {  }
        form.reset();
        setMode(mode);
        show(steps().findIndex(isDone));
      } catch (err) {
        alertBox.replaceChildren($("#qd-error").content.cloneNode(true));
        btnNext.textContent = T.send;
      } finally {
        btnNext.disabled = false;
      }
    }

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const list = steps();
      const step = list[idx];
      if (isDone(step)) { dlg.close(); return; }
      if (isSummary(step)) { send(); return; }
      if (!validate(step)) return;
      if (editing) { editing = false; show(list.findIndex(isSummary)); return; }
      show(idx + 1);
    });
    btnBack.addEventListener("click", () => { editing = false; show(idx - 1); });
    form.addEventListener("change", (e) => {
      const el = e.target;
      if (el.name === "categorie[]" || el.name === "profilo") applyConditions();
      const fs = el.closest("fieldset[aria-invalid]");
      if (fs && $$("input:checked", fs).length) setError(fs, fs, "");
      if (el.type === "file") setError(el, el.closest(".field"), check(el));
      else if (el.hasAttribute("aria-invalid") && !check(el)) setError(el, el.closest(".field, .check-field"), "");
      save();
    });
    form.addEventListener("input", (e) => {
      const el = e.target;
      if (el.hasAttribute("aria-invalid") && el.type !== "file" && !check(el)) setError(el, el.closest(".field, .check-field"), "");
      save();
    });

    function open(m, opts = {}) {
      opener = opts.opener || document.activeElement;
      if (root.classList.contains("menu-open")) { closeMenu(false); opener = toggle; }
      if (!restored) {
        restored = true;
        const saved = load();
        if (saved && TITLES[saved.mode]) { mode = saved.mode; idx = saved.idx; }
      }
      const resume = mode === m ? idx : 0;
      setMode(m);
      if (opts.category) {
        const cats = $$('[name="categorie[]"]', form);
        const match = cats.find((c) => c.value === opts.category);
        if (match && !cats.some((c) => c.checked)) match.checked = true;
        applyConditions();
      }
      if (opts.sede) {
        const s = $(`[name="visita_sede"][value="${opts.sede}"]`, form);
        if (s) s.checked = true;
      }
      editing = false;
      dlg.showModal();
      show(resume, false);
      title.focus();
    }
    $("[data-close]", dlg).addEventListener("click", () => dlg.close());
    dlg.addEventListener("close", () => {
      if (isDone(steps()[idx])) idx = 0;
      if (opener && opener.isConnected) opener.focus();
    });

    $$("[data-quote], [data-visit]").forEach((el) => {
      el.setAttribute("aria-haspopup", "dialog");
      if (el.tagName === "A") {
        el.setAttribute("role", "button");
        el.addEventListener("keydown", (e) => {
          if (e.key === " ") { e.preventDefault(); el.click(); }
        });
      }
      el.addEventListener("click", (e) => {
        e.preventDefault();
        if (el.dataset.visit) open("visit", { sede: el.dataset.visit, opener: el });
        else open("quote", { category: el.dataset.category, opener: el });
      });
    });

    const pad = (n) => String(n).padStart(2, "0");
    const tomorrow = new Date(Date.now() + 864e5);
    $("#qd-day").min = `${tomorrow.getFullYear()}-${pad(tomorrow.getMonth() + 1)}-${pad(tomorrow.getDate())}`;
    setMode("quote");
  }

  const GTM_ID = "GTM-NS6XF7HK";
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied", wait_for_update: 500 });
  let gtmLoaded = false;
  document.addEventListener("ig:consent", (e) => {
    const ok = Boolean(e.detail && e.detail.statistiche);
    gtag("consent", "update", { analytics_storage: ok ? "granted" : "denied" });
    if (!ok || gtmLoaded) return;
    gtmLoaded = true;
    window.dataLayer.push({ "gtm.start": Date.now(), event: "gtm.js" });
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtm.js?id=" + GTM_ID;
    document.head.appendChild(s);
  });

  const banner = $("#cookie");
  if (banner && COOKIE_BANNER_ENABLED) {
    const KEY = "ig-consenso-cookie";
    const MAX_AGE = 180 * 864e5;
    const prefs = $("#cookie-prefs");
    const boxes = $$("input[type=checkbox]", banner);
    const read = () => {
      try {
        const v = JSON.parse(localStorage.getItem(KEY));
        return v && Date.now() - v.data < MAX_AGE ? v : null;
      } catch (err) { return null; }
    };
    const notify = (choice) => document.dispatchEvent(new CustomEvent("ig:consent", { detail: choice }));
    function decide(all) {
      const choice = { data: Date.now() };
      boxes.forEach((b) => { choice[b.name] = all === undefined ? b.checked : all; });
      try { localStorage.setItem(KEY, JSON.stringify(choice)); } catch (err) {  }
      banner.hidden = true;
      notify(choice);
    }
    function openBanner() {
      const saved = read();
      boxes.forEach((b) => { b.checked = Boolean(saved && saved[b.name]); });
      banner.hidden = false;
      $("#cookie-title").focus();
    }
    banner.addEventListener("click", (e) => {
      const b = e.target.closest("[data-cookie]");
      if (!b) return;
      const act = b.dataset.cookie;
      if (act === "accept") decide(true);
      else if (act === "reject") decide(false);
      else if (act === "save") decide();
      else {
        prefs.hidden = !prefs.hidden;
        b.setAttribute("aria-expanded", String(!prefs.hidden));
        $('[data-cookie="save"]', banner).hidden = prefs.hidden;
      }
    });
    $$("[data-cookie-open]").forEach((b) => { b.hidden = false; b.addEventListener("click", openBanner); });
    const saved = read();
    if (saved) notify(saved);
    else banner.hidden = false;
  }

  const revList = $("#reviews-list");
  const revNav = $(".reviews-nav");
  if (revList && revNav) {
    const btns = $$(".reviews-nav__btn", revNav);
    const smooth = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
    const update = () => {
      const max = revList.scrollWidth - revList.clientWidth - 2;
      btns[0].disabled = revList.scrollLeft <= 2;
      btns[1].disabled = revList.scrollLeft >= max;
      revNav.hidden = max <= 0;
    };
    const step = () => {
      const card = $(".review", revList);
      return card ? card.getBoundingClientRect().width + parseFloat(getComputedStyle(revList).columnGap || 0) : revList.clientWidth;
    };
    const DELAY = 8000;
    let timer = 0, inView = false, hover = false, stopped = smooth === "auto";
    const schedule = () => {
      clearTimeout(timer);
      if (stopped || !inView || hover || revList.contains(document.activeElement) || document.hidden || document.documentElement.classList.contains("a11y-fermo")) return;
      timer = setTimeout(() => {
        const atEnd = revList.scrollLeft >= revList.scrollWidth - revList.clientWidth - 2;
        revList.scrollTo({ left: atEnd ? 0 : revList.scrollLeft + step(), behavior: "smooth" });
        schedule();
      }, DELAY);
    };
    const stop = () => { stopped = true; clearTimeout(timer); };
    btns.forEach((b) => b.addEventListener("click", () => {
      stop();
      revList.scrollBy({ left: step() * Number(b.dataset.dir), behavior: smooth });
    }));
    ["pointerdown", "wheel", "keydown"].forEach((t) => revList.addEventListener(t, stop, { passive: true }));
    revList.addEventListener("mouseenter", () => { hover = true; schedule(); });
    revList.addEventListener("mouseleave", () => { hover = false; schedule(); });
    revList.addEventListener("focusin", schedule);
    revList.addEventListener("focusout", () => setTimeout(schedule));
    document.addEventListener("visibilitychange", schedule);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([e]) => { inView = e.isIntersecting; schedule(); }, { threshold: 0.5 }).observe(revList);
    }
    revList.addEventListener("scroll", update, { passive: true });
    addEventListener("resize", update);
    update();
  }

  const slides = $$(".hero__slide");
  if (slides.length) {
    const DELAY = 4500, FADE = 800, BACK = 600, root = document.documentElement;
    let cur = 0, timer = 0, started = false;
    const still = () => root.classList.contains("a11y-fermo");
    const zoom = (img) => requestAnimationFrame(() => requestAnimationFrame(() => { if (img.classList.contains("is-active")) img.classList.add("is-zoom"); }));
    const go = (n) => {
      const prev = slides[cur];
      cur = (n + slides.length) % slides.length;
      slides.forEach((img, i) => {
        img.classList.toggle("is-active", i === cur);
        img.setAttribute("aria-hidden", String(i !== cur));
      });
      if (prev !== slides[cur]) setTimeout(() => { if (!prev.classList.contains("is-active")) prev.classList.remove("is-zoom"); }, FADE + 100);
      zoom(slides[cur]);
      slides[(cur + 1) % slides.length].loading = "eager";
    };
    const schedule = (wait = DELAY) => {
      clearTimeout(timer);
      if (started && slides.length > 1 && !document.hidden && !still()) timer = setTimeout(() => { go(cur + 1); schedule(); }, wait);
    };
    document.addEventListener("visibilitychange", () => { if (document.hidden) clearTimeout(timer); else schedule(BACK); });
    let wasStill = still();
    new MutationObserver(() => { if (still() !== wasStill) { wasStill = still(); schedule(); } }).observe(root, { attributes: true, attributeFilter: ["class"] });
    const first = slides[0];
    const ready = first.complete ? Promise.resolve() : new Promise((ok) => { first.addEventListener("load", ok, { once: true }); first.addEventListener("error", ok, { once: true }); });
    ready.then(() => setTimeout(() => { started = true; go(0); schedule(); }, 300));
  }

  $$("[data-projects]").forEach((box) => {
    const filters = $("[data-filters]", box);
    const cards = $$("[data-grid] > .pcard", box);
    const more = $("[data-more]", box);
    const empty = $("[data-empty]", box);
    const status = $("[data-status]", box);
    const page = Number(box.dataset.page || 9);
    const sel = { tipo: "", prodotto: "" };
    let shown = page;
    const match = (el) => Object.entries(sel).every(([k, v]) => !v || el.dataset[k].split(" ").includes(v));
    function render() {
      const hits = cards.filter(match);
      cards.forEach((el) => { el.hidden = true; });
      hits.slice(0, shown).forEach((el) => { el.hidden = false; });
      more.hidden = hits.length <= shown;
      empty.hidden = hits.length > 0;
      status.textContent = (hits.length === 1 ? status.dataset.one : status.dataset.many).replace("{n}", hits.length);
    }
    function pick(key, value) {
      sel[key] = value;
      $$(`[data-filter="${key}"]`, filters).forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.value === value)));
      shown = page;
      render();
    }
    filters.hidden = false;
    $$("[data-filter]", filters).forEach((b) => b.addEventListener("click", () => pick(b.dataset.filter, b.dataset.value)));
    $("[data-reset]", box).addEventListener("click", () => { pick("tipo", ""); pick("prodotto", ""); });
    more.addEventListener("click", () => {
      const next = cards.filter(match)[shown];
      shown += page;
      render();
      if (next) $(".pcard__title a", next).focus();
    });
    render();
  });

  $$(".compare").forEach((c) => {
    const range = $(".compare__range", c);
    const set = () => c.style.setProperty("--pos", `${range.value}%`);
    range.addEventListener("input", set);
    set();
  });

  const lightbox = $("#lightbox");
  if (lightbox) {
    const links = $$("[data-lightbox]");
    const img = $(".lightbox__img", lightbox);
    const caption = $(".lightbox__caption", lightbox);
    const count = $(".lightbox__count", lightbox);
    let current = 0;
    const show = (n) => {
      current = (n + links.length) % links.length;
      const a = links[current];
      img.src = a.href;
      img.alt = $("img", a).alt;
      caption.textContent = a.dataset.caption || "";
      count.textContent = `${current + 1} / ${links.length}`;
    };
    const open = (n) => { show(n); lightbox.showModal(); };
    links.forEach((a, n) => a.addEventListener("click", (e) => { e.preventDefault(); open(n); }));
    $$("[data-lightbox-open]").forEach((b) => b.addEventListener("click", () => { if (links.length) open(0); }));
    $("[data-lb-prev]", lightbox).addEventListener("click", () => show(current - 1));
    $("[data-lb-next]", lightbox).addEventListener("click", () => show(current + 1));
    $("[data-lb-close]", lightbox).addEventListener("click", () => lightbox.close());
    lightbox.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") show(current - 1);
      if (e.key === "ArrowRight") show(current + 1);
    });
    lightbox.addEventListener("click", (e) => { if (lightbox.classList.contains("lightbox--doc") || e.target === lightbox || e.target.classList.contains("lightbox__figure")) lightbox.close(); });
  }

  const pnav = $(".pnav");
  if (pnav && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      pnav.classList.toggle("is-visible", !e.isIntersecting && e.boundingClientRect.top < 0);
    }).observe($(".project-head"));
    const navLinks = $$(".pnav__links a", pnav);
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        navLinks.forEach((a) => {
          if (a.hash === `#${en.target.id}`) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    navLinks.forEach((a) => { const s = document.getElementById(a.hash.slice(1)); if (s) spy.observe(s); });
  }

  const artBody = $(".article__body");
  const artHeads = artBody ? $$(":scope > h2", artBody) : [];
  if (artHeads.length >= 4) {
    const en = root.lang === "en";
    const slug = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim().replace(/ /g, "-").slice(0, 60) || "sezione";
    const toc = document.createElement("nav");
    toc.className = "toc";
    toc.setAttribute("aria-labelledby", "toc-title");
    toc.innerHTML = `<details class="toc__box"><summary class="toc__title" id="toc-title">${en ? "On this page" : "In questa pagina"}<svg class="icon" aria-hidden="true"><use href="#i-chevron-down"/></svg></summary><ol class="toc__list"></ol></details>`;
    const list = $(".toc__list", toc);
    const links = artHeads.map((h) => {
      if (!h.id) {
        let id = slug(h.textContent), n = 2;
        while (document.getElementById(id)) id = `${slug(h.textContent)}-${n++}`;
        h.id = id;
      }
      const li = document.createElement("li"), a = document.createElement("a");
      a.href = `#${h.id}`;
      a.textContent = h.textContent.trim();
      li.append(a);
      list.append(li);
      return a;
    });
    artBody.parentElement.classList.add("has-toc");
    artBody.before(toc);
    const wide = matchMedia("(min-width: 1200px)"), box = $(".toc__box", toc), sum = $(".toc__title", toc);
    const fit = () => { box.open = wide.matches; sum.tabIndex = wide.matches ? -1 : 0; };
    fit();
    wide.addEventListener("change", fit);
    list.addEventListener("click", (e) => { if (e.target.closest("a") && !wide.matches) box.open = false; });
    let current = -1, queued = false;
    const mark = () => {
      queued = false;
      const line = innerHeight / 3;
      let i = -1;
      artHeads.forEach((h, k) => { if (h.getBoundingClientRect().top <= line) i = k; });
      if (innerHeight + scrollY >= root.scrollHeight - 2 && artHeads[artHeads.length - 1].getBoundingClientRect().top < innerHeight) i = artHeads.length - 1;
      if (i === current) return;
      if (current >= 0) links[current].removeAttribute("aria-current");
      if (i >= 0) links[i].setAttribute("aria-current", "true");
      current = i;
    };
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
    addEventListener("resize", mark);
    mark();
  }

  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches && !root.classList.contains("a11y-fermo")) {
    const main = $("main") || document.body;
    const GROUPS = ".section-head, .split__a, .split__b, .bonus__head, .sedi__head, .story-intro__text, .credits, .cta-band .container";
    const BLOCKS = [
      ".story-intro__media", ".work", ".pcard", ".news__item", ".area", ".step", ".fact", ".pillar", ".person", ".cert", ".sede", ".seq", ".quote", ".sponsor",
      ".rows > li", ".bonus__list > li", ".masonry > li", ".gallery > li", ".pgallery > li", ".cert .badges", ".partners > li",
      ".reviews", ".reviews-foot", ".cert-strip__inner", ".partners-block > h3", ".projects__more", ".detrazioni__note", ".clubs",
    ].join(", ");
    const OFF = ".hero, .page-head, .article__head, .article__cover, .reviews > *, dialog";
    const picked = new Set($$(BLOCKS, main));
    $$(GROUPS, main).forEach((g) => Array.from(g.children).forEach((el) => picked.add(el)));
    picked.forEach((el) => { if (el.closest(OFF)) picked.delete(el); });
    const outer = new Set();
    picked.forEach((el) => { for (let p = el.parentElement; p && p !== main && !outer.has(p); p = p.parentElement) outer.add(p); });
    const atoms = new Set();
    const split = (el) => {
      if (outer.has(el) || getComputedStyle(el).display === "contents") Array.from(el.children).forEach(split);
      else if (!el.closest(OFF)) atoms.add(el);
    };
    picked.forEach(split);
    const vh = innerHeight, reach = root.scrollHeight - vh * 0.1 - 40;
    const hidden = Array.from(atoms).filter((el) => {
      const top = el.getBoundingClientRect().top;
      return top > vh && top + scrollY < reach && getComputedStyle(el).transform === "none";
    });
    const count = (el, delay) => {
      const text = el.textContent.trim();
      const end = /^(\d{1,3}([.,]\d{3})+|\d+)$/.test(text) ? Number(text.replace(/[.,]/g, "")) : 0;
      if (end < 100) return;
      const sep = (text.match(/[.,]/) || [""])[0];
      const fmt = (n) => (sep ? String(n).replace(/\B(?=(\d{3})+$)/g, sep) : String(n));
      const live = document.createElement("span"), sr = document.createElement("span");
      live.setAttribute("aria-hidden", "true"); live.textContent = "0";
      sr.className = "sr-only"; sr.textContent = text;
      el.textContent = ""; el.append(live, sr);
      let t0 = 0;
      const tick = (t) => {
        t0 = t0 || t;
        const p = (t - t0 - delay) / 1400;
        if (p >= 1 || root.classList.contains("a11y-fermo")) { el.textContent = text; return; }
        if (p > 0) live.textContent = fmt(Math.round(end * (1 - Math.pow(1 - p, 4))));
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    const small = matchMedia("(max-width: 1023.98px)").matches;
    const STEP = small ? 65 : 90, MAX_WAIT = small ? 325 : 540, LONGEST = small ? 1350 : 1700;
    const lane = new Map();
    const laneOf = (el) => el.closest("section, article, aside, footer") || main;
    const show = (el, delay = 0) => {
      el.style.setProperty("--rv-d", `${delay}ms`);
      el.classList.add("rv--in");
      setTimeout(() => {
        el.classList.remove("rv", "rv--in", "rv--linee");
        el.style.removeProperty("--rv-d");
      }, LONGEST + delay);
      const num = el.matches(".fact") && $(".fact__num", el);
      if (num) count(num, delay);
    };
    const reading = (a, b) => {
      const ra = a.boundingClientRect, rb = b.boundingClientRect;
      return Math.abs(ra.top - rb.top) < 12 ? ra.left - rb.left : ra.top - rb.top;
    };
    const io = new IntersectionObserver((entries) => {
      const seen = entries.filter((e) => e.isIntersecting);
      seen.forEach((e) => io.unobserve(e.target));
      seen.filter((e) => e.boundingClientRect.bottom <= 0).forEach((e) => e.target.classList.remove("rv"));
      const now = performance.now(), byLane = new Map();
      seen.filter((e) => e.boundingClientRect.bottom > 0).sort(reading).forEach((e) => {
        const key = laneOf(e.target);
        if (!byLane.has(key)) byLane.set(key, []);
        byLane.get(key).push(e.target);
      });
      byLane.forEach((els, key) => {
        const start = Math.min(Math.max(now, lane.get(key) || 0), now + MAX_WAIT / 2);
        const step = els.length > 1 ? Math.min(STEP, (now + MAX_WAIT - start) / (els.length - 1)) : STEP;
        els.forEach((el, i) => show(el, Math.round(start - now + i * step)));
        lane.set(key, start + (els.length - 1) * step + STEP);
      });
    }, { rootMargin: `9999px 0px ${small ? "-7%" : "-12%"} 0px` });
    const lined = hidden.map((el) => {
      const cs = getComputedStyle(el);
      if (el.matches("a, button") || parseFloat(cs.borderTopLeftRadius) || parseFloat(cs.borderBottomRightRadius)) return null;
      const has = ["Top", "Right", "Bottom", "Left"].some((side) => {
        const c = cs[`border${side}Color`];
        return parseFloat(cs[`border${side}Width`]) > 0 && cs[`border${side}Style`] === "solid" && c !== "transparent" && !/,\s*0\)$/.test(c);
      });
      return { has };
    });
    const framed = new Set(hidden.filter((el, i) => lined[i] && lined[i].has).map((el) => el.parentElement));
    hidden.forEach((el, i) => {
      if (lined[i] && (lined[i].has || framed.has(el.parentElement))) el.classList.add("rv--linee");
      el.classList.add("rv");
      io.observe(el);
    });
    document.addEventListener("focusin", (e) => {
      const el = e.target.closest && e.target.closest(".rv:not(.rv--in)");
      if (el) { io.unobserve(el); show(el); }
    });
  }

  $$("[data-video]").forEach((box) => {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches || document.documentElement.classList.contains("a11y-fermo");
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${box.dataset.video}?${still ? "" : "autoplay=1&mute=1&"}playsinline=1&rel=0`;
    f.title = box.dataset.videoTitle;
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    box.replaceChildren(f);
  });

  /* Contatti e candidature: invio senza cambiare pagina. Senza script il modulo funziona lo stesso (risponde il PHP). */
  $$(".contact-form").forEach((f) => {
    const btn = $("button[type=submit]", f);
    const label = btn.textContent;
    const box = document.createElement("p");
    box.className = "field__error";
    box.setAttribute("role", "alert");
    box.hidden = true;
    btn.closest(".actions").before(box);
    f.addEventListener("submit", async (e) => {
      e.preventDefault();
      const fail = (msg) => { box.textContent = msg; box.hidden = false; };
      const file = $("input[type=file]", f);
      const maxMb = 5;
      box.hidden = true;
      if (file && file.files[0] && file.files[0].size > maxMb * 1048576) { fail(T.tooBig(maxMb)); file.focus(); return; }
      const fd = new FormData(f);
      fd.append("lingua", EN ? "en" : "it");
      btn.disabled = true;
      btn.textContent = T.sending;
      try {
        const res = await fetch(f.action, { method: "POST", body: fd, headers: { Accept: "application/json" } });
        const out = await res.json().catch(() => null);
        if (!res.ok || !out || !out.ok) { fail((out && out.messaggio) || T.failed); return; }
        const done = document.createElement("div");
        done.className = "stack";
        const h = document.createElement("h3");
        h.tabIndex = -1;
        h.textContent = file ? T.sentJob : T.sent;
        const p = document.createElement("p");
        p.textContent = file ? T.sentJobText : T.sentText;
        done.append(h, p);
        f.replaceWith(done);
        h.focus();
      } catch (err) {
        fail(T.failed);
      } finally {
        btn.disabled = false;
        btn.textContent = label;
      }
    });
  });

  $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
