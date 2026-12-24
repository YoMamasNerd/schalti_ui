/* Schalti UI v2.0 – Zero-Dependency Runtime (<10 KB) */
(() => {
  "use strict";
  const D = document, R = D.documentElement, W = window;
  const $ = (s, c = D) => c.querySelector(s);
  const $$ = (s, c = D) => [...c.querySelectorAll(s)];
  const g = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const s = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} };
  const sp = () => R.dataset.iconSprite || "/static/schalti_ui/icons/lucide-sprite.svg";

  // Theme
  const getTheme = () => { const v = g("color-scheme"); return v === "light" || v === "dark" ? v : "system"; };
  const applyTheme = (m) => {
    const mode = m === "light" || m === "dark" ? m : "system";
    const meta = $('meta[name="color-scheme"]');
    if (meta) meta.content = mode === "system" ? "light dark" : mode;
    mode === "system" ? R.removeAttribute("data-theme") : R.setAttribute("data-theme", mode);
    R.dataset.themeState = mode;
    $$("[data-theme-option]").forEach((e) => e.setAttribute("aria-pressed", String(e.dataset.themeOption === mode)));
  };
  const setTheme = (m) => {
    const n = m === "light" || m === "dark" ? m : "system";
    s("color-scheme", n === "system" ? null : n);
    applyTheme(n);
    W.dispatchEvent(new CustomEvent("schalti:theme-change", { detail: { theme: n } }));
  };
  const toggleTheme = () => {
    const sys = W.matchMedia("(prefers-color-scheme: dark)").matches, c = getTheme();
    const t = (c === "dark" || (c === "system" && sys)) ? "light" : "dark";
    setTheme((t === "dark") === sys ? "system" : t);
  };
  W.addEventListener("storage", (e) => { if (e.key === "color-scheme") applyTheme(getTheme()); });

  // Dialogs & top-layer exit fallback
  let dt;
  const canExit = () => {
    if (!W.CSS?.supports?.("overlay", "auto")) return false;
    if (dt === undefined) {
      if (!CSS.supports("transition-behavior", "allow-discrete") || !D.body) return false;
      const p = D.createElement("div");
      p.style.cssText = "transition:display 1s allow-discrete !important;display:block";
      D.body.append(p); getComputedStyle(p).display; p.style.display = "none";
      dt = getComputedStyle(p).display === "block"; p.remove();
    }
    return dt;
  };
  const elBy = (x) => (typeof x === "string" ? D.getElementById(x) : x);
  const openDialog = (x) => { const d = elBy(x); if (d?.showModal && !d.open) { d.removeAttribute("data-closing"); d.showModal(); } };
  const closeDialog = async (x) => {
    const d = elBy(x); if (!d?.open) return;
    if (!canExit()) {
      d.setAttribute("data-closing", "");
      const a = d.getAnimations({ subtree: true });
      if (a.length) await Promise.race([Promise.allSettled(a.map((i) => i.finished)), new Promise((r) => setTimeout(r, 350))]);
      if (!d.hasAttribute("data-closing")) return;
      d.removeAttribute("data-closing");
    }
    d.close();
  };
  const bindDialog = (d) => {
    if (d._sb) return; d._sb = 1;
    d.addEventListener("close", () => { d.returnValue = ""; });
    d.addEventListener("cancel", (e) => { if (e.cancelable && !canExit()) { e.preventDefault(); closeDialog(d); } });
    if (!("closedBy" in HTMLDialogElement.prototype) && d.getAttribute("closedby") === "any") {
      let o = 0;
      const chk = (e) => { const r = d.getBoundingClientRect(); return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom; };
      d.addEventListener("pointerdown", (e) => { o = chk(e); });
      d.addEventListener("pointerup", (e) => { if (o && chk(e)) closeDialog(d); });
    }
  };

  // Popover fallback
  const placePop = (p, t) => {
    if (!t || CSS.supports("position-area: block-end")) return;
    const r = t.getBoundingClientRect(), pr = p.getBoundingClientRect();
    let y = r.bottom + 6;
    if (y + pr.height > W.innerHeight - 8 && r.top - pr.height - 6 > 8) y = r.top - pr.height - 6;
    p.style.top = `${y}px`;
    p.style.left = `${Math.max(8, Math.min(p.classList.contains("dropdown-menu--end") ? r.right - pr.width : r.left, W.innerWidth - pr.width - 8))}px`;
  };

  // Safe DOM helpers & Toast (zero HTML parsing)
  const mk = (t, c, txt) => { const n = D.createElement(t); if (c) n.className = c; if (txt != null) n.textContent = String(txt); return n; };
  const IA = { "calendar-week": "calendar-days", "journal-bookmark": "book-open", "clock-history": "history", calendar3: "calendar-days", speedometer2: "gauge", people: "users", gear: "settings", house: "home" };
  const ic = (name, sz = 16) => {
    const ns = "http://www.w3.org/2000/svg", svg = D.createElementNS(ns, "svg"), u = D.createElementNS(ns, "use");
    const raw = String(name || "info").replace(/[^a-z0-9-]/g, ""), id = IA[raw] || raw;
    svg.setAttribute("class", "schalti-icon"); svg.setAttribute("aria-hidden", "true");
    svg.style.setProperty("--icon-size", `${sz}px`);
    u.setAttribute("href", `${sp()}#icon-${id}`);
    svg.append(u); return svg;
  };
  const IC = { success: "circle-check", danger: "octagon-alert", error: "octagon-alert", warning: "alert-triangle", info: "info", primary: "info" };
  const toast = (msg, variant = "info", icon = null, ms = 4000) => {
    let box = D.getElementById("schalti-flash-container");
    if (!box) { box = mk("div", "schalti-flash-container"); box.id = "schalti-flash-container"; box.setAttribute("aria-live", "polite"); D.body.append(box); }
    const v = IC[variant] ? (variant === "primary" ? "info" : variant === "error" ? "danger" : variant) : "info";
    const card = mk("div", `alert ${v} schalti-toast`), cls = mk("button", "alert-close");
    card.setAttribute("role", v === "danger" ? "alert" : "status");
    cls.type = "button"; cls.setAttribute("aria-label", "Schließen"); cls.append(ic("x", 15));
    const rm = () => card.remove(); cls.addEventListener("click", rm);
    card.append(ic(icon || IC[v], 18), mk("div", "alert-body", msg ?? ""), cls);
    box.append(card);
    if (ms > 0) { let tm = setTimeout(rm, ms); card.addEventListener("pointerenter", () => clearTimeout(tm)); card.addEventListener("pointerleave", () => { tm = setTimeout(rm, 1600); }); }
    return card;
  };

  // Command palette (Cmd/Ctrl+K)
  const cmds = []; let apps = []; let idx = 0;
  const registerCommands = (a) => { if (Array.isArray(a)) cmds.push(...a); };
  const renderCmds = (q) => {
    const list = D.getElementById("schalti-command-list"); if (!list) return;
    const f = (q || "").trim().toLowerCase(), hit = (x) => !f || x.toLowerCase().includes(f), gs = [];
    const a = apps.filter((x) => hit(`${x.name} ${x.hint || ""}`));
    if (a.length) gs.push(["Apps", a.map((x) => ({ title: x.name || "", meta: String(x.url || "").startsWith(location.origin) ? "Aktiv" : (x.hint || ""), icon: x.icon || "layout-grid", href: String(x.url || "#") }))]);
    const c = cmds.filter((x) => hit(`${x.title} ${x.keywords || ""}`));
    if (c.length) gs.push(["Navigation", c]);
    const t = [["Hell", "sun", "light"], ["Dunkel", "moon", "dark"], ["System", "monitor", "system"]]
      .map(([l, i, m]) => ({ title: `Theme: ${l}`, icon: i, run: () => setTheme(m) })).filter((x) => hit(x.title));
    if (t.length) gs.push(["Darstellung", t]);
    list.textContent = ""; const flat = [];
    gs.forEach(([lbl, items]) => {
      list.append(mk("div", "command-group-label", lbl));
      items.forEach((it) => {
        const n = mk(it.href ? "a" : "button", "command-item");
        if (it.href) n.href = it.href; else n.type = "button";
        n.append(ic(it.icon || "arrow-right", 16), mk("span", "", it.title));
        if (it.meta) n.append(mk("span", "command-item-meta", it.meta));
        n.addEventListener("click", () => { closeDialog("schalti-command-palette"); it.run?.(); });
        list.append(n); flat.push(n);
      });
    });
    if (!flat.length) list.append(mk("div", "command-empty", "Keine Treffer gefunden."));
    idx = 0; flat[0]?.classList.add("is-selected");
  };
  const openCmd = () => {
    const d = D.getElementById("schalti-command-palette"); if (!d) return;
    const inp = $("input", d); if (inp) inp.value = "";
    renderCmds(""); openDialog(d); requestAnimationFrame(() => inp?.focus());
  };

  // CSRF / Fetch / Checkboxes / Tabs
  const getCsrf = () => $('meta[name="csrf-token"]')?.content || (D.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/) || [])[1] || $('input[name="csrfmiddlewaretoken"]')?.value || "";
  const sFetch = (u, o = {}) => {
    const opts = { ...o }, m = (opts.method || "GET").toUpperCase();
    if (/^(POST|PUT|PATCH|DELETE)$/.test(m)) {
      const h = new Headers(opts.headers || {}), tk = getCsrf();
      if (!h.has("X-CSRFToken") && tk) h.set("X-CSRFToken", decodeURIComponent(tk));
      opts.headers = h;
    }
    return fetch(u, opts);
  };
  const rootOf = (c) => (typeof c === "string" ? $(c) : (c || D));
  const getChecked = (c, sel = 'input[type="checkbox"]') => { const r = rootOf(c); return r ? $$(sel, r).filter((x) => x.checked) : []; };
  const setAllChecked = (c, st, sel = 'input[type="checkbox"]') => { const r = rootOf(c); r && $$(sel, r).forEach((x) => { x.checked = Boolean(st); }); };
  const setTab = (tb) => {
    const l = tb.closest('[role="tablist"]'); if (!l) return;
    $$('[role="tab"]', l).forEach((t) => {
      const on = t === tb; t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
      const p = D.getElementById(t.getAttribute("aria-controls")); if (p) p.hidden = !on;
    });
  };

  // Init
  const init = () => {
    applyTheme(getTheme()); $$("dialog").forEach(bindDialog);
    const cd = D.getElementById("schalti-command-palette");
    if (cd?.dataset.registry) {
      try { apps = JSON.parse(sessionStorage.getItem("schalti_apps_registry") || "[]") || []; } catch {}
      fetch(cd.dataset.registry).then((r) => (r.ok ? r.json() : null)).then((j) => {
        if (Array.isArray(j)) { apps = j; try { sessionStorage.setItem("schalti_apps_registry", JSON.stringify(j)); } catch {} if (cd.open) renderCmds(""); }
      }).catch(() => {});
    }
    D.addEventListener("click", (e) => {
      const t = e.target; let b;
      if ((b = t.closest("[data-dialog-open]"))) return openDialog(b.dataset.dialogOpen);
      if ((b = t.closest("[data-dialog-close]"))) return closeDialog(b.closest("dialog"));
      if ((b = t.closest(".alert-close"))) return b.closest(".alert,.schalti-callout")?.remove();
      if (t.closest("[data-theme-toggle]")) return toggleTheme();
      if ((b = t.closest("[data-theme-option]"))) return setTheme(b.dataset.themeOption);
      if (t.closest("[data-command-open]")) return openCmd();
      if (t.closest("[data-sidebar-toggle]")) {
        const n = R.getAttribute("data-sidebar-collapsed") !== "true";
        R.setAttribute("data-sidebar-collapsed", String(n)); return s("schalti-sidebar-collapsed", n ? "true" : null);
      }
      if ((b = t.closest('[role="tab"]'))) return setTab(b);
      if ((b = t.closest(".dropdown-menu[popover] .dropdown-item")) && !b.hasAttribute("data-keep-open")) b.closest("[popover]")?.hidePopover?.();
      const dr = D.getElementById("schalti-mobile-drawer");
      if (dr?.open && t === dr) closeDialog(dr);
    });
    if (!("commandForElement" in HTMLButtonElement.prototype)) {
      D.addEventListener("click", (e) => {
        const b = e.target.closest("button[command][commandfor]"), tgt = b && D.getElementById(b.getAttribute("commandfor"));
        if (tgt) { const c = b.getAttribute("command"); c === "show-modal" ? openDialog(tgt) : c === "close" && closeDialog(tgt); }
      });
    }
    D.addEventListener("toggle", (e) => {
      if (e.newState === "open" && e.target.matches?.(".dropdown-menu[popover]")) placePop(e.target, $(`[popovertarget="${CSS.escape(e.target.id)}"]`));
    }, true);
    D.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        const a = D.activeElement;
        if (a?.tagName !== "INPUT" && a?.tagName !== "TEXTAREA" && !a?.isContentEditable) { e.preventDefault(); openCmd(); }
      }
      const tb = e.target.closest?.('[role="tab"]');
      if (tb && /ArrowLeft|ArrowRight|Home|End/.test(e.key)) {
        const ts = $$('[role="tab"]', tb.closest('[role="tablist"]')); let i = ts.indexOf(tb);
        i = e.key === "ArrowRight" ? (i + 1) % ts.length : e.key === "ArrowLeft" ? (i - 1 + ts.length) % ts.length : e.key === "Home" ? 0 : ts.length - 1;
        e.preventDefault(); setTab(ts[i]); ts[i].focus();
      }
      if (cd?.open && e.key === "Escape") { e.preventDefault(); closeDialog(cd); return; }
      if (cd?.open && /ArrowDown|ArrowUp|Enter/.test(e.key)) {
        const its = $$(".command-item", cd); if (!its.length) return;
        if (e.key === "Enter" && D.activeElement === $("input", cd)) { e.preventDefault(); its[idx]?.click(); }
        else if (e.key !== "Enter") {
          e.preventDefault(); its[idx]?.classList.remove("is-selected");
          idx = e.key === "ArrowDown" ? (idx + 1) % its.length : (idx - 1 + its.length) % its.length;
          its[idx].classList.add("is-selected"); its[idx].scrollIntoView({ block: "nearest" });
        }
      }
    });
    cd && $("input", cd)?.addEventListener("input", (e) => renderCmds(e.target.value));
    D.body?.addEventListener("htmx:afterSwap", (e) => {
      $$("dialog", e.target).forEach(bindDialog);
      const d = e.detail?.elt?.closest?.("dialog[data-close-on-success]"); if (d) closeDialog(d);
    });
  };

  Object.assign(W, {
    schaltiSetTheme: setTheme, schaltiGetTheme: getTheme, schaltiToggleTheme: toggleTheme,
    schaltiApplyShoelaceTheme: () => {}, schaltiOpenDialog: openDialog, schaltiCloseDialog: closeDialog,
    schaltiOpenCommandPalette: openCmd, schaltiRegisterCommands: registerCommands,
    schaltiToast: toast, schaltiGetCsrfToken: getCsrf, schaltiFetch: sFetch,
    schaltiGetChecked: getChecked, schaltiSetAllChecked: setAllChecked,
  });
  D.readyState === "loading" ? D.addEventListener("DOMContentLoaded", init) : init();
})();
