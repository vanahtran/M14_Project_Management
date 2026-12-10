/**
 * M14 Search & Filter Module (T14 — khớp CaseFilters của Backend T09)
 */
(function (global) {
  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function createDefaultFilters() {
    return {
      q: "",
      project_id: "all",
      tag: "all",
      status: "all",
      scope: "all",
      release_id: "all",
    };
  }

  function renderFilterBar(filters, options) {
    const projects = options.projects || [];
    const tags = options.tags || [];
    const releases = (options.releases || []).filter((r) => r.status === "published");

    return `
      <form id="filter-form" class="filter-bar filter-bar-t14">
        <label class="filter-field filter-field-query" for="filter-q"><span>Từ khóa</span>
        <input
          type="text"
          id="filter-q"
          placeholder="Tìm theo mã case, tiêu đề, câu hỏi..."
          value="${escapeHtml(filters.q)}"
          aria-label="Từ khóa tìm kiếm"
        />
        </label>
        <label class="filter-field" for="filter-project"><span>Dự án</span>
        <select id="filter-project" aria-label="Lọc theo dự án">
          <option value="all">Tất cả dự án</option>
          ${projects
            .map(
              (p) =>
                `<option value="${escapeHtml(p.id)}" ${String(filters.project_id) === String(p.id) ? "selected" : ""}>${escapeHtml(p.name)}</option>`
            )
            .join("")}
        </select>
        </label>
        <label class="filter-field" for="filter-tag"><span>Tag</span>
        <select id="filter-tag" aria-label="Lọc theo tag">
          <option value="all">Tất cả tag</option>
          ${tags
            .map(
              (t) =>
                `<option value="${escapeHtml(t)}" ${filters.tag === t ? "selected" : ""}>#${escapeHtml(t)}</option>`
            )
            .join("")}
        </select>
        </label>
        <label class="filter-field filter-field-status" for="filter-status"><span>Trạng thái</span>
        <select id="filter-status" aria-label="Lọc theo trạng thái">
          <option value="all">Tất cả trạng thái</option>
          <option value="open" ${filters.status === "open" ? "selected" : ""}>Mở (Chờ duyệt)</option>
          <option value="needs_info" ${filters.status === "needs_info" ? "selected" : ""}>Cần bổ sung</option>
          <option value="resolved" ${filters.status === "resolved" ? "selected" : ""}>Đã chốt</option>
          <option value="rejected" ${filters.status === "rejected" ? "selected" : ""}>Từ chối</option>
        </select>
        </label>
        <label class="filter-field" for="filter-release"><span>Phiên bản</span>
        <select id="filter-release" aria-label="Lọc theo phiên bản guideline">
          <option value="all">Tất cả release</option>
          ${releases
            .map(
              (r) => {
                const projectLoaded = projects.some((p) => String(p.id) === String(r.project_id));
                return `<option value="${escapeHtml(r.id)}" ${String(filters.release_id) === String(r.id) ? "selected" : ""} data-project-id="${escapeHtml(r.project_id)}" ${projectLoaded ? "" : "disabled"}>${escapeHtml(r.version_label)}${projectLoaded ? "" : " — chưa tải được dự án"}</option>`;
              }
            )
            .join("")}
        </select>
        </label>
        <button type="button" id="btn-clear-filters" class="btn btn-secondary">Xóa lọc</button>
      </form>
    `;
  }

  function bindFilterEvents(container, state, onFilterChange) {
    const qInput = container.querySelector("#filter-q");
    const projectSelect = container.querySelector("#filter-project");
    const tagSelect = container.querySelector("#filter-tag");
    const statusSelect = container.querySelector("#filter-status");
    const releaseSelect = container.querySelector("#filter-release");
    const clearBtn = container.querySelector("#btn-clear-filters");

    qInput?.addEventListener("input", () => {
      state.filters.q = qInput.value;
      onFilterChange();
    });
    projectSelect?.addEventListener("change", () => {
      state.filters.project_id = projectSelect.value;
      const releaseProject = releaseSelect?.selectedOptions[0]?.dataset.projectId;
      if (state.filters.release_id !== "all" && releaseProject !== projectSelect.value) {
        state.filters.release_id = "all";
        releaseSelect.value = "all";
      }
      onFilterChange();
    });
    tagSelect?.addEventListener("change", () => {
      state.filters.tag = tagSelect.value;
      onFilterChange();
    });
    statusSelect?.addEventListener("change", () => {
      state.filters.status = statusSelect.value;
      onFilterChange();
    });
    releaseSelect?.addEventListener("change", () => {
      state.filters.release_id = releaseSelect.value;
      if (releaseSelect.value !== "all") {
        const selectedRelease = releaseSelect.selectedOptions[0];
        const projectId = selectedRelease?.dataset.projectId;
        const projectLoaded = Array.from(projectSelect.options).some((p) => p.value === projectId);
        if (projectId && projectLoaded && !selectedRelease.disabled) {
          state.filters.project_id = projectId;
          projectSelect.value = projectId;
          state.filters.scope = "all";
        } else {
          state.filters.release_id = "all";
          releaseSelect.value = "all";
        }
      }
      onFilterChange();
    });
    clearBtn?.addEventListener("click", () => {
      state.filters = createDefaultFilters();
      qInput.value = "";
      projectSelect.value = "all";
      tagSelect.value = "all";
      statusSelect.value = "all";
      releaseSelect.value = "all";
      onFilterChange();
    });
  }

  global.M14Search = {
    createDefaultFilters,
    renderFilterBar,
    bindFilterEvents,
  };
})(window);
