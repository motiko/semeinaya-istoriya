(function () {
  var KEY = "site-lang";

  function apply(lang) {
    if (lang !== "en" && lang !== "he") lang = "ru";
    var root = document.documentElement;
    root.lang = lang;
    root.dir = lang === "he" ? "rtl" : "ltr";
    try { localStorage.setItem(KEY, lang); } catch (e) {}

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
    document.querySelectorAll("nav[data-ru], .lang-switch[data-ru]").forEach(function (el) {
      var label = el.getAttribute("data-" + lang);
      if (label) el.setAttribute("aria-label", label);
    });
    document.querySelectorAll("img[data-alt-ru]").forEach(function (img) {
      var alt = img.getAttribute("data-alt-" + lang);
      if (alt) img.setAttribute("alt", alt);
    });
    document.querySelectorAll(".lang-switch button").forEach(function (button) {
      button.setAttribute("aria-pressed", button.getAttribute("data-lang") === lang ? "true" : "false");
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var lang = document.documentElement.lang;
    apply(lang === "en" || lang === "he" ? lang : "ru");
    var nav = document.querySelector("header nav");
    var current = nav && nav.querySelector('a[aria-current="page"]');
    if (current) {
      var a = current.getBoundingClientRect(), box = nav.getBoundingClientRect();
      nav.scrollLeft += a.left + a.width / 2 - (box.left + box.width / 2);
    }
    document.querySelectorAll(".lang-switch button").forEach(function (button) {
      button.addEventListener("click", function () {
        apply(button.getAttribute("data-lang"));
      });
    });
  });
})();
