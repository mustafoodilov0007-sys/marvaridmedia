  // ───── 🎯 «Nima ko'raman?»: kim bilan → kayfiyat → vaqt (3 bosish) → 6 ta mos kino. Yozish shart emas ─────
  var PICK_STEPS = [
    { key: "who", q: "Kim bilan ko'rasiz?", opts: [["alone", "🧍", "Yolg'iz"], ["couple", "💑", "Juftim bilan"], ["family", "👨‍👩‍👧", "Oila bilan"], ["friends", "🎉", "Do'stlar bilan"]] },
    { key: "mood", q: "Kayfiyatingiz qanday?", opts: [["laugh", "😂", "Kulgi"], ["thrill", "🔪", "Hayajon"], ["cry", "😢", "Yig'lagim keladi"], ["inspire", "💪", "Ilhom"], ["scary", "😱", "Qo'rqinchli"], ["action", "💥", "Jang va harakat"], ["relax", "😌", "Yengil dam olish"]] },
    { key: "time", q: "Qancha vaqtingiz bor?", opts: [["short", "⏱", "~1 soat"], ["night", "🌙", "Bir kechaga"], ["binge", "📺", "Bir necha kunga (serial)"]] }
  ];
  function renderPick(view, my, pre) {
    var sel = Object.assign({ who: "", mood: "", time: "" }, pre || {});
    var seed = Math.floor(Math.random() * 90000) + 1, page = 0;
    var page$ = h("div", "page pick");
    view.replaceChildren(page$);

    function labelOf(step, key) {
      var o = step.opts.filter(function (x) { return x[0] === key; })[0];
      return o ? o[1] + " " + o[2] : "";
    }
    function wizard(i) {
      if (i >= PICK_STEPS.length) return results();
      var st = PICK_STEPS[i];
      var dots = h("div", "pkdots", PICK_STEPS.map(function (_, k) { return h("i", k < i ? "done" : k === i ? "on" : ""); }));
      var grid = h("div", "pkopts" + (st.opts.length > 4 ? " many" : ""));
      st.opts.forEach(function (o) {
        var b = h("button", "pkopt" + (sel[st.key] === o[0] ? " on" : ""), [h("span", "pkico", o[1]), h("b", null, o[2])]);
        b.type = "button";
        b.onclick = function () { haptic(); sel[st.key] = o[0]; wizard(i + 1); };
        grid.appendChild(b);
      });
      var nav = h("div", "pknav");
      if (i > 0) { var back = h("button", "btn soft", "← Orqaga"); back.type = "button"; back.onclick = function () { haptic(); wizard(i - 1); }; nav.appendChild(back); }
      var skip = h("button", "btn soft", "Farqi yo'q"); skip.type = "button";
      skip.onclick = function () { haptic(); sel[st.key] = ""; wizard(i + 1); };
      nav.appendChild(skip);
      var kids = [h("h1", null, "🎯 Nima ko'raman?"), h("p", "lead", "3 ta savol — yozmasdan kino topamiz"), dots, h("h2", "pkq", st.q), grid, nav];
      page$.replaceChildren.apply(page$, kids);
      window.scrollTo(0, 0);
    }
    function results() {
      var chips = h("div", "pkchips", PICK_STEPS.map(function (st) {
        var b = h("button", "pkchip", labelOf(st, sel[st.key]) || "Farqi yo'q ✎"); b.type = "button";
        b.onclick = function () { haptic(); wizard(PICK_STEPS.indexOf(st)); };
        return b;
      }));
      var grid = h("div", "grid foryou", skeletonCards(6));
      var note = h("p", "pknote hidden");
      var more = h("button", "loadmore hidden", "🔄 Boshqa variantlar");
      var again = h("button", "btn soft pkagain", "↺ Qaytadan tanlash");
      more.type = "button"; again.type = "button";
      page$.replaceChildren(h("h1", null, "🎯 Sizga mos kinolar"), chips, note, grid, more, again);
      function load() {
        var q = "who=" + sel.who + "&mood=" + sel.mood + "&time=" + sel.time + "&seed=" + seed + "&page=" + page;
        api("/api/pick?" + q).then(function (d) {
          if (my !== reqId) return;
          if (!d || !d.ok) return renderError(view, (d && d.reason) || "network");
          grid.replaceChildren();
          if (!d.items.length) {
            grid.replaceWith(emptyBox("film", "Hozircha mos kino topilmadi", "Boshqa kayfiyat yoki vaqtni tanlab ko'ring."));
            more.classList.add("hidden");
            return;
          }
          note.classList.toggle("hidden", !d.relaxed);
          if (d.relaxed) note.textContent = "Aynan shunday kino kam — eng yaqinlarini ko'rsatdik";
          d.items.forEach(function (it) {
            var c = card(it);
            if (it.why) { var w = h("div", "why", it.why); var m = c.querySelector(".cmain"); (m || c).appendChild(w); }
            grid.appendChild(c);
          });
          more.classList.toggle("hidden", !(d.more || d.wrapped));
          more.textContent = d.more ? "🔄 Boshqa variantlar" : "🔄 Yangi tanlov";
          more.onclick = function () {
            haptic();
            if (d.more) page++; else { page = 0; seed = Math.floor(Math.random() * 90000) + 1; }
            grid.replaceChildren.apply(grid, skeletonCards(6));
            load();
          };
        }).catch(function () { if (my === reqId) renderError(view, "network"); });
      }
      again.onclick = function () { haptic(); sel = { who: "", mood: "", time: "" }; page = 0; wizard(0); };
      load();
    }
    wizard(sel.who || sel.mood || sel.time ? PICK_STEPS.length : 0);
  }
