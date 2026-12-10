/**
 * M14 Revision History View (T19 — TC06)
 * Hiển thị lịch sử các revision cũ, người duyệt, ngày giờ, trạng thái và liên kết bản thay thế.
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

  function formatDate(iso) {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleString("vi-VN", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  async function renderHistory(container, filterCaseId = "") {
    container.innerHTML = `<div class="loading-box">Đang tải lịch sử revision...</div>`;

    try {
      const { items } = await global.M14Api.getRevisionHistory(filterCaseId);

      container.innerHTML = `
        <div class="page-header">
          <div>
            <h1 class="page-title">Lịch sử Revision &amp; Thay thế quyết định</h1>
            <p class="page-subtitle">Truy vết ai đã sửa/duyệt, vào ngày nào và bản nào thay thế bản nào.</p>
          </div>
          <a href="#/guidelines" class="btn btn-secondary">← Quay lại Guideline</a>
        </div>

        <div class="card" style="margin-bottom:16px;">
          <form id="history-filter-form" style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
            <input type="text" id="history-case-input" placeholder="Lọc theo Case ID (vd: CASE-001)" value="${escapeHtml(filterCaseId)}" style="max-width:280px;" />
            <button type="submit" class="btn btn-primary">Lọc</button>
            <button type="button" id="history-clear-btn" class="btn btn-secondary">Xem tất cả</button>
          </form>
        </div>

        ${
          items.length === 0
            ? `<div class="empty-box">Không có lịch sử revision nào cho bộ lọc này.</div>`
            : `<div class="history-timeline">
                ${items
                  .map(
                    (h) => `
                  <div class="card history-item ${h.status === "superseded" ? "history-superseded" : ""}">
                    <div class="case-card-top">
                      <div>
                        <strong>${escapeHtml(h.revision_id)}</strong> ·
                        <a href="#/cases/${encodeURIComponent(h.case_id)}">${escapeHtml(h.case_id)}</a>
                        <span class="tag-chip">${escapeHtml(h.release_version)}</span>
                      </div>
                      <span class="badge ${h.status === "active" ? "badge-approved" : "badge-superseded"}">
                        ${h.status === "active" ? "Đang hiệu lực" : "Đã bị thay thế"}
                      </span>
                    </div>
                    <p style="margin:8px 0;">${escapeHtml(h.summary)}</p>
                    <div class="case-meta">
                      <span>Người thực hiện: <strong>${escapeHtml(h.author)}</strong></span>
                      <span>Thời gian: ${formatDate(h.created_at)}</span>
                      ${
                        h.replaces_revision_id
                          ? `<span class="tag-chip">Thay thế cho: ${escapeHtml(h.replaces_revision_id)}</span>`
                          : ""
                      }
                      ${
                        h.superseded_by
                          ? `<span class="tag-chip">Bị thay thế bởi: ${escapeHtml(h.superseded_by)}</span>`
                          : ""
                      }
                    </div>
                  </div>
                `
                  )
                  .join("")}
              </div>`
        }
      `;

      container.querySelector("#history-filter-form")?.addEventListener("submit", (e) => {
        e.preventDefault();
        const val = container.querySelector("#history-case-input").value.trim().toUpperCase();
        renderHistory(container, val);
      });

      container.querySelector("#history-clear-btn")?.addEventListener("click", () => {
        renderHistory(container, "");
      });
    } catch (err) {
      container.innerHTML = `<div class="alert-error">${escapeHtml(err.message)}</div>`;
    }
  }

  global.M14History = {
    renderHistory,
  };
})(window);
