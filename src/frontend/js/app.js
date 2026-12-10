/**
 * M14 App Bootstrap & Hash Router (T08)
 */
(function (global) {
  const state = {
    filters: global.M14Search
      ? global.M14Search.createDefaultFilters()
      : { q: "", project: "all", tag: "all", status: "all", version: "all" },
  };
  let imageReturnFocus = null;

  function getElements() {
    return {
      app: document.getElementById("app"),
      navLinks: document.querySelectorAll(".nav-link"),
      modal: document.getElementById("image-modal"),
      modalImg: document.getElementById("modal-img"),
      modalCaption: document.getElementById("modal-caption"),
      modalClose: document.getElementById("modal-close"),
      modalBackdrop: document.getElementById("modal-backdrop"),
      modeBadge: document.getElementById("mode-badge"),
      mockBanner: document.getElementById("mock-banner"),
      resetMockBtn: document.getElementById("btn-reset-mock"),
    };
  }

  function updateActiveNav(routeKey) {
    document.querySelectorAll(".nav-link").forEach((link) => {
      const active = link.dataset.route === routeKey;
      link.classList.toggle("active", active);
      if (active) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
  }

  function openImageModal(src, caption) {
    imageReturnFocus = document.activeElement;
    const { modal, modalImg, modalCaption } = getElements();
    modalImg.src = src;
    modalCaption.textContent = caption || "";
    modal.classList.remove("hidden");
    getElements().modalClose.focus();
  }

  function closeImageModal() {
    const { modal, modalImg } = getElements();
    if (modal.classList.contains("hidden")) return;
    modal.classList.add("hidden");
    modalImg.src = "";
    imageReturnFocus?.focus();
  }

  async function renderRoute() {
    closeImageModal();
    const { app } = getElements();
    const hash = global.location.hash || "#/cases";

    if (hash === "#/cases/new") {
      updateActiveNav("create");
      global.M14Cases.renderCreateCase(app);
      return;
    }

    if (hash === "#/guidelines") {
      updateActiveNav("guidelines");
      await global.M14Guidelines.renderGuidelines(app);
      return;
    }

    if (hash === "#/history") {
      updateActiveNav("history");
      await global.M14History.renderHistory(app);
      return;
    }

    if (hash === "#/dashboard" && global.M14Dashboard) {
      updateActiveNav("dashboard");
      await global.M14Dashboard.renderDashboard(app);
      return;
    }

    const detailMatch = hash.match(/^#\/cases\/([^/]+)$/);
    if (detailMatch) {
      updateActiveNav("list");
      const caseId = decodeURIComponent(detailMatch[1]);
      await global.M14Cases.renderCaseDetail(app, caseId, openImageModal);
      return;
    }

    updateActiveNav("list");
    await global.M14Cases.renderCaseList(app, state);
  }

  function init() {
    const { modalClose, modalBackdrop, modeBadge, mockBanner, resetMockBtn } = getElements();

    if (!global.M14Api.isMockMode()) {
      modeBadge.textContent = "API trực tiếp";
      mockBanner.style.display = "none";
    }

    resetMockBtn?.addEventListener("click", () => {
      global.M14Api.resetMockData();
      renderRoute();
    });

    modalClose?.addEventListener("click", closeImageModal);
    modalBackdrop?.addEventListener("click", closeImageModal);
    document.getElementById("skip-to-content")?.addEventListener("click", () => {
      getElements().app.focus();
    });
    document.addEventListener("keydown", (e) => {
      if (getElements().modal.classList.contains("hidden")) return;
      if (e.key === "Escape") closeImageModal();
      if (e.key === "Tab") {
        e.preventDefault();
        getElements().modalClose.focus();
      }
    });

    global.addEventListener("hashchange", renderRoute);
    renderRoute();
  }

  document.addEventListener("DOMContentLoaded", init);
})(window);
