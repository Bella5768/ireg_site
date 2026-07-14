/* ============================================================
   IREG - JavaScript principal (front-office)
   ============================================================ */
(function () {
  "use strict";

  // Marque le lien de navigation actif selon l'URL courante
  const currentPath = window.location.pathname;
  document.querySelectorAll(".navbar .nav-link").forEach((link) => {
    const href = link.getAttribute("href");
    if (!href || href === "/") return;
    if (currentPath.indexOf(href) !== -1) {
      link.classList.add("active");
      link.setAttribute("aria-current", "page");
    }
  });

  // Smooth scroll pour les ancres internes
  document.querySelectorAll('a[href^="#"]').forEach((a) => {
    a.addEventListener("click", function (e) {
      const id = this.getAttribute("href");
      if (id.length <= 1) return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
})();
