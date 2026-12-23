/* Runs before first paint so a saved theme never flashes. Nothing leaves the browser. */
(function () {
  var root = document.documentElement;
  root.classList.add("js");
  try {
    var saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (e) { /* storage can be blocked; the system setting still applies */ }
})();
