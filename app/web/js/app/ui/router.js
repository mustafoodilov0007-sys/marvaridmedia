// ───── 🧭 brauzer tarixi (oddiy brauzer / o'rnatilgan ilova): «orqaga» tugmasi oynani yopadi, URL kino manzili bo'ladi ─────
  // Telegram ichida o'zining «Orqaga» tugmasi bor — u yerda tarix yozuvlari qo'shilmaydi.
  var HIST = PUB, histFirst = true, skipPop = 0;
  var VIEW_PATH = { home: "/", movie: "/kinolar", serial: "/seriallar", cartoon: "/multfilmlar", video: "/?v=catalog" };
  function kOf(it) { return it.code > 0 ? String(it.code) : "m" + (-it.code); }
  function pushView(name, opts) {
    if (!HIST) return;
    try {
      var o = {};
      if (opts) { if (opts.id != null) o.id = opts.id; if (opts.sort) o.sort = opts.sort; if (opts.f) o.f = opts.f; if (opts.start != null) o.start = opts.start; if (opts.t) o.t = opts.t; }
      var st = { v: name, o: o };
      if (histFirst) { histFirst = false; history.replaceState(st, "", undefined); return; }   // birinchi ko'rinish: yangi yozuv yo'q
      var cur = history.state;
      if (cur && !cur.sheet && cur.v === name && JSON.stringify(cur.o || {}) === JSON.stringify(o)) return;
      var path = VIEW_PATH[name] || ("/?v=" + name);
      if (name === "col" && opts && opts.id != null) path = /^\d+$/.test(String(opts.id)) ? "/kolleksiya/" + opts.id : "/janr/" + String(opts.id).replace(/^g_/, "");
      if (name === "cols") path = "/kolleksiyalar";
      if (name === "ulist" && opts && opts.t) path = "/?l=" + encodeURIComponent(opts.t);
      history.pushState(st, "", path);
    } catch (e) {}
  }
  function pushSheet(it) {
    if (!HIST) return;
    try {
      var st = { sheet: kOf(it) };
      if (sheetOpen) history.replaceState(st, "", moviePath(it)); else history.pushState(st, "", moviePath(it));
    } catch (e) {}
  }
  window.addEventListener("popstate", function (e) {
    if (!HIST) return;
    if (skipPop > 0) { skipPop--; return; }
    var st = e.state || {};
    if (trailerOpen) closeTrailer(true);
    if (st.sheet) {
      if (sheetOpen) return;
      api("/api/catalog?k=" + st.sheet).then(function (d) { if (d.ok && d.items && d.items.length) openSheet(d.items[0], true); }).catch(function () {});
      return;
    }
    if (sheetOpen) closeSheet(true);
    if (st.v && st.v !== current) show(st.v, Object.assign({ nopush: true }, st.o || {}));
    else if (!st.v && current !== "home") show("home", { nopush: true });
  });

  // pastki menyudagi oltin chiziq tanlangan bo'limga siljib boradi
  function moveNavInd() {
    var nav = $("nav");
    if (!nav) return;
    var ind = nav.querySelector(".navind"), first = false;
    if (!ind) { ind = document.createElement("i"); ind.className = "navind first"; nav.appendChild(ind); nav.classList.add("hasind"); first = true; }
    var on = nav.querySelector("button.on");
    if (!on) { ind.style.opacity = "0"; return; }
    ind.style.transform = "translateX(" + Math.round(on.offsetLeft + on.offsetWidth / 2 - 14) + "px)";
    ind.style.opacity = "1";
    if (first) requestAnimationFrame(function () { requestAnimationFrame(function () { ind.classList.remove("first"); }); });
  }
  window.addEventListener("resize", function () { var i = document.querySelector(".nav .navind"); if (i) { i.classList.add("first"); moveNavInd(); requestAnimationFrame(function () { i.classList.remove("first"); }); } });
  var curOpts = {};
  // 🧭 Bo'limlar o'rtasida yo'nalishli o'tish (View Transitions): o'ngdagi bo'limga — sahifa o'ngdan keladi, chapdagiga — chapdan.
  // Brauzer ikkala holatni rasm qilib, kompozitorda suradi (qotmaydi). Qo'llamaydigan brauzerda — oddiy yumshoq paydo bo'lish.
  var NAV_ORDER = ["home", "movie", "serial", "shorts", "cartoon", "music", "tv"], inVT = false;
  function navTo(name) {
    if (name === current) { window.scrollTo({ top: 0, behavior: REDUCE ? "auto" : "smooth" }); return; }
    var a = NAV_ORDER.indexOf(navKey(current)), b = NAV_ORDER.indexOf(navKey(name));
    if (!document.startViewTransition || REDUCE || LITE || sheetOpen || a < 0 || b < 0) { show(name); return; }
    document.documentElement.dataset.vtdir = b > a ? "fwd" : "back";
    try {
      var vt = document.startViewTransition(function () { inVT = true; try { show(name); } finally { inVT = false; } });
      vt.finished.then(function () { delete document.documentElement.dataset.vtdir; }, function () { delete document.documentElement.dataset.vtdir; });
    } catch (e) { inVT = false; show(name); }
  }
  function show(name, opts) {
    opts = opts || {};
    curOpts = opts;
    if (name === "catalog") name = "video";          // «Katalog» tugmasi — barcha turlar (tepada tur tablari bor)
    if (!opts.nopush) pushView(name, opts);
    current = name;
    stopHero();
    leaveShorts();
    if (name !== "login") stopLoginPoll();
    var key = navKey(name);
    document.body.dataset.sec = key;                 // bo'lim mikro-rangi (--sec) va nuri shu atributga bog'langan
    document.querySelectorAll(".nav button").forEach(function (b) {
      var on = b.dataset.view === key;
      b.classList.toggle("on", on);
      if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    document.querySelectorAll(".dnav button").forEach(function (b) {
      var on = b.dataset.view === key;
      b.classList.toggle("on", on);
      if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    moveNavInd();
    window.scrollTo(0, 0);
    onScroll();
    updateBack();
    var view = $("view");
    if (!REDUCE && !inVT && view.animate) {               // sahifa almashganda: bitta yumshoq paydo bo'lish (kompozitorda)
      try { view.getAnimations().forEach(function (a) { a.cancel(); }); } catch (e) {}
      view.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, easing: "cubic-bezier(.22,1,.36,1)" });
    }
    var my = ++reqId;
    if (name === "home") {
      var sk = h("div", "page", [h("div", "rail", skeletonCards(4))]);
      view.replaceChildren(h("section", "hero sk"), sk);
      var dataP = homePre || api("/api/home");
      homePre = null;
      (splashGate ? Promise.all([dataP, splashGate]).then(function (r) { return r[0]; }) : dataP).then(function (d) {
        if (my !== reqId) return;
        if (!d.ok) return renderError(view, d.reason);
        renderHome(view, d);
      }).catch(function (e) { try { console.error("[view error]", e); reportError((e && e.message) || e, (e && e.stack) || "", 0); } catch (_) {} if (my === reqId) renderError(view, "network"); });
      return;
    }
    if (name === "saved") return renderSaved(view);
    if (name === "foryou") return renderForYou(view, my);
    if (name === "pick") return renderPick(view, my, opts.sel);
    if (name === "tv") return renderTV(view, my);
    if (name === "shorts") {
      try { return renderShorts(view, opts.start); }
      catch (err) {
        document.body.classList.remove("in-shorts");
        view.replaceChildren(h("div", "page", [emptyBox("clap", "Shorts ochilmadi", String((err && err.message) || err).slice(0, 160))]));
        return;
      }
    }
    if (name === "search") return renderSearch(view);
    if (name === "cats") return renderCats(view, my);
    if (name === "profile") return renderProfile(view);
    if (name === "login") return renderLogin(view);
    if (name === "support") return renderSupport(view, my);
    if (name === "lists") return renderLists(view, my);
    if (name === "ulist") return renderUList(view, opts.t, my);
    if (name === "ratings") return renderRatings(view, my);
    if (name === "sub") return renderSub(view);
    if (name === "stats") return renderStats(view, my);
    if (name === "col") return renderCollection(view, opts.id, my);
    if (name === "cols") return renderCols(view, my);
    renderCategory(view, name, opts.sort || "new", my, opts.f || {});
  }

  // meta-ma'lumot (janr, davlat, til ro'yxatlari) — bir marta olinadi
  var metaP = null;
  function getMeta() {
    if (!metaP) metaP = api("/api/catalog?cat=video&meta=1").catch(function () { metaP = null; return { ok: false }; });
    return metaP;
  }

  // filtrlar: janr (chiplar) + davlat, yil, til (tanlash maydonlari)
  var FILTERS = [["genre", "Janr"], ["country", "Davlat"], ["year", "Yil"], ["lang", "Til"]];
  function renderCategory(view, cat, sort, my, f) {
    f = f || {};
    var any = !!(f.genre || f.country || f.year || f.lang);
    function go(changes) {
      haptic();
      renderCategory(view, cat, sort, ++reqId, Object.assign({}, f, changes));
    }
    var page = h("div", "page sec-page");
    var shero = sectionHero(cat, cat === "video" ? "Katalog" : (PLURAL[cat] || "Kinolar"), "");
    var count = { set textContent(t) { shero.setCount(t); } };
    page.appendChild(shero.node);

    var seg = h("div", "seg");
    [["new", "Yangi"], ["top", "Top"]].concat(cat === "music" ? [] : [["rating", "Reyting"]]).forEach(function (o) {
      var b = h("button", o[0] === sort ? "on" : "", o[1]);
      b.onclick = function () { if (o[0] !== sort) { haptic(); renderCategory(view, cat, o[0], ++reqId, f); } };
      seg.appendChild(b);
    });
    var selRow = h("div", "fsel hidden");
    page.appendChild(h("div", "ftool", [seg, selRow]));      // 🎛 saralash va filtrlar bitta chiroyli panelda
    function fillFilters(genresList, filters) {
      // 🎭 janrlar ham Davlat / Yil / Til kabi ochiladigan ro'yxat bo'lib chiqadi (qator bo'lib surilmaydi)
      var fx = Object.assign({}, filters || {});
      if (genresList && genresList.length) fx.genre = genresList.map(function (g) { return { key: g.key, label: gname(g), n: g.n }; });
      var shown = 0;
      selRow.replaceChildren();
      FILTERS.forEach(function (fl) {
        var opts = fx[fl[0]] || [];
        if (!opts.length) return;
        shown++;
        selRow.appendChild(filterDrop(fl, opts, f[fl[0]] || "", function (k) { var c = {}; c[fl[0]] = k; go(c); }));
      });
      if (any) {
        var reset = h("button", "fpill reset", "✕ Tozalash");
        reset.onclick = function () { go({ genre: "", country: "", year: "", lang: "" }); };
        selRow.appendChild(reset);
      }
      if (shown || any) selRow.classList.remove("hidden");
    }
    var grid = h("div", "grid" + (cat === "music" ? " music" : ""), skeletonCards(6));
    page.appendChild(grid);
    view.replaceChildren(page);
    var offset = 0, first = true;
    function query() {
      var q = "";
      ["genre", "country", "year", "lang"].forEach(function (k) { if (f[k]) q += "&" + k + "=" + encodeURIComponent(f[k]); });
      return q;
    }
    function total(d) {
      var c = d.counts || {};
      return cat === "video" ? (c.movie || 0) + (c.serial || 0) + (c.cartoon || 0) : (c[cat] || 0);
    }
    function load() {
      api("/api/catalog?cat=" + cat + "&sort=" + sort + "&offset=" + offset + query()).then(function (d) {
        if (my !== reqId) return;
        if (!d.ok) return renderError(view, d.reason);
        if (first) { grid.replaceChildren(); first = false; fillFilters(d.genres, d.filters); }
        if (offset === 0) count.textContent = any ? "Topildi: " + (d.items.length + (d.more ? "+" : "")) + " ta"
          : (d.counts ? total(d) + " ta" : "");
        if (!d.items.length && offset === 0) {
          grid.replaceWith(emptyBox(CAT_ICON[cat], any ? "Hech narsa topilmadi" : "Hozircha bo'sh",
            any ? "Boshqa filtrni tanlab ko'ring." : "Bu bo'limga tez orada qo'shiladi."));
          return;
        }
        if (offset === 0) shero.setItems(d.items);
        d.items.forEach(function (it) { grid.appendChild(card(it)); });
        offset += d.items.length;
        var old = page.querySelector(".loadmore");
        if (old) old.remove();
        if (d.more) {
          var mb = h("button", "loadmore", "Yana yuklash");
          mb.onclick = function () { mb.textContent = "Yuklanmoqda..."; load(); };
          page.appendChild(mb);
          if (window.IntersectionObserver) {
            var io = new IntersectionObserver(function (en) {
              if (en[0].isIntersecting) { io.disconnect(); mb.textContent = "Yuklanmoqda..."; load(); }
            }, { rootMargin: "500px" });
            io.observe(mb);
          }
        }
      }).catch(function (e) { try { console.error("[view error]", e); reportError((e && e.message) || e, (e && e.stack) || "", 0); } catch (_) {} if (my === reqId) renderError(view, "network"); });
    }
    load();
  }

  function renderCollection(view, id, my) {
    var title = h("h1", null, "📚 To'plam");
    var grid = h("div", "grid", skeletonCards(6));
    var page = h("div", "page", [title, h("p", "lead", "Biz siz uchun saralab qo'ydik 🍿"), grid]);
    view.replaceChildren(page);
    api("/api/collection?id=" + id).then(function (d) {
      if (my !== reqId) return;
      if (!d.ok) return renderError(view, d.reason);
      title.textContent = colTheme(d.title).icon + " " + d.title;
      grid.replaceChildren();
      if (!d.items.length) return grid.replaceWith(emptyBox("film", "Hozircha bo'sh", "Tez orada kinolar qo'shiladi."));
      var sortKey = store.get("colsort") || "order";
      if (!COL_SORT_KEYS[sortKey]) sortKey = "order";
      function paintItems() {
        grid.replaceChildren();
        sortColItems(d.items, sortKey).forEach(function (it) { grid.appendChild(card(it)); });
      }
      if (d.items.length >= 4) {                    // 4 tadan kam kinoni saralashning keragi yo'q
        var host = h("span", "sorthost");
        var paintSort = function () {
          host.replaceChildren(filterDrop(["sort", "↕ Saralash", "sort"], COL_SORTS, sortKey, function (k) {
            sortKey = k; store.set("colsort", k); paintSort(); paintItems();
          }));
        };
        paintSort();
        page.insertBefore(h("div", "colsort", [h("span", "cnt", d.items.length + " ta"), host]), grid);
      }
      paintItems();
    }).catch(function (e) { try { console.error("[view error]", e); reportError((e && e.message) || e, (e && e.stack) || "", 0); } catch (_) {} if (my === reqId) renderError(view, "network"); });
  }

  // 📚 kolleksiya ichida saralash (tanlov qurilmada eslab qolinadi)
  var COL_SORTS = [{ key: "order", label: "Tanlangan tartib" }, { key: "new", label: "Yangi qo'shilgan" }, { key: "top", label: "Mashhur" },
    { key: "rating", label: "Reyting" }, { key: "year", label: "Yil (yangidan)" }, { key: "az", label: "A–Z" }];
  var COL_SORT_KEYS = {}; COL_SORTS.forEach(function (o) { COL_SORT_KEYS[o.key] = 1; });
  function sortColItems(items, key) {
    var idx = {}; items.forEach(function (it, i) { idx[it.id] = i; });
    function score(it) { var l = it.likes || 0, dl = it.dislikes || 0; return (l + 1) / (l + dl + 2); }
    var by = {
      new: function (a, b) { return (b.added || 0) - (a.added || 0); },
      top: function (a, b) { return (b.views || 0) - (a.views || 0); },
      rating: function (a, b) { return score(b) - score(a) || (b.likes || 0) - (a.likes || 0) || (b.views || 0) - (a.views || 0); },
      year: function (a, b) { return (b.year || 0) - (a.year || 0); },
      az: function (a, b) { return String(a.title || "").localeCompare(String(b.title || "")); }
    }[key];
    if (!by) return items.slice();                         // «Tanlangan tartib» — admin belgilagan
    return items.slice().sort(function (a, b) { return by(a, b) || idx[a.id] - idx[b.id]; });
  }
