(function () {
  function paint() {
    if (!window.lucide || typeof window.lucide.createIcons !== "function") return;
    window.lucide.createIcons({
      attrs: { "stroke-width": "2", "aria-hidden": "true" },
    });
  }

  paint();
  window.addEventListener("load", paint);
  setTimeout(paint, 400);
  setTimeout(paint, 1600);
})();
