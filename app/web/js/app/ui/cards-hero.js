  // ───── kartochkalar ─────
  function posterNode(it, w) {
    var box = h("div", "poster");
    var ph = h("div", "ph", [icon(CAT_ICON[it.cat] || "film"), h("span", null, it.title)]);
    var x = hue(it.title || "");
    ph.style.setProperty("--c1", "hsl(" + (24 + x % 22) + "," + (42 + x % 20) + "%," + (30 + x % 12) + "%)");
    ph.style.setProperty("--c2", "hsl(" + (20 + x % 15) + ",25%,8%)");
    box.appendChild(ph);
    var url = posterUrl(it, w || 360);
    if (url) {
      var lq = null;
      if (!LITE) {                          // blur-up: avval 32 px li xira nusxa (≈1 KB) — bo'sh joy ko'rinmaydi, so'ng aniq rasm ustidan so'nib chiqadi
        lq = new Image(); lq.alt = ""; lq.className = "lq"; lq.decoding = "async"; lq.loading = "lazy";
        lq.onload = function () { lq.classList.add("in"); };
        lq.onerror = function () { lq.remove(); };
        lq.src = posterUrl(it, 32);
        box.appendChild(lq);
      }
      var img = new Image();
      img.alt = ""; img.loading = "lazy"; img.decoding = "async";
      img.onload = function () {
        img.classList.add("ok"); ph.remove();
        if (lq) setTimeout(function () { lq.remove(); }, 700);       // aniq rasm chiqqach xira nusxa olib tashlanadi
      };
      img.onerror = function () { img.remove(); };   // rasm yuklanmasa — rangli joy egasi qoladi
      img.src = url;
      box.appendChild(img);
    }
    return box;
  }
  function quickView(it) {      // faqat sichqonchali qurilmada (hover) ko'rinadi; asosiy tugmaning ichida EMAS
    var info = [];
    var sc = score(it);
    if (sc !== null) info.push("👍 " + sc + "%");
    if (it.genres && it.genres.length) info.push(it.genres.slice(0, 2).map(gname).join(", "));
    var qv = h("div", "qv");
    qv.appendChild(h("div", "qv-info", info.join(" · ") || (it.desc ? it.desc.slice(0, 70) : NAMES[it.cat] || "")));
    var row = h("div", "qv-row");
    var go = h("button", "qb main", [icon(it.locked ? "lock" : "play")]);
    go.setAttribute("aria-label", (it.locked ? "Premium: " : "Ko'rish: ") + it.title);
    go.onclick = function (e) { e.stopPropagation(); watch(it, go); };
    var bm = h("button", "qb" + (isSaved(it) ? " on" : ""), [icon("bookmark")]);
    bm.setAttribute("aria-label", "Saqlash: " + it.title);
    bm.onclick = function (e) { e.stopPropagation(); bm.classList.toggle("on", toggleSaved(it)); popBtn(bm); };
    var more = h("button", "qb", [icon("info")]);
    more.setAttribute("aria-label", "Batafsil: " + it.title);
    more.onclick = function (e) { e.stopPropagation(); openSheet(it); };
    row.appendChild(go); row.appendChild(bm); row.appendChild(more);
    qv.appendChild(row);
    return h("div", "qvwrap", [qv]);
  }
  // 🎞 Kompyuterda kartochka ustida sichqoncha 0,5 soniya tursa — poster o'rnida treyler (ovozsiz) o'ynaydi. Trafik tejash rejimida o'chiq.
  function hoverTrailer(card, poster, it) {
    if (LITE || REDUCE || (navigator.connection && navigator.connection.saveData)) return;
    var timer = 0, v = null;
    function stop() {
      clearTimeout(timer); card.classList.remove("hv-on");
      if (v) { var x = v; v = null; x.classList.remove("on"); setTimeout(function () { try { x.pause(); } catch (e) {} x.remove(); }, 250); }
    }
    card.addEventListener("mouseenter", function () {
      timer = setTimeout(function () {
        v = document.createElement("video");
        v.className = "hv"; v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.preload = "auto";
        v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.src = "/media/short/" + it.trailer;
        v.addEventListener("playing", function () { if (v) { v.classList.add("on"); card.classList.add("hv-on"); } });
        v.addEventListener("error", stop);
        poster.insertBefore(v, poster.firstChild);
        var pr = v.play(); if (pr && pr.catch) pr.catch(stop);
      }, 500);
    });
    card.addEventListener("mouseleave", stop);
  }
  function card(it) {
    var b = h("div", "card");
    var main = h("button", "cmain");
    main.type = "button";
    var p = posterNode(it);
    // 🏷 Poster ustida eng ko'pi bilan 2 ta belgi: Premium > Yangi qism > Qismlar > Sifat > Til > Bepul. Sig'magani nom ostidagi qatorga tushadi.
    var qlt = topQuality(it), lc = langCode(it), tags = [];
    if (it.premium) tags.push({ n: 0, c: "tag r", t: "PREMIUM" });
    if (it.newparts) tags.push({ n: 1, c: "tag l newpart", t: "🆕 +" + it.newparts + " qism" });
    else if (it.parts > 1) tags.push({ n: 2, c: "tag l", t: partsText(it) });
    if (qlt) tags.push({ n: 3, c: "tag bl q-" + qlt.toLowerCase(), t: qlt });      // sifatga qarab rang (4K oltin, 1080p ko'k ...)
    if (lc) tags.push({ n: 4, c: "tag br l-" + lc.toLowerCase(), t: lc });         // tilga qarab rang (UZ yashil, EN binafsha)
    if (!it.premium && it.free && it.cat !== "music") tags.push({ n: 5, c: "tag r free", t: "BEPUL" });
    tags.sort(function (a, b) { return a.n - b.n; });
    tags.slice(0, 2).forEach(function (g) { p.appendChild(h("span", g.c, g.t)); });
    var spill = tags.slice(2).filter(function (g) { return g.n === 3 || g.n === 4; }).map(function (g) { return g.t; });
    main.appendChild(p);
    main.appendChild(h("div", "t", it.title));
    main.appendChild(h("div", "m", shortMeta(it) + (spill.length ? " · " + spill.join(" ") : "")));
    b.appendChild(main);
    b._item = it;
    b.dataset.id = it.id;
    var activate;
    if (it.cat === "music") {
      p.appendChild(h("span", "eq", [h("i"), h("i"), h("i")]));
      if (Player.current && Player.current.id === it.id) b.classList.add("playing");
      activate = function () { Player.playFrom(it, b); };
    } else {
      if (HOVER) { b.appendChild(quickView(it)); if (it.trailer) hoverTrailer(b, p, it); }
      activate = function () { openSheet(it, false, b.querySelector(".poster")); };
    }
    b.onclick = activate;      // tugma bosilganda ham, kartochkaning o'zi bosilganda ham ishlaydi
    return b;
  }
  function skeletonCards(n) {
    var out = [];
    for (var i = 0; i < n; i++) {
      var c = h("div", "card", [h("div", "poster sk"), h("div", "t sk", " ")]);
      c.style.pointerEvents = "none";
      out.push(c);
    }
    return out;
  }
  function emptyBox(ic, title, text) {
    var big = h("div", "big", [icon(ic)]);
    return h("div", "empty", [big, h("b", null, title), text]);
  }

  // ───── hero karusel ─────
  var heroTimer = null, heroIdx = 0, heroItems = [], HERO_MS = 6500;
  var heroVis = true;
  function heroView(items) {
    heroItems = items;
    var wrap = h("section", "hero");
    heroVis = true;
    if ("IntersectionObserver" in window) {        // karusel ekrandan chiqsa — avtomatik almashish va animatsiyalar to'xtaydi
      var hio = new IntersectionObserver(function (e) {
        var v = e[e.length - 1].isIntersecting;
        if (v === heroVis) return;
        heroVis = v; wrap.classList.toggle("offscreen", !v);
        if (v) restartHero(); else stopHero();
      }, { threshold: 0.15 });
      hio.observe(wrap);
    }
    wrap.setAttribute("aria-roledescription", "karusel");
    wrap.setAttribute("aria-label", "Yangi qo'shilgan kinolar");
    if (!items.length) {
      var s = h("div", "slide on", [h("div", "bg ph"), h("div", "ph-icon", [icon("film")]), h("div", "shade")]);
      s.appendChild(h("div", "hero-body", [h("h1", "hero-title", "Tez orada"),
        h("div", "hsub", "Yangi kinolar va multfilmlar shu yerda chiqadi")]));
      wrap.appendChild(s);
      return wrap;
    }
    if (items.some(function (x) { return !!(x.bd || x.poster); })) wrap.classList.add("hw");      // butun ekranga yoyiladigan hero (CSS: 99-zzzzz-wide.css)
    items.forEach(function (it, i) {
      var bg = h("div", "bg" + (it.poster ? "" : " ph"));
      if (it.poster) bg.style.backgroundImage = "url('" + posterUrl(it, 720) + "')";
      var s = h("div", "slide" + (i === 0 ? " on" : ""), [bg]);
      s._it = it;
      var wideSrc = bdUrl(it) || posterUrl(it, 0);      // 🖼 avval TMDB keng rasmi; yo'q bo'lsa — posterning o'zi butun enga yoyiladi
      if (wideSrc) {
        var bgw = h("div", "bgw"), pre = new Image();
        if (!it.bd) s.classList.add("pfill");
        pre.onload = function () { bgw.style.backgroundImage = "url('" + wideSrc + "')"; s.classList.add("wide"); };
        pre.onerror = function () {       // keng rasm ochilmasa — poster bilan almashtiramiz
          var alt = it.bd ? posterUrl(it, 0) : null;
          if (!alt) return;
          s.classList.add("pfill");
          var p2 = new Image(); p2.onload = function () { bgw.style.backgroundImage = "url('" + alt + "')"; s.classList.add("wide"); }; p2.src = alt;
        };
        pre.src = wideSrc;
        s.style.setProperty("--hc", hue(it.title || "") % 360);
        s.appendChild(bgw);
      }
      s.setAttribute("aria-hidden", i === 0 ? "false" : "true");
      if (i !== 0) s.inert = true;
      if (it.poster) {   // keng ekranda — o'tkir poster kartasi (orqa fon xira)
        var hp = h("div", "hp");
        var im = new Image(); im.alt = ""; im.decoding = "async"; im.src = posterUrl(it, 720);
        hp.appendChild(im);
        s.appendChild(hp);
      } else {
        s.appendChild(h("div", "ph-icon", [icon(CAT_ICON[it.cat] || "film")]));
      }
      s.appendChild(h("div", "shade"));
      var badges = h("div", "badges");
      badges.appendChild(h("span", "badge", i === 0 ? "YANGI" : "TAVSIYA"));
      if (it.premium) badges.appendChild(h("span", "badge gold", "PREMIUM"));
      if (it.parts > 1) badges.appendChild(h("span", "badge glass", it.seasons > 1 ? it.seasons + " mavsum · " + it.parts + " qism" : it.parts + " qism"));
      var qlt = topQuality(it); if (qlt) badges.appendChild(h("span", "badge glass", qlt));
      var lc = langCode(it); if (lc) badges.appendChild(h("span", "badge glass", lc));
      var meta = metaNode(it);
      var body = h("div", "hero-body", [badges, h("h2", "hero-title", it.title), meta]);
      var rbs = ratingBadges(it);
      if (rbs) body.appendChild(rbs);       // reyting bo'lmasa ratingBadges() null qaytaradi
      body.appendChild(actionRow(it, true));
      s.appendChild(body);
      s.classList.add("tap");          // posterga bosilsa — tafsilot (izoh shu yerda chiqadi)
      s.onclick = function (e) {
        if (e.target.closest("button, a")) return;
        haptic();
        var hpEl = s.querySelector(".hp"), src = hpEl && getComputedStyle(hpEl).display !== "none" ? hpEl : (s.classList.contains("wide") ? null : s.querySelector(".bg:not(.ph)"));      // keng fon rasmidan «uchib chiqish» yo'q — u yashirinib ketardi
        openSheet(it, false, src);
      };
      wrap.appendChild(s);
    });
    if (items.length > 1) {
      var nav = h("div", "hnav");
      items.forEach(function (_, k) {
        var d = h("button", "dot" + (k === 0 ? " on" : ""), [h("i")]);
        d.setAttribute("aria-label", (k + 1) + "-slayd");
        d.onclick = function (e) { e.stopPropagation(); goSlide(k); restartHero(); };
        nav.appendChild(d);
      });
      wrap.appendChild(nav);
      [["l", "chev", -1, "Oldingi"], ["r", "chev", 1, "Keyingi"]].forEach(function (a) {
        var ar = h("button", "harrow " + a[0], [icon(a[1])]);
        ar.setAttribute("aria-label", a[3]);
        ar.onclick = function (e) { e.stopPropagation(); goSlide(heroIdx + a[2]); restartHero(); };
        wrap.appendChild(ar);
      });
      // surish (swipe)
      var x0 = null, y0 = null;
      wrap.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; stopHero(); }, { passive: true });
      wrap.addEventListener("touchend", function (e) {
        if (x0 == null) return;
        var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
        if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) { goSlide(heroIdx + (dx < 0 ? 1 : -1)); haptic(); }
        x0 = null; restartHero();
      }, { passive: true });
      if (HOVER) {   // sichqoncha ustida — to'xtaydi
        wrap.addEventListener("mouseenter", function () { wrap.classList.add("paused"); stopHero(); });
        wrap.addEventListener("mouseleave", function () { wrap.classList.remove("paused"); restartHero(); });
      }
      wrap.addEventListener("keydown", function (e) {
        if (e.key === "ArrowLeft") { goSlide(heroIdx - 1); restartHero(); }
        else if (e.key === "ArrowRight") { goSlide(heroIdx + 1); restartHero(); }
      });
    }
    heroIdx = 0;
    restartHero();
    return wrap;
  }
  function goSlide(i) {
    var slides = document.querySelectorAll(".hero .slide");
    if (!slides.length) return;
    heroIdx = (i + slides.length) % slides.length;
    slides.forEach(function (s, k) {
      s.classList.toggle("on", k === heroIdx);
      s.setAttribute("aria-hidden", k === heroIdx ? "false" : "true");
      s.inert = k !== heroIdx;
    });
    var dots = document.querySelectorAll(".hero .dot");
    dots.forEach(function (d) { d.classList.remove("on"); });
    if (dots[heroIdx]) replayClass(dots[heroIdx], "on");       // progress qaytadan (sahifani majburan qayta hisoblamasdan)
    heroMedia();
  }
  // 🎬 karuselda treyler: faol slaydning kinosida treyler (shorts video) bo'lsa — poster ustida ovozsiz o'ynaydi (Netflix uslubi)
  var HERO_VID_OK = !LITE && !REDUCE && !(navigator.connection && navigator.connection.saveData);
  function heroMedia() {
    var slides = document.querySelectorAll(".hero .slide");
    Array.prototype.forEach.call(slides, function (sl) {
      var v = sl.querySelector("video.hvid"), active = sl.classList.contains("on") && heroVis && !sheetOpen && !document.hidden && current === "home";
      if (!active) { if (v) { try { v.pause(); } catch (e) {} v.classList.remove("on"); } return; }
      var it = sl._it;
      if (!HERO_VID_OK || !it || !it.trailer) return;
      if (!v) {
        v = document.createElement("video");
        v.className = "hvid"; v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true;
        v.setAttribute("playsinline", ""); v.setAttribute("muted", ""); v.preload = "auto";
        v.addEventListener("playing", function () { setTimeout(function () { if (sl.classList.contains("on")) v.classList.add("on"); }, 900); });
        v.addEventListener("error", function () { v.remove(); });
        v.src = "/media/short/" + it.trailer;
        var bgEl = sl.querySelector(".bg");
        if (bgEl && bgEl.nextSibling) sl.insertBefore(v, bgEl.nextSibling); else sl.appendChild(v);
      }
      var pr = v.play(); if (pr && pr.catch) pr.catch(function () {});
    });
  }
  function stopHero() { clearTimeout(heroTimer); heroTimer = null; document.querySelectorAll(".hero video.hvid").forEach(function (v) { try { v.pause(); } catch (e) {} }); }
  function restartHero() {
    stopHero();
    if (heroItems.length < 2 || REDUCE || !heroVis || document.hidden) return;
    var dots = document.querySelectorAll(".hero .dot");
    if (dots[heroIdx]) replayClass(dots[heroIdx], "on");
    heroMedia();
    var curSl = document.querySelectorAll(".hero .slide")[heroIdx];
    var ms = curSl && curSl._it && curSl._it.trailer && HERO_VID_OK ? HERO_MS * 2 : HERO_MS;      // treyler bo'lsa — slayd uzoqroq turadi
    var dts = document.querySelectorAll(".hero .dot");
    if (dts[heroIdx]) dts[heroIdx].style.setProperty("--hd", ms + "ms");
    heroTimer = setTimeout(function () { goSlide(heroIdx + 1); restartHero(); }, ms);
  }

  document.addEventListener("visibilitychange", function () { if (document.hidden) stopHero(); else if (current === "home" && !sheetOpen) restartHero(); });
  function openExternal(url) {
    if (!PUB && tg && tg.openLink) { try { tg.openLink(url); return; } catch (e) {} }
    var a = document.createElement("a");
    a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer";
    document.body.appendChild(a); a.click(); a.remove();
  }
  // ───── ko'rish / saqlash / ulashish tugmalari: kartochka, hero va kino sahifasi bir xil tugmalarni ishlatadi ─────
  function watchButton(it, siteLinked) {
    var hasSite = !!siteLinked;
    var b = h("button", "btn primary" + (it.locked ? " lock" : ""),
      [icon(it.locked ? "lock" : (PUB && it.cat !== "music" ? "send" : "play")),
       it.locked ? "Premium" : (it.cat === "music" ? "Tinglash" : (hasSite ? "Botda ko'rish" : (PUB ? "Telegramda ko'rish" : "Kinoni ko'rish")))]);
    b.onclick = function (e) {
      e.stopPropagation();
      if (it.cat === "music" && !it.locked) { Player.play(it, [it]); closeSheet(); }
      else watch(it, b);
    };
    return b;
  }
  function saveButton(it, cls) {
    var bm = h("button", (cls || "btn sq") + (isSaved(it) ? " on" : ""), [icon("bookmark")]);
    bm.setAttribute("aria-label", "Saqlash");
    bm.onclick = function (e) { e.stopPropagation(); bm.classList.toggle("on", toggleSaved(it)); popBtn(bm); };
    return bm;
  }
  function shareButton(it, cls) {
    var sh = h("button", cls || "btn sq", [icon("share")]);
    sh.setAttribute("aria-label", "Ulashish");
    sh.onclick = function (e) { e.stopPropagation(); share(it); };
    return sh;
  }
  function siteButton(it) {
    var b = h("button", "btn soft site", [icon("globe"), "Saytda ko'rish"]);
    b.onclick = function (e) { e.stopPropagation(); haptic(); rememberWatch(it); openExternal(it.wurl); };
    return b;
  }
  function hasSiteLink(it, hero) { return !!it.wurl && it.cat !== "music" && !it.locked && !hero; }      // 🌐 boshqa saytdagi link (ixtiyoriy)
  function actionRow(it, hero) {
    var row = h("div", "actions");
    var hasSite = hasSiteLink(it, hero);
    row.appendChild(watchButton(it, hasSite));
    if (hasSite) {
      row.classList.add("two");
      row.appendChild(siteButton(it));
    }
    if (it.cat === "music" && !it.locked) {
      var toBot = h("button", "btn sq", [icon("send")]);
      toBot.setAttribute("aria-label", "Botga yuborish");
      toBot.onclick = function (e) { e.stopPropagation(); watch(it, toBot); };
      row.appendChild(toBot);
    }
    if (it.trailer || it.turl) {      // treyler — admin shorts (video) yoki YouTube havolasini qo'shgan bo'lsa
      var tr = h("button", "btn soft", [icon("clap"), "Treyler"]);
      tr.onclick = function (e) { e.stopPropagation(); openTrailer(it); };
      row.appendChild(tr);
    }
    if (hero) {
      var more = h("button", "btn soft", "Batafsil");
      more.onclick = function (e) { e.stopPropagation(); openSheet(it); };
      row.appendChild(more);
    }
    row.appendChild(saveButton(it));
    row.appendChild(shareButton(it));
    return row;
  }

  function glinkRow(it) {
    var b = h("button", "btn soft glink", [icon("tv"), "Qolgan qismlar — guruhda"]);
    b.onclick = function () { haptic(); openLink(it.glink); };
    return h("div", "actions", [b]);
  }
  function openLink(url) {
    if (!PUB && tg && tg.openTelegramLink && /^https:\/\/t\.me\//.test(url)) { try { tg.openTelegramLink(url); return; } catch (e) {} }
    if (PUB && !APP) {            // brauzerda: sayt ochiq qolsin — havola yangi varaqda
      var a = document.createElement("a");
      a.href = url; a.target = "_blank"; a.rel = "noopener";
      document.body.appendChild(a); a.click(); a.remove();
      return;
    }
    window.location.href = url;  // ilovada Telegram ilovasida ochiladi
  }
  function botLink(it) { return "https://t.me/" + me.bot + "?start=" + (it.code < 0 ? "m" + (-it.code) : it.code); }
  function share(it) {
    haptic();
    // sayt havolasi ulashiladi: Telegram/WhatsApp'da poster va nom bilan chiroyli kartochka bo'lib chiqadi
    var link = location.origin + moviePath(it);
    var text = "🎬 " + it.title + " — " + me.brand;
    if (PUB && navigator.share) {
      navigator.share({ title: it.title, text: text, url: link }).catch(function () {});
      return;
    }
    openLink("https://t.me/share/url?url=" + encodeURIComponent(link) + "&text=" + encodeURIComponent(text));
  }
  function randomMovie(btn) {
    haptic("medium");
    if (btn) btn.disabled = true;
    api("/api/random").then(function (d) {
      if (btn) btn.disabled = false;
      if (d.ok && d.item) openSheet(d.item); else toast("😔 Hozircha kinolar yo'q");
    }).catch(function () { if (btn) btn.disabled = false; toast("⚠️ Ulanishda xatolik"); });
  }

