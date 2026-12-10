/**
 * M14 Guideline Releases View (T19 — TC06/TC07)
 * Cho phép chọn phiên bản release (v1.0, v1.1) để xem đúng snapshot bất biến và xuất Markdown/PDF.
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

  function triggerDownload(filename, content) {
    const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  async function renderGuidelines(container, selectedReleaseId = "") {
    container.innerHTML = `<div class="loading-box">Đang tải danh sách phiên bản guideline...</div>`;

    try {
      const { items: releases } = await global.M14Api.listReleases();
      if (!releases || releases.length === 0) {
        container.innerHTML = `<div class="empty-box">Chưa có bản phát hành guideline nào.</div>`;
        return;
      }

      const activeId = selectedReleaseId || releases[0].release_id;
      const snapshot = await global.M14Api.getReleaseSnapshot(activeId);

      container.innerHTML = `
        <div class="page-header">
          <div>
            <h1 class="page-title">Guideline theo phiên bản (Release Snapshot)</h1>
            <p class="page-subtitle">Chọn phiên bản để xem đúng nội dung tại thời điểm phát hành (bản cũ không bị ghi đè).</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <a href="#/history" class="btn btn-secondary">Xem lịch sử Revision</a>
            <button type="button" id="btn-export-md" class="btn btn-primary">Xuất Markdown (${escapeHtml(snapshot.version)})</button>
            <button type="button" id="btn-export-pdf" class="btn btn-secondary">In / Lưu PDF</button>
          </div>
        </div>

        <div class="card" style="margin-bottom:16px;">
          <div class="version-bar">
            <div>
              <label for="release-select">Chọn phiên bản guideline</label>
              <select id="release-select">
                ${releases
                  .map(
                    (r) =>
                      `<option value="${escapeHtml(r.release_id)}" ${r.release_id === snapshot.release_id ? "selected" : ""}>
                        ${escapeHtml(r.version)} — ${escapeHtml(r.title)} (${r.status === "active" ? "Hiện hành" : "Lưu trữ"})
                      </option>`
                  )
                  .join("")}
              </select>
            </div>
            <div class="release-meta">
              <span class="badge ${snapshot.status === "active" ? "badge-approved" : "badge-superseded"}">
                ${snapshot.status === "active" ? "Bản hiện hành" : "Snapshot cũ (Archived)"}
              </span>
              <span class="helper-text">Phát hành bởi: <strong>${escapeHtml(snapshot.published_by)}</strong> · ${formatDate(snapshot.published_at)}</span>
            </div>
          </div>
          <p class="helper-text" style="margin:10px 0 0;"><strong>Ghi chú phát hành:</strong> ${escapeHtml(snapshot.notes)}</p>
        </div>

        <div class="case-list">
          ${snapshot.items
            .map(
              (item) => `
            <div class="card">
              <div class="case-card-top">
                <h2 class="case-card-title">
                  <a href="#/cases/${encodeURIComponent(item.case_id)}" style="color:inherit;text-decoration:none;">
                    ${escapeHtml(item.case_id)} · ${escapeHtml(item.title)}
                  </a>
                </h2>
                <span class="tag-chip">${escapeHtml(item.revision_id)}</span>
              </div>
              <p style="margin:10px 0 6px;"><strong>Quyết định:</strong> ${escapeHtml(item.decision)}</p>
              <p style="margin:0 0 10px; color:var(--text-muted);"><strong>Lý do:</strong> ${escapeHtml(item.rationale)}</p>
              <div class="case-meta">
                <span>Đối tượng: <strong>${escapeHtml(item.category)}</strong></span>
                <span>Reviewer: ${escapeHtml(item.reviewed_by)}</span>
                <span>Ngày duyệt: ${formatDate(item.reviewed_at)}</span>
                ${
                  item.replaces_revision_id
                    ? `<span class="tag-chip">Thay thế: ${escapeHtml(item.replaces_revision_id)}</span>`
                    : ""
                }
              </div>
            </div>
          `
            )
            .join("")}
        </div>
      `;

      container.querySelector("#release-select")?.addEventListener("change", (e) => {
        renderGuidelines(container, e.target.value);
      });

      container.querySelector("#btn-export-md")?.addEventListener("click", async () => {
        const result = await global.M14Api.exportGuidelineMarkdown(snapshot.release_id);
        if (typeof result === "string") {
          global.open(result, "_blank", "noopener");
        } else {
          triggerDownload(result.filename, result.content);
        }
      });

      container.querySelector("#btn-export-pdf")?.addEventListener("click", () => {
        global.print();
      });
    } catch (err) {
      container.innerHTML = `<div class="alert-error">${escapeHtml(err.message)}</div>`;
    }
  }

  global.M14Guidelines = {
    renderGuidelines,
  };
})(window);
