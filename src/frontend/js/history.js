/**
 * M14 Revision & Review History View (T19 — nối /api/cases/{case_id}/history)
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

  async function renderHistory(container, caseId = "") {
    container.innerHTML = `<div class="loading-box">Đang tải lịch sử case...</div>`;

    try {
      const casesRes = await global.M14Api.listCases({ page: 1, page_size: 50 });
      const cases = casesRes.items || [];

      if (cases.length === 0) {
        container.innerHTML = `<div class="empty-box"><p>Chưa có case nào để xem lịch sử.</p><a href="#/cases" class="btn btn-secondary">← Quay lại Kho Case</a></div>`;
        return;
      }

      const targetId = caseId || String(cases[0].id);
      const historyRes = await global.M14Api.getCaseHistory(targetId);
      const items = (historyRes.items || []).map(({ review, decision_revision }) => ({
        ...review,
        decision: decision_revision,
      }));

      container.innerHTML = `
        <div class="page-header">
          <div>
            <h1 class="page-title">Lịch sử Revision &amp; Review</h1>
            <p class="page-subtitle">Truy vết người thực hiện, thời gian, hành động và bản thay thế theo từng case.</p>
          </div>
          <a href="#/guidelines" class="btn btn-secondary">← Quay lại Guideline</a>
        </div>

        <div class="card" style="margin-bottom:16px;">
          <label for="history-case-select">Chọn case để xem lịch sử</label>
          <select id="history-case-select">
            ${cases
              .map(
                (c) =>
                  `<option value="${escapeHtml(c.id)}" ${String(c.id) === String(targetId) ? "selected" : ""}>
                    ${escapeHtml(c.display_id)} — ${escapeHtml(c.title)}
                  </option>`
              )
              .join("")}
          </select>
        </div>

        ${
          items.length === 0
            ? `<div class="empty-box">Case này chưa có lịch sử review/revision nào.</div>`
            : `<div class="history-timeline">
                ${items
                  .map(
                    (h) => `
                  <div class="card history-item">
                    <div class="case-card-top">
                      <strong>${escapeHtml(h.action || "Revision")}</strong>
                      <span class="tag-chip">${formatDate(h.created_at)}</span>
                    </div>
                    ${h.decision?.decision_text ? `<p style="margin:8px 0;"><strong>Quyết định:</strong> ${escapeHtml(h.decision?.decision_text)}</p>` : ""}
                    ${h.reason || h.decision?.rationale ? `<p style="margin:6px 0; color:var(--text-muted);"><strong>Lý do:</strong> ${escapeHtml(h.reason || h.decision?.rationale)}</p>` : ""}
                    ${h.decision ? `<p class="helper-text">Revision #${escapeHtml(h.decision.revision_no)} · ${escapeHtml(h.decision.publication_status)}${h.decision.supersedes_revision_id ? ` · Thay thế revision ID ${escapeHtml(h.decision.supersedes_revision_id)}` : ""}</p>` : ""}
                    <div class="case-meta">
                      <span>Người thực hiện: <strong>${escapeHtml(h.actor?.display_name || "—")}</strong></span>
                    </div>
                  </div>
                `
                  )
                  .join("")}
              </div>`
        }
      `;

      container.querySelector("#history-case-select")?.addEventListener("change", (e) => {
        renderHistory(container, e.target.value);
      });
    } catch (err) {
      if (err.needsLogin) {
        container.innerHTML = `<div class="empty-box"><p>Vui lòng đăng nhập để xem lịch sử.</p><a href="login.html" class="btn btn-primary">Đăng nhập</a></div>`;
        return;
      }
      container.innerHTML = `<div class="alert-error">${escapeHtml(err.message)}</div>`;
    }
  }

  global.M14History = {
    renderHistory,
  };
})(window);
