  // ───── 📺 Qismlar: mavsum tanlash + qism kartalari. Qism bosilsa — aynan shu qism botga (chatga) yuboriladi ─────
  function epPad(n) { return n < 10 ? "0" + n : String(n); }
  function epSend(it, p, card) {
    haptic("medium");
    card.classList.add("sending");
    setTimeout(function () { card.classList.remove("sending"); }, 1700);
    watch(it, document.createElement("button"), p.id);          // watch() natijani (toast, botni ochish) o'zi ko'rsatadi
  }
  function episodesSection(it) {
    var wrap = h("div", "epsec");
    var skel = [];
    for (var k = 0; k < 8; k++) skel.push(h("div", "ep sk", [h("span", "epthumb"), h("span", "epinfo", [h("b", null, " ")])]));
    wrap.appendChild(h("div", "eps", skel));
    api("/api/parts?id=" + it.id).then(function (d) {
      if (!d || !d.ok || !d.parts || !d.parts.length) {
        wrap.replaceChildren(h("div", "epempty", "Qismlar hozircha topilmadi."));
        return;
      }
      build(d);
    }).catch(function () { wrap.replaceChildren(h("div", "epempty", "⚠️ Qismlarni yuklab bo'lmadi. Internetni tekshiring.")); });

    function build(d) {
      var by = {}, seaList = d.seasons.map(function (s) { return s.n; });
      d.parts.forEach(function (p) { (by[p.season] = by[p.season] || []).push(p); });
      var lastNo = d.last || 0;
      var nextPart = lastNo ? (d.parts.filter(function (p) { return p.no > lastNo; })[0] || null) : null;
      var lastPart = lastNo ? d.parts.filter(function (p) { return p.no === lastNo; })[0] : null;
      var cur = (nextPart || lastPart || d.parts[0]).season;
      var seen = lastNo ? d.parts.filter(function (p) { return p.no <= lastNo; }).length : 0;

      var stLabel = d.status === "ongoing" ? "Davom etmoqda" : d.status === "ended" ? "Tugagan" : "";
      var head = h("div", "ephead", [
        h("div", "epttl", [h("h3", null, "Qismlar"),
          h("span", null, (d.multi ? seaList.length + " mavsum · " : "") + d.parts.length + " qism"),
          stLabel ? h("span", "epstat " + d.status, stLabel) : null]),
        seen ? h("div", "epprog", [h("span", null, seen + " / " + d.parts.length + " ko'rilgan"),
          h("div", "epbar", [h("i")])]) : null]);
      if (seen) head.querySelector(".epbar i").style.transform = "scaleX(" + Math.min(1, seen / d.parts.length).toFixed(3) + ")";
      var pills = null, grid = h("div", "eps"), ranges = h("div", "eprange"), jump = null, grpIdx = null;
      var GROUP = 10;
      var hint = h("p", "epnote", it.locked ? "Bu serial Premium a'zolar uchun — qism bosilsa, bot Premium olish tugmasini chiqaradi."
        : "Qism ustiga bosing — bot aynan shu qismni chatga yuboradi.");

      function paintPills() {
        if (!pills) return;
        Array.prototype.forEach.call(pills.children, function (b) { b.classList.toggle("on", +b.dataset.n === cur); });
      }
      // 📚 Qismlar ko'p bo'lsa (11+) — 10 tadan guruhlar: 1–10, 11–20 …; mavsum o'zgarganda/qism tanlanganda mos guruh ochiladi
      function groupOf(list, p) { var i = list.indexOf(p); return i < 0 ? 0 : Math.floor(i / GROUP); }
      function paintRanges() {
        var list = by[cur] || [], n = Math.ceil(list.length / GROUP);
        if (n < 2) { ranges.replaceChildren(); ranges.hidden = true; return; }
        ranges.hidden = false;
        var kids = [];
        for (var g = 0; g < n; g++) {
          (function (g) {
            var a = list[g * GROUP], z = list[Math.min(list.length, (g + 1) * GROUP) - 1];
            var seenHere = lastNo && list.slice(g * GROUP, (g + 1) * GROUP).every(function (p) { return p.no <= lastNo; });
            var b = h("button", "rg" + (g === grpIdx ? " on" : "") + (seenHere ? " done" : ""), a.ep === z.ep ? String(a.ep) : a.ep + "–" + z.ep);
            b.type = "button";
            b.onclick = function () { if (grpIdx === g) return; haptic(); grpIdx = g; paintRanges(); paintGrid(); };
            kids.push(b);
          })(g);
        }
        ranges.replaceChildren.apply(ranges, kids);
        var on = ranges.querySelector(".on");
        if (on) ranges.scrollLeft = Math.max(0, on.offsetLeft - 16);
      }
      function paintGrid() {
        var all = by[cur] || [], list = all;
        if (all.length > GROUP) {
          if (grpIdx === null) {            // birinchi ochilganda: «keyingi» qism turgan guruh (yoki boshidan)
            var anchor = (nextPart && nextPart.season === cur) ? nextPart : (lastPart && lastPart.season === cur ? lastPart : null);
            grpIdx = anchor ? groupOf(all, anchor) : 0;
            paintRanges();
          }
          list = all.slice(grpIdx * GROUP, (grpIdx + 1) * GROUP);
        }
        grid.className = "eps";
        grid.replaceChildren.apply(grid, list.map(function (p, i) { return epCard(p, i, false); }));
      }
      // 🔎 «Qismga o'tish»: raqam yozilsa, shu qism guruhi ochiladi va qism ajratib ko'rsatiladi (qism avtomatik yuborilmaydi)
      function goTo(n) {
        var list = by[cur] || [];
        var p = list.filter(function (x) { return x.ep === n; })[0];
        if (!p) { toast("⚠️ " + cur + "-mavsumda " + n + "-qism yo'q (1–" + (list[list.length - 1] ? list[list.length - 1].ep : 0) + ")"); return; }
        haptic();
        grpIdx = groupOf(list, p); paintRanges(); paintGrid();
        var el = Array.prototype.filter.call(grid.children, function (c) { return c.dataset.pid === String(p.id); })[0];
        if (el) {
          el.classList.add("flash");
          setTimeout(function () { el.classList.remove("flash"); }, 1800);
          if (el.scrollIntoView) el.scrollIntoView({ block: "center", behavior: "smooth" });
        }
      }
      if (d.parts.length > 12) {
        var inp = h("input"); inp.type = "number"; inp.inputMode = "numeric"; inp.min = "1"; inp.placeholder = "Qism raqami";
        inp.setAttribute("aria-label", "Qismga o'tish"); inp.setAttribute("enterkeyhint", "go");
        var go = h("button", "epgo", "O'tish"); go.type = "button";
        var run = function () { var n = parseInt(inp.value, 10); if (n > 0) { goTo(n); inp.blur(); } else toast("Qism raqamini yozing"); };
        go.onclick = run;
        inp.onkeydown = function (e) { if (e.key === "Enter") { e.preventDefault(); run(); } };
        jump = h("div", "epjump", [h("span", null, "Qismga o'tish"), inp, go]);
        if (nextPart) {
          var cont = h("button", "epgo soft", (lastNo ? "Davom etish: " : "Boshlash: ") + (d.multi ? nextPart.season + "-mavsum " : "") + nextPart.ep + "-qism");
          cont.type = "button";
          cont.onclick = function () { cur = nextPart.season; grpIdx = null; paintPills(); paintGrid(); goTo(nextPart.ep); };
          jump.appendChild(cont);
        }
      }
      function epCard(p, i, dense) {
        var isSeen = lastNo && p.no <= lastNo, isNext = nextPart && nextPart.id === p.id;
        var label = p.title || (p.ep + "-qism");
        var b = h("button", "ep" + (isSeen ? " seen" : "") + (isNext ? " next" : "") + (it.locked ? " lock" : ""));
        b.type = "button";
        b.dataset.pid = String(p.id);
        b.style.setProperty("--i", Math.min(i, 14));
        b.setAttribute("aria-label", it.title + " — " + label);
        b.title = label;
        if (dense) {
          b.appendChild(h("span", "epn", String(p.ep)));
          if (isSeen) b.appendChild(h("i", "epdot", [icon("check")]));
          else if (it.locked) b.appendChild(h("i", "epdot lk", [icon("lock")]));
        } else {
          var th = h("span", "epthumb"), u = posterUrl(it, 360);
          if (u) { th.style.backgroundImage = "url('" + u + "')"; th.style.backgroundPosition = "center " + (6 + (i * 23) % 58) + "%"; }
          else th.style.background = "linear-gradient(135deg, hsl(" + (24 + hue(it.title || "") % 22) + ",45%,30%), #14110c)";
          th.appendChild(h("span", "epno", epPad(p.ep)));
          if (isNext) th.appendChild(h("span", "epchip", lastNo ? "KEYINGI" : "BOSHLASH"));
          else if (isSeen) th.appendChild(h("span", "epchip done", [icon("check"), "Ko'rilgan"]));
          th.appendChild(h("span", "epplay", [icon(it.locked ? "lock" : "play")]));
          b.appendChild(th);
          b.appendChild(h("span", "epinfo", [h("b", null, label),
            h("em", null, [fmtDur(p.dur), d.multi ? p.season + "-mavsum" : ""].filter(Boolean).join(" · ") || "Ko'rish")]));
        }
        b.onclick = function () { epSend(it, p, b); };
        return b;
      }
      if (d.multi) {
        pills = h("div", "epsea");
        seaList.forEach(function (n) {
          var cnt = d.seasons.filter(function (x) { return x.n === n; })[0].count;
          var pb = h("button", "sp", [n + "-mavsum", h("em", null, String(cnt))]);
          pb.type = "button"; pb.dataset.n = n;
          pb.onclick = function () { if (cur === n) return; haptic(); cur = n; grpIdx = null; paintPills(); paintRanges(); paintGrid(); };
          pills.appendChild(pb);
        });
      }
      paintPills(); paintGrid(); paintRanges();
      wrap.replaceChildren.apply(wrap, [head, jump, pills, ranges, grid, hint].filter(Boolean));
      var onEl = pills && pills.querySelector(".on");
      if (onEl && pills) pills.scrollLeft = Math.max(0, onEl.offsetLeft - 16);
    }
    return wrap;
  }
