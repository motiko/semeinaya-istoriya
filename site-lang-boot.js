(function () {
  var lang = "ru";
  try {
    var stored = localStorage.getItem("site-lang");
    if (stored === "en" || stored === "he" || stored === "ru") lang = stored;
  } catch (e) {}
  var root = document.documentElement;
  root.lang = lang;
  root.dir = lang === "he" ? "rtl" : "ltr";
  var title = document.querySelector("title");
  if (title) {
    var next = title.getAttribute("data-" + lang);
    if (next) title.textContent = next;
  }
  var meta = document.querySelector('meta[name="description"]');
  if (meta) {
    var desc = meta.getAttribute("data-" + lang);
    if (desc) meta.setAttribute("content", desc);
  }
})();
