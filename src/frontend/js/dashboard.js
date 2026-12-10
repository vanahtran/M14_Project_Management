/**
 * M14 Dashboard số liệu vận hành & pilot (T21)
 * - Đọc số liệu thật từ GET /api/metrics (không hardcode, không tự bịa số liệu).
 * - Khi giá trị là null (chưa có dữ liệu/mẫu số = 0) hiển thị "Chưa đo".
 */
(function (global) {
  function fmtMetric(val, suffix) {
    if (val === null || val === undefined) {
      return "Chưa đo";
    }
    return suffix ? `${val}${suffix}` : String(val);
  }

  function fmtPct(ratio) {
    if (ratio === null || ratio === undefined) {
      return "Chưa đo";
    }
    return `${(ratio * 100).toFixed(1)}%`;
  }

  function escapeHtml(text) {
    return String(text)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function defaultWindow() {
    const now = new Date();
    const from = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
    const to = new Date(now.getTime() + 24 * 60 * 60 * 1000);
    return {
      from: from.toISOString().slice(0, 19) + "Z",
      to: to.toISOString().slice(0, 19) + "Z",
    };
  }

  async function fetchJson(url) {
    const resp = await fetch(url, { credentials: "include" });
    const body = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      const msg =
        (body && body.error && body.error.message) ||
        `HTTP ${resp.status}`;
      const err = new Error(msg);
      err.status = resp.status;
      throw err;
    }
    return body;
  }

  function renderMetricsContent(container, data) {
    const reuse = data.reuse || {
      event_count: 0,
      distinct_source_case_count: 0,
      distinct_target_task_count: 0,
    };

    let bodyHtml = "";
    if (data.operational) {
      const op = data.operational;
      bodyHtml = `
        <div class="metrics-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:16px;">
          <div class="card" style="padding:14px;">
            <div style="font-size:12px;color:#64748b;">Tổng số case (cohort)</div>
            <div style="font-size:24px;font-weight:700;">${op.case_count}</div>
            <div style="font-size:12px;color:#64748b;">Chờ phát hành: ${op.pending_count}</div>
          </div>
          <div class="card" style="padding:14px;">
            <div style="font-size:12px;color:#64748b;">Thời gian duyệt TB</div>
            <div style="font-size:24px;font-weight:700;">${fmtMetric(op.mean_decision_seconds, "s")}</div>
            <div style="font-size:12px;color:#64748b;">Mẫu số: ${op.first_decision_count} case</div>
          </div>
          <div class="card" style="padding:14px;">
            <div style="font-size:12px;color:#64748b;">Thời gian sẵn sàng dùng TB</div>
            <div style="font-size:24px;font-weight:700;">${fmtMetric(op.mean_answer_seconds, "s")}</div>
            <div style="font-size:12px;color:#64748b;">Mẫu số: ${op.usable_count} case usable</div>
          </div>
          <div class="card" style="padding:14px;">
            <div style="font-size:12px;color:#64748b;">Lượt reuse hợp lệ</div>
            <div style="font-size:24px;font-weight:700;">${reuse.event_count}</div>
            <div style="font-size:12px;color:#64748b;">${reuse.distinct_source_case_count} case nguồn · ${reuse.distinct_target_task_count} task đích</div>
          </div>
        </div>`;
    } else if (data.evaluation) {
      const b = data.evaluation.baseline;
      const p = data.evaluation.pilot;
      bodyHtml = `
        <div class="card" style="padding:16px;margin-top:16px;">
          <h3 style="margin-top:0;">So sánh Baseline vs. Pilot (${escapeHtml(data.protocol_version || "")})</h3>
          <div class="metrics-table-scroll" tabindex="0" role="region" aria-label="Bảng so sánh baseline và pilot">
          <table style="width:100%;border-collapse:collapse;font-size:14px;">
            <thead>
              <tr style="border-bottom:1px solid #e2e8f0;text-align:left;">
                <th style="padding:8px;">Chỉ số</th>
                <th style="padding:8px;">Baseline</th>
                <th style="padding:8px;">Pilot (M14 App)</th>
              </tr>
            </thead>
            <tbody>
              <tr style="border-bottom:1px solid #f1f5f9;">
                <td style="padding:8px;">Số lượt hợp lệ có bấm giờ (n_timed / n_total)</td>
                <td style="padding:8px;">${b.n_timed} / ${b.n_total}</td>
                <td style="padding:8px;">${p.n_timed} / ${p.n_total}</td>
              </tr>
              <tr style="border-bottom:1px solid #f1f5f9;">
                <td style="padding:8px;">Thời gian xử lý TB</td>
                <td style="padding:8px;">${fmtMetric(b.mean_seconds, "s")}</td>
                <td style="padding:8px;">${fmtMetric(p.mean_seconds, "s")}</td>
              </tr>
              <tr style="border-bottom:1px solid #f1f5f9;">
                <td style="padding:8px;">Tỷ lệ đúng (n_correct / n_graded)</td>
                <td style="padding:8px;">${fmtPct(b.accuracy)} (${b.n_correct}/${b.n_graded})</td>
                <td style="padding:8px;">${fmtPct(p.accuracy)} (${p.n_correct}/${p.n_graded})</td>
              </tr>
              <tr>
                <td style="padding:8px;">Giảm thời gian (time_reduction_ratio)</td>
                <td style="padding:8px;" colspan="2"><strong>${fmtPct(data.evaluation.time_reduction_ratio)}</strong></td>
              </tr>
            </tbody>
          </table>
          </div>
          <p style="margin-top:12px;font-size:13px;color:#475569;">
            Lượt reuse hợp lệ trong cohort pilot: <strong>${reuse.event_count}</strong>
            (${reuse.distinct_source_case_count} case nguồn · ${reuse.distinct_target_task_count} task đích).
          </p>
        </div>`;
    }

    container.innerHTML = `
      ${bodyHtml}
      <p style="margin-top:12px;font-size:12px;color:#64748b;">
        Nguồn: <code>GET /api/metrics</code> · Loại dữ liệu: <strong>${escapeHtml(data.data_kind)}</strong> ·
        Cửa sổ UTC: <code>${escapeHtml(data.from)}</code> → <code>${escapeHtml(data.to)}</code> ·
        Quan sát lúc: <code>${escapeHtml(data.generated_at)}</code>.
      </p>`;
  }

  async function renderDashboard(app) {
    const win = defaultWindow();
    app.innerHTML = `
      <section class="card" style="padding:20px;">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
          <div>
            <h1 style="margin:0 0 4px;">Dashboard số liệu vận hành (T21)</h1>
            <p style="margin:0;color:#64748b;font-size:14px;">Theo dõi số case, thời gian xử lý và lượt tái sử dụng quyết định từ API thật.</p>
          </div>
          <a href="#/cases" class="btn btn-ghost">← Về Kho Case</a>
        </div>

        <form id="metrics-filter-form" style="display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin-top:16px;">
          <label style="display:flex;flex-direction:column;font-size:13px;">
            Project ID
            <input type="number" id="m-project-id" value="1" min="1" style="padding:6px 8px;width:90px;" />
          </label>
          <label style="display:flex;flex-direction:column;font-size:13px;">
            Loại dữ liệu
            <select id="m-data-kind" style="padding:6px 8px;">
              <option value="operational">operational</option>
              <option value="demo">demo</option>
              <option value="pilot">pilot</option>
            </select>
          </label>
          <label style="display:flex;flex-direction:column;font-size:13px;">
            Protocol (nếu pilot)
            <input type="text" id="m-protocol" placeholder="pilot-v0.1" style="padding:6px 8px;width:120px;" />
          </label>
          <label style="display:flex;flex-direction:column;font-size:13px;">
            Từ (UTC)
            <input type="text" id="m-from" value="${win.from}" style="padding:6px 8px;width:185px;" />
          </label>
          <label style="display:flex;flex-direction:column;font-size:13px;">
            Đến (UTC)
            <input type="text" id="m-to" value="${win.to}" style="padding:6px 8px;width:185px;" />
          </label>
          <button type="submit" class="btn btn-primary">Tải số liệu</button>
        </form>

        <div id="metrics-result" style="margin-top:16px;">
          <div class="loading-box">Đang tải số liệu từ /api/metrics...</div>
        </div>
      </section>`;

    const resultEl = document.getElementById("metrics-result");
    const form = document.getElementById("metrics-filter-form");
    let latestRequest = 0;

    async function load() {
      const requestId = ++latestRequest;
      const projectId = document.getElementById("m-project-id").value || "1";
      const dataKind = document.getElementById("m-data-kind").value;
      const proto = document.getElementById("m-protocol").value.trim();
      const fromTs = document.getElementById("m-from").value.trim();
      const toTs = document.getElementById("m-to").value.trim();

      const params = new URLSearchParams({
        project_id: projectId,
        from: fromTs,
        to: toTs,
        data_kind: dataKind,
      });
      if (proto) {
        params.set("protocol_version", proto);
      }

      resultEl.innerHTML = '<div class="loading-box">Đang tải số liệu từ /api/metrics...</div>';
      try {
        const data = await fetchJson(`/api/metrics?${params.toString()}`);
        if (requestId !== latestRequest) return;
        renderMetricsContent(resultEl, data);
      } catch (err) {
        if (requestId !== latestRequest) return;
        const hint =
          err.status === 401 || err.status === 403
            ? ' Cần đăng nhập bằng tài khoản <strong>reviewer</strong> tại <a href="login.html">login.html</a>.'
            : "";
        resultEl.innerHTML = `<div class="card" style="padding:14px;border-left:4px solid #ef4444;">
          Không tải được số liệu: ${escapeHtml(err.message)}.${hint}
        </div>`;
      }
    }

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      load();
    });

    await load();
  }

  global.M14Dashboard = {
    renderDashboard,
  };
})(window);
