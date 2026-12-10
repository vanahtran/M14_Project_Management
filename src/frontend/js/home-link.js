/** Keep the M14 home link aligned with the authenticated session. */
(function (global) {
  "use strict";

  function update(user) {
    const signedIn = Boolean(user);
    const href = signedIn ? "/index.html#/cases" : "/home.html";
    document.querySelectorAll("[data-m14-home]").forEach((link) => {
      link.setAttribute("href", href);
      if (link.hasAttribute("data-m14-home-label")) {
        link.textContent = signedIn ? "Trang quản lý" : "Trang chủ";
      } else {
        link.setAttribute("aria-label", signedIn ? "M14 — về trang quản lý" : "M14 — về trang chủ");
      }
    });
  }

  global.M14HomeLink = Object.freeze({ update });

  document.addEventListener("DOMContentLoaded", async () => {
    if (!document.body.hasAttribute("data-m14-home-session")) return;
    try {
      const session = await global.M14Auth.me();
      update(session?.user || null);
    } catch {
      update(null);
    }
  });
})(window);
