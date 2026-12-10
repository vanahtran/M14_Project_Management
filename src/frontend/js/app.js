/**
 * M14 App Bootstrap, Auth Greeting & Hash Router
 */
(function (global) {
  const state = {
    user: null,
    filters: global.M14Search
      ? global.M14Search.createDefaultFilters()
      : { q: "", project_id: "all", tag: "all", status: "all", scope: "all", release_id: "all" },
  };

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function getElements() {
    return {
      app: document.getElementById("app"),
      authNav: document.getElementById("auth-nav"),
      modal: document.getElementById("image-modal"),
      modalImg: document.getElementById("modal-img"),
      modalCaption: document.getElementById("modal-caption"),
      modalClose: document.getElementById("modal-close"),
      modalBackdrop: document.getElementById("modal-backdrop"),
      mockBanner: document.getElementById("mock-banner"),
    };
  }

  function renderAuthNav(user) {
    const { authNav } = getElements();
    if (!authNav) return;

    if (!user) {
      authNav.innerHTML = `<a href="login.html" class="btn btn-primary btn-sm">Đăng nhập</a>`;
      return;
    }

    const name = escapeHtml(user.username || user.display_name);
    const roleLabel = user.role === "reviewer" ? "Reviewer" : "Annotator";
    authNav.innerHTML = `
      <span style="font-size:13px; color:#e2e8f0;">Chào, <strong>${name}</strong></span>
      <span class="mode-badge">${roleLabel}</span>
      <button type="button" id="btn-logout" class="btn btn-secondary btn-sm">Đăng xuất</button>
    `;

    authNav.querySelector("#btn-logout")?.addEventListener("click", async () => {
      try {
        await global.M14Auth.logout();
      } catch {
        // Ignore errors if session already expired
      }
      global.location.assign("login.html");
    });
  }

  function updateActiveNav(routeKey) {
    document.querySelectorAll(".nav-link").forEach((link) => {
      link.classList.toggle("active", link.dataset.route === routeKey);
    });
  }

  function openImageModal(src, caption) {
    const { modal, modalImg, modalCaption } = getElements();
    modalImg.src = src;
    modalCaption.textContent = caption || "";
    modal.classList.remove("hidden");
  }

  function closeImageModal() {
    const { modal, modalImg } = getElements();
    modal.classList.add("hidden");
    modalImg.src = "";
  }

  async function renderRoute() {
    const { app } = getElements();
    const hash = global.location.hash || "#/cases";

    if (hash === "#/cases/new") {
      updateActiveNav("create");
      await global.M14Cases.renderCreateCase(app);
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

    const historyMatch = hash.match(/^#\/history\/([^/]+)$/);
    if (historyMatch) {
      updateActiveNav("history");
      await global.M14History.renderHistory(app, decodeURIComponent(historyMatch[1]));
      return;
    }

    const detailMatch = hash.match(/^#\/cases\/([^/]+)$/);
    if (detailMatch) {
      updateActiveNav("list");
      await global.M14Cases.renderCaseDetail(
        app,
        decodeURIComponent(detailMatch[1]),
        openImageModal
      );
      return;
    }

    updateActiveNav("list");
    await global.M14Cases.renderCaseList(app, state);
  }

  async function init() {
    const { modalClose, modalBackdrop, mockBanner } = getElements();

    if (mockBanner && !global.M14Api.isMockMode()) {
      mockBanner.style.display = "none";
    }

    modalClose?.addEventListener("click", closeImageModal);
    modalBackdrop?.addEventListener("click", closeImageModal);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeImageModal();
    });

    try {
      const session = await global.M14Auth.me();
      state.user = session?.user || null;
    } catch {
      state.user = null;
    }
    renderAuthNav(state.user);

    global.addEventListener("hashchange", renderRoute);
    await renderRoute();
  }

  global.M14Toast = {
    show(message, type = "info", durationMs = 3500) {
      const container = document.getElementById("toast-container");
      if (!container) return;
      const el = document.createElement("div");
      el.className = `toast toast-${type}`;
      el.textContent = message;
      container.appendChild(el);
      setTimeout(() => {
        el.remove();
      }, durationMs);
    },
  };

  global.M14Confirm = {
    ask(title, message, okLabel = "Đồng ý") {
      return new Promise((resolve) => {
        const modal = document.getElementById("confirm-modal");
        const titleEl = document.getElementById("confirm-title");
        const msgEl = document.getElementById("confirm-message");
        const okBtn = document.getElementById("confirm-ok");
        const cancelBtn = document.getElementById("confirm-cancel");
        const backdrop = document.getElementById("confirm-backdrop");
        if (!modal) return resolve(true);

        titleEl.textContent = title || "Xác nhận";
        msgEl.textContent = message || "";
        okBtn.textContent = okLabel;
        modal.classList.remove("hidden");

        function cleanup(result) {
          modal.classList.add("hidden");
          okBtn.removeEventListener("click", onOk);
          cancelBtn.removeEventListener("click", onCancel);
          backdrop.removeEventListener("click", onCancel);
          resolve(result);
        }
        function onOk() {
          cleanup(true);
        }
        function onCancel() {
          cleanup(false);
        }

        okBtn.addEventListener("click", onOk);
        cancelBtn.addEventListener("click", onCancel);
        backdrop.addEventListener("click", onCancel);
      });
    },
  };

  document.addEventListener("DOMContentLoaded", init);
})(window);
