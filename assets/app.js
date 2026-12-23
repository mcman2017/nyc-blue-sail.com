/* nyc-blue-sail.com. Small enhancements only; every page reads fine without this file. */
(function () {
  "use strict";
  var root = document.documentElement;

  /* ---- theme toggle: light or dark, remembered in this browser only */
  var themeBtn = document.getElementById("theme");
  function currentTheme() {
    var set = root.getAttribute("data-theme");
    if (set) return set;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function labelTheme() {
    var next = currentTheme() === "dark" ? "Light" : "Dark";
    themeBtn.textContent = next;
    themeBtn.setAttribute("aria-label", "Switch to the " + next.toLowerCase() + " theme");
  }
  if (themeBtn) {
    themeBtn.hidden = false;
    labelTheme();
    themeBtn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* not remembered, still applied */ }
      labelTheme();
    });
  }

  /* ---- deploy stamp: the server writes /deploy.json when it switches releases */
  var deployed = document.querySelectorAll("[data-deploy]");
  if (deployed.length && window.fetch) {
    var fmt = function (iso) {
      var d = new Date(iso);
      if (isNaN(d.getTime())) return null;
      var day = d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
      var time = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC" });
      return day + " at " + time + " UTC";
    };
    window.fetch("/deploy.json", { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (info) {
        var text = info && info.deployed_at ? fmt(info.deployed_at) : null;
        if (!text) return;
        Array.prototype.forEach.call(deployed, function (node) {
          var t = node.querySelector("[data-deploy-time]");
          if (!t) return;
          t.setAttribute("datetime", info.deployed_at);
          t.textContent = text;
          node.hidden = false;
        });
      })
      .catch(function () { /* the stamp is a nicety; the page is complete without it */ });
  }
})();
