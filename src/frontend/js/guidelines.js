/**
 * M14 Guideline Releases View (T19 — nối Backend /api/guideline-releases & /export)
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

  async function renderGuidelines(container, selectedReleaseId = "") {
    container.innerHTML = `<div class="loading-box">Đang tải danh sách phiên bản guideline...</div>`;

    try {
      const { items: releases } = await global.M14Api.listReleases();
      if (!releases || releases.length === 0) {
        container.innerHTML = `
          <div class="empty-box">
            <p>Chưa có bản phát hành guideline nào trong hệ thống.</p>
            <a href="#/cases" class="btn btn-secondary">← Quay lại Kho Case</a>
          </div>
        `;
        return;
      }

      const activeId = selectedReleaseId || releases[0].id;
      const snapshot = await global.M14Api.getReleaseSnapshot(activeId);
      const isPublished = snapshot.status === "published";

      container.innerHTML = `
        <div class="page-header">
          <div>
            <h1 class="page-title">Guideline theo phiên bản (Release Snapshot)</h1>
            <p class="page-subtitle">Xem đúng snapshot bất biến tại thời điểm phát hành và xuất Markdown/PDF.</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <a href="#/history" class="btn btn-secondary">Xem lịch sử case</a>
            ${
              isPublished
                ? `<a href="${escapeHtml(global.M14Api.getExportUrl(snapshot.id, "markdown"))}" class="btn btn-primary" download>Xuất Markdown (${escapeHtml(snapshot.version_label)})</a>
                   <a href="${escapeHtml(global.M14Api.getExportUrl(snapshot.id, "pdf"))}" class="btn btn-secondary" download>Xuất PDF (${escapeHtml(snapshot.version_label)})</a>`
                : `<span class="helper-text">Bản nháp (draft) chưa thể export.</span>`
            }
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
                      `<option value="${escapeHtml(r.id)}" ${String(r.id) === String(snapshot.id) ? "selected" : ""}>
                        ${escapeHtml(r.version_label)} (${escapeHtml(r.status)})
                      </option>`
                  )
                  .join("")}
              </select>
            </div>
            <div class="release-meta">
              <span class="badge ${isPublished ? "badge-approved" : "badge-pending"}">
                ${isPublished ? "Đã phát hành (Published)" : "Bản nháp (Draft)"}
              </span>
              <span class="helper-text">
                ${
                  snapshot.published_by
                    ? `Phát hành bởi: <strong>${escapeHtml(snapshot.published_by.display_name)}</strong> · ${formatDate(snapshot.published_at)}`
                    : `Tạo bởi: <strong>${escapeHtml(snapshot.created_by?.display_name || "—")}</strong>`
                }
              </span>
            </div>
          </div>
          ${snapshot.change_reason ? `<p class="helper-text" style="margin:10px 0 0;"><strong>Lý do thay đổi:</strong> ${escapeHtml(snapshot.change_reason)}</p>` : ""}
        </div>

        <div class="case-list">
          ${(snapshot.items || [])
            .map((item) => {
              const frozenCase = item.snapshot?.case || item;
              const decision = item.snapshot?.decision || item;
              const caseCode = frozenCase.case_code || `CASE-${item.case_id}`;
              const title = frozenCase.title || "";
              const revNo = decision.revision_no || item.revision_id;
              return `
            <div class="card">
              <div class="case-card-top">
                <h2 class="case-card-title">
                  <a href="#/cases/${encodeURIComponent(item.case_id)}" style="color:inherit;text-decoration:none;">
                    ${escapeHtml(caseCode)} · ${escapeHtml(title)}
                  </a>
                </h2>
                <span class="tag-chip">Rev #${escapeHtml(revNo)}</span>
              </div>
              <p style="margin:10px 0 6px;"><strong>Quyết định:</strong> ${escapeHtml(decision.decision_text || "")}</p>
              <p style="margin:0 0 10px; color:var(--text-muted);"><strong>Lý do:</strong> ${escapeHtml(decision.rationale || "")}</p>
              ${
                isPublished
                  ? `<div style="margin-top:10px;">
                      <button
                        type="button"
                        class="btn btn-primary btn-sm btn-guideline-reuse"
                        data-release-item-id="${escapeHtml(item.id)}"
                        data-revision-id="${escapeHtml(item.revision_id)}"
                        data-label="${escapeHtml(`${caseCode} · ${title}`)}"
                        data-cvat-url="${escapeHtml(frozenCase.cvat_url || "")}"
                      >
                        Áp dụng quyết định (Ghi reuse)
                      </button>
                    </div>`
                  : ""
              }
            </div>
          `;
            })
            .join("")}
        </div>
      `;

      container.querySelector("#release-select")?.addEventListener("change", (e) => {
        renderGuidelines(container, e.target.value);
      });

      container.querySelectorAll(".btn-guideline-reuse").forEach((btn) => {
        btn.addEventListener("click", () => {
          global.M14Reuse?.open({
            release_item_id: btn.dataset.releaseItemId,
            revision_id: btn.dataset.revisionId,
            label: btn.dataset.label,
            default_cvat_url: btn.dataset.cvatUrl || "",
          });
        });
      });
    } catch (err) {
      if (err.needsLogin) {
        container.innerHTML = `<div class="empty-box"><p>Vui lòng đăng nhập để xem guideline.</p><a href="login.html" class="btn btn-primary">Đăng nhập</a></div>`;
        return;
      }
      container.innerHTML = `<div class="alert-error">${escapeHtml(err.message)}</div>`;
    }
  }

  global.M14Guidelines = {
    renderGuidelines,
  };
})(window);
