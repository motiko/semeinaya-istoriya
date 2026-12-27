// Памятные даты: ближайший день каждой даты по еврейскому календарю, блок «Ближайшие» и выбор семьи.
(function () {
  function leap(y) { return (7 * y + 1) % 19 < 7; }
  function elapsed(y) {
    var m = Math.floor((235 * y - 234) / 19);
    var d = 29 * m + Math.floor((12084 + 13753 * m) / 25920);
    return (3 * (d + 1)) % 7 < 3 ? d + 1 : d;
  }
  // Номер дня 1 тишрея; 719163 — это 1 января 1970 года
  function newYear(y) {
    var a = elapsed(y - 1), b = elapsed(y), c = elapsed(y + 1);
    return b - 1373427 + (c - b === 356 ? 2 : b - a === 382 ? 1 : 0);
  }
  function dayOf(y, month, d) {
    var n = newYear(y + 1) - newYear(y), long = leap(y);
    var len = [["1", 30], ["2", n % 10 === 5 ? 30 : 29], ["3", n % 10 === 3 ? 29 : 30], ["4", 29], ["5", 30]]
      .concat(long ? [["6a", 30], ["6b", 29]] : [["6", 29]])
      .concat([["7", 30], ["8", 29], ["9", 30], ["10", 29], ["11", 30], ["12", 29]]);
    var at = newYear(y);
    for (var i = 0; i < len.length; i++) {
      // 30-го числа в месяце может не быть: тогда это 1-е следующего
      if (len[i][0] === month) return at + d - 1;
      at += len[i][1];
    }
  }
  function monthIn(y, month, kind) {
    if (month.charAt(0) !== "6") return month;
    if (!leap(y)) return "6";
    return month === "6" ? (kind === "s" ? "6a" : "6b") : month;
  }

  var now = new Date();
  var today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000 + 719163;
  var year = now.getFullYear() + 3760;
  var words = {
    ru: { locale: "ru-RU", next: "Ближайший день: ", today: "сегодня", tomorrow: "завтра" },
    en: { locale: "en-GB", next: "Next: ", today: "today", tomorrow: "tomorrow" },
    he: { locale: "he-IL", next: "המועד הקרוב: ", today: "היום", tomorrow: "מחר" }
  };

  function label(el, day, short) {
    el.textContent = "";
    Object.keys(words).forEach(function (lang) {
      var w = words[lang], span = document.createElement("span");
      var text = new Date((day - 719163) * 86400000).toLocaleDateString(w.locale,
        { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
      if (day - today < 2) text = (day === today ? w.today : w.tomorrow) + ", " + text;
      span.className = "l-" + lang;
      span.textContent = (short ? "" : w.next) + text;
      el.appendChild(span);
    });
  }

  var rows = [].slice.call(document.querySelectorAll(".month li")).map(function (li) {
    var day = 0;
    for (var y = year; !(day >= today); y++) {
      day = dayOf(y, monthIn(y, li.dataset.m, li.dataset.kind), +li.dataset.d);
    }
    var next = li.querySelector(".next");
    label(next, day);
    next.hidden = false;
    return { li: li, day: day, fams: li.dataset.fam.split(" ") };
  });
  var byDay = rows.slice().sort(function (a, b) { return a.day - b.day; });
  var soon = document.getElementById("soon"), list = soon.querySelector("ul");
  var filter = document.getElementById("date-filter");

  function show(fam) {
    if (!filter.querySelector('[data-show="' + fam + '"]')) fam = "";
    function fits(r) { return !fam || r.fams.indexOf(fam) >= 0; }
    rows.forEach(function (r) { r.li.hidden = !fits(r); });
    document.querySelectorAll(".month").forEach(function (m) { m.hidden = !m.querySelector("li:not([hidden])"); });
    filter.querySelectorAll("button").forEach(function (b) {
      b.setAttribute("aria-pressed", b.dataset.show === fam ? "true" : "false");
    });
    list.textContent = "";
    byDay.filter(fits).slice(0, 5).forEach(function (r) {
      var li = document.createElement("li"), box = document.createElement("div"), when = document.createElement("p");
      li.appendChild(r.li.querySelector(".hd").cloneNode(true));
      box.appendChild(r.li.querySelector("div p").cloneNode(true));
      when.className = "person-meta";
      label(when, r.day, true);
      box.appendChild(when);
      li.appendChild(box);
      list.appendChild(li);
    });
  }

  function fromHash() { return ["eisurovich", "korets", "fleitman", "dreiden"].indexOf(location.hash.slice(1)) < 0 ? "" : location.hash.slice(1); }
  filter.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    history.replaceState(null, "", b.dataset.show ? "#" + b.dataset.show : location.pathname);
    show(b.dataset.show);
  });
  window.addEventListener("hashchange", function () { if (fromHash() || !location.hash) show(fromHash()); });
  show(fromHash());
  soon.hidden = filter.hidden = false;
})();
