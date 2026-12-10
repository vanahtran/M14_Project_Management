/**
 * M14 Search & Filter Module (T14)
 * Hỗ trợ lọc kết hợp: từ khóa (q), project, tag, status, version,
 * mặc định không lẫn quyết định hết hiệu lực (superseded), và nút Xóa lọc.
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

  function hasActiveFilters(filters) {
    return Boolean(
      (filters.q || "").trim() ||
        (filters.project && filters.project !== "all") ||
        (filters.tag && filters.tag !== "all") ||
        (filters.status && filters.status !== "all") ||
        (filters.version && filters.version !== "all") ||
        filters.include_superseded
    );
  }

  function createDefaultFilters() {
    return {
      q: "",
      project: "all",
      tag: "all",
      status: "all",
      version: "all",
      include_superseded: false,
    };
  }

  function renderFilterBar(filters, options) {
    const projects = options.projects || [];
    const tags = options.tags || [];
    const versions = options.versions || [];

    return `
      <form id="filter-form" class="filter-bar filter-bar-t14">
        <label class="filter-field filter-field-query" for="filter-q"><span>Từ khóa</span>
        <input
          type="text"
          id="filter-q"
          placeholder="Tìm theo ID, tiêu đề, câu hỏi, quyết định, tag..."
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
                `<option value="${escapeHtml(p)}" ${filters.project === p ? "selected" : ""}>${escapeHtml(p)}</option>`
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
          <option value="all">Còn hiệu lực</option>
          <option value="approved" ${filters.status === "approved" ? "selected" : ""}>Đã duyệt</option>
          <option value="pending" ${filters.status === "pending" ? "selected" : ""}>Chờ duyệt</option>
          <option value="rejected" ${filters.status === "rejected" ? "selected" : ""}>Từ chối / Sửa</option>
          <option value="superseded" ${filters.status === "superseded" ? "selected" : ""}>Hết hiệu lực (superseded)</option>
        </select>
        </label>
        <label class="filter-field" for="filter-version"><span>Phiên bản</span>
        <select id="filter-version" aria-label="Lọc theo phiên bản guideline">
          <option value="all">Tất cả version</option>
          ${versions
            .map(
              (v) =>
                `<option value="${escapeHtml(v)}" ${filters.version === v ? "selected" : ""}>${escapeHtml(v)}</option>`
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
    const versionSelect = container.querySelector("#filter-version");
    const clearBtn = container.querySelector("#btn-clear-filters");

    qInput?.addEventListener("input", () => {
      state.filters.q = qInput.value;
      onFilterChange();
    });
    projectSelect?.addEventListener("change", () => {
      state.filters.project = projectSelect.value;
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
    versionSelect?.addEventListener("change", () => {
      state.filters.version = versionSelect.value;
      onFilterChange();
    });
    clearBtn?.addEventListener("click", () => {
      state.filters = createDefaultFilters();
      qInput.value = "";
      projectSelect.value = "all";
      tagSelect.value = "all";
      statusSelect.value = "all";
      versionSelect.value = "all";
      onFilterChange();
    });
  }

  global.M14Search = {
    createDefaultFilters,
    hasActiveFilters,
    renderFilterBar,
    bindFilterEvents,
  };
})(window);
