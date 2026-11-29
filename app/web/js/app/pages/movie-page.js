  // ───── 🎬 Kino sahifasi ─────
  // Telefonda ham, kompyuterda ham butun ekranli SAHIFA (oyna emas). Foydalanuvchi shu yerda qaror qiladi: «ko'raman» yoki «chiqib ketaman».
  // Shuning uchun tuzilma bitta: katta muqova → sarlavha → BITTA katta tugma → qolgani (qismlar, treyler, o'xshashlar, izohlar) tartib bilan pastda.
  // Hamma uslublar `pages/movie-page.css` da (.sheet.mp ostida); eski yorliqlar (tab) yo'q — hammasi bitta uzluksiz sahifada.
  var MP_CATS = { movie: 1, serial: 1, cartoon: 1, music: 1 };

  function mpSection(cls, title, nodes, badge) {
    var kids = (nodes || []).filter(Boolean);
    var head = title ? h("div", "mp-h", [h("h2", null, title), badge ? h("em", null, String(badge)) : null]) : null;
    return h("section", "mp-sec" + (cls ? " " + cls : ""), [head].concat(kids).filter(Boolean));
  }

  function mpDetails(it) {
    function drow(label, value) { return value ? h("div", "drow", [h("span", null, label), h("b", null, String(value))]) : null; }
    return h("div", "sdetails", [
      drow("Turi", NAMES[it.cat] || "Kino"), drow("Yili", it.year ? yr(it) : ""), drow("Davomiyligi", fmtDur(it.duration)),
      drow("Davlat", it.country), drow("Til", it.lang), drow("Sifat", it.quality), drow("Yosh cheklovi", it.age ? it.age + "+" : ""),
      drow("IMDb", it.imdb), drow("Qismlar", it.parts > 1 ? (it.seasons > 1 ? it.seasons + " mavsum · " + it.parts + " qism" : it.parts + " qism") : ""),
      drow("Kod", it.code > 0 ? it.code : ""), drow("Ko'rilgan", it.views > 0 ? fmt(it.views) : ""), drow("Qo'shilgan", it.added ? fmtDate(it.added) : "")
    ].filter(Boolean));
  }

  function mpDesc(it) {
    if (!it.desc) return null;
    var box = h("div", "mp-desc"), long = it.desc.length > 220;
    var p = h("p", long ? "clamp" : "", it.desc);
    box.appendChild(p);
    if (long) {
      var tgl = h("button", "more", "Ko'proq");
      tgl.onclick = function () { var c = p.classList.toggle("clamp"); tgl.textContent = c ? "Ko'proq" : "Kamroq"; };
      box.appendChild(tgl);
    }
    return box;
  }

  function mpResume(it) {
    if (!(it.parts > 1 && !guest() && (!PUB || me.tg))) return null;        // 📺 serial: «N-qismdan davom etish» (bot bilan bir xil tarix)
    var box = h("div", "resume-row hidden");
    api("/api/resume?id=" + it.id).then(function (r) {
      if (!r || !r.ok || !r.part || !box.isConnected) return;
      var rb = h("button", "btn resume-btn", [icon("play"), h("span", null, (r.again ? (r.part.label || r.part.no + "-qism") + "ni qayta ko'rish" : (r.part.label || r.part.no + "-qism") + "dan davom etish")),
        h("small", null, r.last + "/" + r.total + " ko'rilgan")]);
      rb.onclick = function () { watch(it, rb, r.part.id); };
      var bar = h("div", "resume-bar", [h("i")]);
      bar.firstChild.style.transform = "scaleX(" + Math.min(1, r.last / Math.max(1, r.total)).toFixed(3) + ")";
      box.replaceChildren(rb, bar);
      box.classList.remove("hidden");
    }).catch(function () {});
    return box;
  }

  // yangi sahifa uchun bo'laklar. Qaytaradi: bo'laklar va keyin to'ldiriladigan joylar (openSheet ularni ishlatadi)
  function moviePage(it, mobile, closeBtn) {
    var music = it.cat === "music", wide = !mobile;
    var hasMain = useMain(it);
    var hasSite = hasSiteLink(it, false);

    // 1) muqova: telefonda poster (kartadan «uchib» keladi), kompyuterda keng rasm (bo'lmasa — xira poster)
    var wideBd = wide && it.bd ? bdUrl(it) : null;
    var bgUrl = wideBd || (it.poster ? posterUrl(it, mobile ? 720 : 360) : null);
    var bg = h("div", "bg" + (it.poster || wideBd ? "" : " ph") + (wideBd ? " bd" : ""));
    if (bgUrl) bg.style.backgroundImage = "url('" + bgUrl + "')";
    var heroKids = [bg, h("div", "sdim")];
    var heroVid = null;
    if (it.trailer && !LITE && !REDUCE && !(navigator.connection && navigator.connection.saveData)) {     // muqova ustida treyler jim o'ynaydi
      heroVid = document.createElement("video");
      heroVid.className = "svid"; heroVid.muted = true; heroVid.defaultMuted = true; heroVid.loop = true; heroVid.playsInline = true;
      heroVid.setAttribute("playsinline", ""); heroVid.setAttribute("muted", ""); heroVid.preload = "auto";
      heroVid.src = "/media/short/" + it.trailer;
      heroVid.addEventListener("playing", function () { setTimeout(function () { heroVid.classList.add("on"); }, 700); });
      heroVid.addEventListener("error", function () { heroVid.remove(); });
      heroKids.splice(1, 0, heroVid);
    }
    heroKids.push(h("div", "mp-shade"));
    var hero = h("div", "mp-hero", heroKids);

    // 2) tepa panel: orqaga (+ telefonda saqlash/ulashish)
    var barKids = [closeBtn, h("span", "mp-bar-title", it.title)];
    if (wide) barKids.push(h("span", "pgbrand", [h("b", null, "MARVARID"), " MEDIA"]));
    else barKids.push(h("span", "mp-bar-end", [saveButton(it, "ibtn glass"), shareButton(it, "ibtn glass")]));
    var bar = h("div", "mp-bar", barKids);

    // 3) sarlavha bloki
    var chips = h("div", "chips");
    chips.appendChild(h("span", "chip cat", NAMES[it.cat] || "Kino"));
    (it.genres || []).slice(0, wide ? 6 : 3).forEach(function (g) { chips.appendChild(h("span", "chip g", gname(g))); });
    if (it.premium) chips.appendChild(h("span", "chip gold", "PREMIUM"));
    var bits = [];
    if (it.year) bits.push(yr(it));
    if (fmtDur(it.duration)) bits.push(fmtDur(it.duration));
    if (it.country) bits.push(it.country);
    if (it.quality) bits.push(it.quality);
    var metaLine = h("div", "smeta", [it.age ? h("span", "agebox", it.age + "+") : null, bits.length ? h("span", null, bits.join(" · ")) : null]);
    var stats = h("div", "stats");
    if (it.views > 0) stats.appendChild(h("span", null, fmt(it.views) + " ko'rilgan"));
    var sc = score(it);
    if (sc !== null) stats.appendChild(h("span", null, sc + "% yoqdi"));
    var info = h("div", "mp-info", [chips, h("h1", "mp-title", it.title), metaLine, ratingBadges(it), stats.childNodes.length ? stats : null]);
    var mpd = mpDesc(it); if (wide && mpd) info.appendChild(mpd);      // kompyuterda: tavsif va tugmalar sarlavha yonida (posterning o'ngida)

    // 4) BITTA katta tugma + yordamchi tugmalar
    var primary = watchButton(it, hasSite);
    var hint = it.locked ? "Bu kontent Premium a'zolar uchun. Bot chatida Premium olish tugmasi chiqadi."
      : music ? "«Tinglash» — shu yerning o'zida eshitasiz. Yonidagi tugma qo'shiqni Telegram botga yuboradi."
      : PUB ? "Bot kinoni to'g'ridan-to'g'ri Telegram chatingizga yuboradi."
      : "Bot kinoni shu chatga yuboradi.";
    var ctaKids = [primary];
    if (music && !it.locked) {
      var toBot = h("button", "btn sq", [icon("send")]);
      toBot.setAttribute("aria-label", "Botga yuborish");
      toBot.onclick = function (e) { e.stopPropagation(); watch(it, toBot); };
      ctaKids.push(toBot);
    }
    var ctaRow = h("div", "mp-cta-row" + (ctaKids.length > 1 ? " two" : ""), ctaKids);
    var tools = h("div", "mp-tools");
    if (hasSite) tools.appendChild(siteButton(it));
    if (it.trailer || it.turl) {
      var trb = h("button", "btn soft", [icon("clap"), "Treyler"]);
      trb.onclick = function (e) { e.stopPropagation(); haptic(); openTrailer(it); };
      tools.appendChild(trb);
    }
    var tg2 = togetherBtn(it); if (tg2) tools.appendChild(tg2);
    var lb2 = listBtn(it); if (lb2) tools.appendChild(lb2);
    if (wide) { tools.appendChild(saveButton(it, "btn soft sq")); tools.appendChild(shareButton(it, "btn soft sq")); }
    var cta = h("div", "mp-cta", [ctaRow, h("p", "mp-hint", hint), tools.childNodes.length ? tools : null, mpResume(it)]);
    if (it.glink) cta.appendChild(glinkRow(it));
    if (me.admin) cta.appendChild(adminBar(it));

    // 5) tartibli bo'limlar: qismlar → treyler → aktyorlar → o'xshashlar → izohlar
    var main = [];
    if (!wide) main.push(mpDesc(it));
    if (it.parts > 1 && !music) main.push(mpSection("mp-eps", "", [episodesSection(it)]));
    if (it.trailer || it.turl) {
      var tpic = h("div", "mp-tpic");
      var tUrl = it.bd ? bdUrl(it) : (it.poster ? posterUrl(it, 720) : null);
      if (tUrl) tpic.style.backgroundImage = "url('" + tUrl + "')";
      var tb = h("button", "mp-trailer", [tpic, h("span", "play", [icon("play")]), h("b", null, "Treylerni ko'rish")]);
      tb.onclick = function () { haptic(); openTrailer(it); };
      main.push(mpSection("", "Treyler", [tb]));
    }
    var xtra = music ? null : h("div", "xtra");
    var similar = music ? null : h("div", "similar");
    var also = music ? null : h("div", "similar");
    if (xtra) main.push(xtra);
    if (similar) main.push(similar);
    if (also) main.push(also);
    if (!music) main.push(it.locked ? null : mpSection("mp-rate", "", [rateRow(it)]));
    if (!music) main.push(mpSection("mp-cm", "", [commentsSection(it)]));      // izohlar sahifa pastiga yaqinlashganda yuklanadi (ochilish tez)
    var details = mpDetails(it);
    var detailsSec = mpSection("mp-det", "Ma'lumot", [details]);
    if (!wide) main.push(detailsSec);

    var head = h("div", "mp-head", wide ? [h("div", "mp-poster", [posterNode(it, 720)]), info] : [info]);
    if (wide) info.appendChild(cta);
    var body = h("div", "mp-body", [h("div", "stint"), head, wide ? null : cta,
      h("div", "mp-cols", [h("div", "mp-main", main.filter(Boolean)), wide ? h("aside", "mp-side", [detailsSec]) : null].filter(Boolean))].filter(Boolean));
    var parts = [bar, hero, body];
    var sticky = (hasMain || music || wide) ? null : stickyBar(it, ctaRow);
    if (sticky) parts.push(sticky);
    return { parts: parts, hasMain: hasMain, hero: hero, similar: similar, also: also, xtra: xtra, details: details, heroVid: heroVid };
  }

  // pastga aylantirganda tepa panel quyuq fonga o'tadi va kino nomi chiqadi (tugmalar matn ustiga tushib qolmasin)
  (function () {
    var s = $("sheet"), raf = 0;
    s.addEventListener("scroll", function () {
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0;
        var b = s.querySelector(".mp-bar");
        if (b) b.classList.toggle("solid", s.scrollTop > (innerWidth < 900 ? 280 : 9999));
      });
    }, { passive: true });
  })();
