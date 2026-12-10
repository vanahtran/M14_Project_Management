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

  async function currentUser() {
    try {
      const session = await global.M14Auth.me();
      return session?.user || null;
    } catch {
      return null;
    }
  }

  document.addEventListener("click", async (event) => {
    const link = event.target?.closest?.("a[data-m14-home]");
    if (!link || event.defaultPrevented || event.button !== 0
        || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey
        || link.hasAttribute("download")
        || (link.target && link.target !== "_self")) return;
    event.preventDefault();
    const user = await currentUser();
    update(user);
    global.location.assign(user ? "/index.html#/cases" : "/home.html");
  });

  document.addEventListener("DOMContentLoaded", async () => {
    if (!document.body.hasAttribute("data-m14-home-session")) return;
    update(await currentUser());
  });
})(window);
