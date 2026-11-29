  // ───── 🎭 Bo'lim hero'si: Kino, Serial, Multik, Musiqa sahifalarining o'z rangi va xarakteri ─────
  // Pastki dok / chap paneldagi bo'lim rangi (--sec-*) sahifa ichiga ham o'tadi: sarlavha bloki, bezak va poster «yelpig'ichi».
  // Bezak faqat CSS (data-sec bo'yicha): kino — plyonka teshiklari, serial — qism chiziqlari, multik — pufakchalar, musiqa — ekvalayzer.
  var SEC_HERO = {
    movie: { icon: "film", eyebrow: "Kino zali" }, serial: { icon: "tv", eyebrow: "Seriallar olami" },
    cartoon: { icon: "smile", eyebrow: "Multik dunyosi" }, music: { icon: "music", eyebrow: "Musiqa xonasi" }, video: { icon: "grid", eyebrow: "To'liq katalog" }
  };
  function sectionHero(cat, title, count) {
    var cfg = SEC_HERO[cat] || SEC_HERO.video;
    var fan = h("div", "sh-fan");
    var countEl = h("span", "sh-count", count || "");
    var box = h("section", "sh", [
      h("div", "sh-deco"),
      h("div", "sh-text", [
        h("span", "sh-eyebrow", [icon(cfg.icon), cfg.eyebrow]),
        h("h1", null, title),
        TAGLINE[cat] ? h("p", "sh-tag", TAGLINE[cat]) : null,
        countEl
      ]),
      fan
    ]);
    box.dataset.cat = cat;
    return {
      node: box,
      setCount: function (t) { countEl.textContent = t || ""; countEl.classList.toggle("hidden", !t); },
      setItems: function (items) {        // birinchi 3 ta kinoning posteri: yelpig'ich
        fan.replaceChildren();
        (items || []).filter(function (x) { return x.poster; }).slice(0, 3).forEach(function (it, i) {
          var p = h("span", "sh-p p" + i); p.style.backgroundImage = "url('" + posterUrl(it, 360) + "')"; fan.appendChild(p);
        });
        box.classList.toggle("has-fan", fan.childNodes.length > 0);
      }
    };
  }
