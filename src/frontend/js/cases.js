/**
 * M14 Case Views (T08): Danh sách, Tạo case, Chi tiết case.
 */
(function (global) {
  const STATUS_LABELS = {
    approved: { text: "Đã duyệt", cls: "badge-approved" },
    pending: { text: "Chờ duyệt", cls: "badge-pending" },
    rejected: { text: "Từ chối / Sửa", cls: "badge-rejected" },
  };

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

  function isValidCvatUrl(url) {
    try {
      const parsed = new URL(url);
      if (!["http:", "https:"].includes(parsed.protocol)) return false;
      const hasJob = /jobs?\/\d+/i.test(parsed.pathname);
      const hasFrame = parsed.searchParams.has("frame") || /frame=\d+/i.test(parsed.hash);
      return hasJob && hasFrame;
    } catch {
      return false;
    }
  }

  function renderStatusBadge(item) {
    const info = STATUS_LABELS[item.status] || { text: item.status, cls: "badge-pending" };
    const ver = item.guideline_version ? ` (${escapeHtml(item.guideline_version)})` : "";
    return `<span class="badge ${info.cls}">${info.text}${ver}</span>`;
  }

  // 1. Màn hình Danh sách case
  async function renderCaseList(container, state) {
    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Danh sách &amp; Tìm kiếm Case</h1>
          <p class="page-subtitle">Tra cứu quyết định gán nhãn trước khi tạo câu hỏi mới.</p>
        </div>
        <a href="#/cases/new" class="btn btn-primary">+ Tạo case mới</a>
      </div>

      <form id="filter-form" class="filter-bar">
        <input type="text" id="filter-q" placeholder="Tìm theo ID, tiêu đề, câu hỏi, tag..." value="${escapeHtml(state.filters.q)}" />
        <select id="filter-project">
          <option value="all">Tất cả dự án</option>
          <option value="ADAS-Street-2026" ${state.filters.project === "ADAS-Street-2026" ? "selected" : ""}>ADAS-Street-2026</option>
          <option value="ADAS-Urban-Night" ${state.filters.project === "ADAS-Urban-Night" ? "selected" : ""}>ADAS-Urban-Night</option>
        </select>
        <select id="filter-status">
          <option value="all">Tất cả trạng thái</option>
          <option value="approved" ${state.filters.status === "approved" ? "selected" : ""}>Đã duyệt</option>
          <option value="pending" ${state.filters.status === "pending" ? "selected" : ""}>Chờ duyệt</option>
          <option value="rejected" ${state.filters.status === "rejected" ? "selected" : ""}>Từ chối / Sửa</option>
        </select>
        <button type="button" id="btn-clear-filters" class="btn btn-secondary">Xóa lọc</button>
      </form>

      <div id="case-list-body">
        <div class="loading-box">Đang tải danh sách case...</div>
      </div>
    `;

    const listBody = container.querySelector("#case-list-body");
    const qInput = container.querySelector("#filter-q");
    const projectSelect = container.querySelector("#filter-project");
    const statusSelect = container.querySelector("#filter-status");
    const clearBtn = container.querySelector("#btn-clear-filters");

    async function loadAndDraw() {
      listBody.innerHTML = `<div class="loading-box">Đang tải danh sách case...</div>`;
      try {
        const res = await global.M14Api.listCases(state.filters);
        const items = res.items || [];
        if (items.length === 0) {
          listBody.innerHTML = `
            <div class="empty-box">
              <p>Không tìm thấy case phù hợp với bộ lọc hiện tại.</p>
              <button type="button" id="empty-reset-btn" class="btn btn-secondary">Xóa bộ lọc</button>
              <a href="#/cases/new" class="btn btn-primary">+ Tạo case mới</a>
            </div>
          `;
          listBody.querySelector("#empty-reset-btn")?.addEventListener("click", () => {
            state.filters = { q: "", project: "all", status: "all" };
            qInput.value = "";
            projectSelect.value = "all";
            statusSelect.value = "all";
            loadAndDraw();
          });
          return;
        }

        listBody.innerHTML = `<div class="case-list">
          ${items
            .map(
              (c) => `
            <a class="case-card" href="#/cases/${encodeURIComponent(c.id)}">
              <img class="case-thumb" src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.title)}" />
              <div>
                <div class="case-card-top">
                  <h2 class="case-card-title">${escapeHtml(c.id)} · ${escapeHtml(c.title)}</h2>
                  ${renderStatusBadge(c)}
                </div>
                <p class="case-card-question">${escapeHtml(c.question)}</p>
                <div class="case-meta">
                  <span>Dự án: <strong>${escapeHtml(c.project)}</strong></span>
                  <span>Người tạo: ${escapeHtml(c.created_by)}</span>
                  <span>${formatDate(c.created_at)}</span>
                  ${(c.tags || []).map((t) => `<span class="tag-chip">#${escapeHtml(t)}</span>`).join("")}
                </div>
              </div>
            </a>
          `
            )
            .join("")}
        </div>`;
      } catch (err) {
        listBody.innerHTML = `
          <div class="alert-error">
            <strong>Không thể tải danh sách case:</strong> ${escapeHtml(err.message)}
          </div>
        `;
      }
    }

    qInput.addEventListener("input", () => {
      state.filters.q = qInput.value;
      loadAndDraw();
    });
    projectSelect.addEventListener("change", () => {
      state.filters.project = projectSelect.value;
      loadAndDraw();
    });
    statusSelect.addEventListener("change", () => {
      state.filters.status = statusSelect.value;
      loadAndDraw();
    });
    clearBtn.addEventListener("click", () => {
      state.filters = { q: "", project: "all", status: "all" };
      qInput.value = "";
      projectSelect.value = "all";
      statusSelect.value = "all";
      loadAndDraw();
    });

    await loadAndDraw();
  }

  // 2. Màn hình Tạo case mới
  function renderCreateCase(container) {
    let uploadedDataUrl = "";

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Tạo Case mới</h1>
          <p class="page-subtitle">Ghi nhận tình huống khó trên CVAT kèm ảnh minh họa và liên kết frame.</p>
        </div>
        <a href="#/cases" class="btn btn-secondary">← Quay lại danh sách</a>
      </div>

      <div id="form-banner-error" class="alert-error" style="display:none;"></div>

      <form id="create-case-form" class="form-layout" novalidate>
        <div class="card">
          <div class="form-group">
            <label for="case-title">Tiêu đề case <span class="required">*</span></label>
            <input type="text" id="case-title" maxlength="150" placeholder="Vd: Người đi bộ bị che khuất sau xe buýt" />
            <div class="error-text" data-err="title"></div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="case-project">Dự án <span class="required">*</span></label>
              <select id="case-project">
                <option value="">-- Chọn dự án --</option>
                <option value="ADAS-Street-2026">ADAS-Street-2026</option>
                <option value="ADAS-Urban-Night">ADAS-Urban-Night</option>
              </select>
              <div class="error-text" data-err="project"></div>
            </div>
            <div class="form-group">
              <label for="case-category">Đối tượng bounding box <span class="required">*</span></label>
              <select id="case-category">
                <option value="">-- Chọn đối tượng --</option>
                <option value="person">Người (person / pedestrian)</option>
                <option value="vehicle">Phương tiện (vehicle)</option>
                <option value="other">Khác</option>
              </select>
              <div class="error-text" data-err="category"></div>
            </div>
          </div>

          <div class="form-group">
            <label for="case-question">Câu hỏi / Điểm phân vân <span class="required">*</span></label>
            <textarea id="case-question" rows="4" placeholder="Mô tả rõ tình huống, phần nhìn thấy và câu hỏi cần Reviewer chốt (tối thiểu 15 ký tự)..."></textarea>
            <div class="error-text" data-err="question"></div>
          </div>

          <div class="form-group">
            <label for="case-cvat">Link CVAT (Job / Frame) <span class="required">*</span></label>
            <input type="url" id="case-cvat" placeholder="https://app.cvat.ai/tasks/12/jobs/45?frame=185" />
            <div class="helper-text">Cần trỏ đúng tới job và có tham số <code>?frame=...</code></div>
            <div class="error-text" data-err="cvat_url"></div>
          </div>

          <div class="form-group">
            <label for="case-tags">Tags (phân cách bằng dấu phẩy)</label>
            <input type="text" id="case-tags" placeholder="pedestrian, occluded, night" />
          </div>

          <div class="form-group">
            <label for="case-proposed">Đề xuất hướng xử lý (tùy chọn)</label>
            <textarea id="case-proposed" rows="2" placeholder="Gợi ý cách gán nhãn của bạn nếu có..."></textarea>
          </div>

          <div class="form-actions">
            <a href="#/cases" class="btn btn-secondary">Hủy</a>
            <button type="submit" id="btn-submit-case" class="btn btn-primary">Gửi case</button>
          </div>
        </div>

        <div class="card">
          <label for="case-image-file">Ảnh minh họa <span class="required">*</span></label>
          <div class="image-preview-box" id="image-preview-box">
            <span class="helper-text">Chưa chọn ảnh minh họa (JPG, PNG, WEBP ≤ 5MB)</span>
          </div>
          <div class="form-group">
            <input type="file" id="case-image-file" accept="image/png,image/jpeg,image/webp" />
          </div>
          <div class="form-group">
            <label for="case-image-url">Hoặc dán đường dẫn ảnh (URL)</label>
            <input type="url" id="case-image-url" placeholder="https://..." />
          </div>
          <div class="error-text" data-err="image_url"></div>
        </div>
      </form>
    `;

    const form = container.querySelector("#create-case-form");
    const fileInput = container.querySelector("#case-image-file");
    const urlInput = container.querySelector("#case-image-url");
    const previewBox = container.querySelector("#image-preview-box");
    const bannerErr = container.querySelector("#form-banner-error");
    const submitBtn = container.querySelector("#btn-submit-case");

    function showPreview(src) {
      if (!src) {
        previewBox.innerHTML = `<span class="helper-text">Chưa chọn ảnh minh họa (JPG, PNG, WEBP ≤ 5MB)</span>`;
        return;
      }
      previewBox.innerHTML = `<img src="${escapeHtml(src)}" alt="Preview ảnh minh họa" />`;
    }

    fileInput.addEventListener("change", () => {
      const file = fileInput.files?.[0];
      if (!file) return;
      if (file.size > 5 * 1024 * 1024) {
        container.querySelector('[data-err="image_url"]').textContent =
          "Ảnh vượt quá dung lượng tối đa 5MB.";
        fileInput.value = "";
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        uploadedDataUrl = String(reader.result || "");
        urlInput.value = "";
        container.querySelector('[data-err="image_url"]').textContent = "";
        showPreview(uploadedDataUrl);
      };
      reader.readAsDataURL(file);
    });

    urlInput.addEventListener("input", () => {
      if (urlInput.value.trim()) {
        uploadedDataUrl = "";
        fileInput.value = "";
        showPreview(urlInput.value.trim());
      } else if (!uploadedDataUrl) {
        showPreview("");
      }
    });

    function clearErrors() {
      bannerErr.style.display = "none";
      container.querySelectorAll("[data-err]").forEach((el) => (el.textContent = ""));
      container.querySelectorAll(".input-error").forEach((el) => el.classList.remove("input-error"));
    }

    function setFieldError(field, msg, inputSelector) {
      const errEl = container.querySelector(`[data-err="${field}"]`);
      if (errEl) errEl.textContent = msg;
      if (inputSelector) {
        container.querySelector(inputSelector)?.classList.add("input-error");
      }
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearErrors();

      const title = container.querySelector("#case-title").value.trim();
      const project = container.querySelector("#case-project").value;
      const category = container.querySelector("#case-category").value;
      const question = container.querySelector("#case-question").value.trim();
      const cvat_url = container.querySelector("#case-cvat").value.trim();
      const image_url = uploadedDataUrl || urlInput.value.trim();
      const tags = container
        .querySelector("#case-tags")
        .value.split(",")
        .map((t) => t.trim())
        .filter(Boolean)
        .slice(0, 8);
      const proposed_decision = container.querySelector("#case-proposed").value.trim();

      let valid = true;
      if (!title) {
        setFieldError("title", "Vui lòng nhập tiêu đề ngắn gọn cho case.", "#case-title");
        valid = false;
      }
      if (!project) {
        setFieldError("project", "Vui lòng chọn dự án.", "#case-project");
        valid = false;
      }
      if (!category) {
        setFieldError("category", "Vui lòng chọn đối tượng bounding box.", "#case-category");
        valid = false;
      }
      if (question.length < 15) {
        setFieldError(
          "question",
          "Vui lòng mô tả rõ câu hỏi (tối thiểu 15 ký tự).",
          "#case-question"
        );
        valid = false;
      }
      if (!cvat_url || !isValidCvatUrl(cvat_url)) {
        setFieldError(
          "cvat_url",
          "Link CVAT không hợp lệ. Cần có dạng .../jobs/<id>?frame=<số>.",
          "#case-cvat"
        );
        valid = false;
      }
      if (!image_url) {
        setFieldError("image_url", "Vui lòng tải lên ảnh minh họa hoặc nhập URL ảnh.");
        valid = false;
      }

      if (!valid) return;

      submitBtn.disabled = true;
      submitBtn.textContent = "Đang lưu...";

      try {
        const created = await global.M14Api.createCase({
          title,
          project,
          category,
          question,
          cvat_url,
          image_url,
          tags,
          proposed_decision,
        });
        global.location.hash = `#/cases/${encodeURIComponent(created.id)}`;
      } catch (err) {
        bannerErr.textContent = err.message || "Không thể tạo case. Vui lòng thử lại.";
        bannerErr.style.display = "block";
        submitBtn.disabled = false;
        submitBtn.textContent = "Gửi case";
      }
    });
  }

  // 3. Màn hình Chi tiết case
  async function renderCaseDetail(container, caseId, openImageModal) {
    container.innerHTML = `<div class="loading-box">Đang tải chi tiết case ${escapeHtml(caseId)}...</div>`;

    try {
      const c = await global.M14Api.getCase(caseId);
      const validCvat = isValidCvatUrl(c.cvat_url);

      container.innerHTML = `
        <div class="page-header">
          <div>
            <p class="page-subtitle">${escapeHtml(c.id)} · Dự án: <strong>${escapeHtml(c.project)}</strong> · Tạo bởi ${escapeHtml(c.created_by)} (${formatDate(c.created_at)})</p>
            <h1 class="page-title">${escapeHtml(c.title)}</h1>
          </div>
          <div style="display:flex; gap:10px; align-items:center;">
            ${renderStatusBadge(c)}
            <a href="#/cases" class="btn btn-secondary">← Danh sách</a>
          </div>
        </div>

        <div class="detail-grid">
          <div class="card">
            <h2 class="section-title">Ảnh minh họa &amp; Liên kết CVAT</h2>
            <img id="detail-case-img" class="detail-image" src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.title)}" />
            <p class="helper-text">Click vào ảnh để phóng to.</p>
            <div style="margin-top:12px;">
              <strong>Link CVAT:</strong><br/>
              <span class="helper-text" style="word-break:break-all;">${escapeHtml(c.cvat_url)}</span>
              <div style="margin-top:10px;">
                ${
                  validCvat
                    ? `<a href="${escapeHtml(c.cvat_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">Mở trên CVAT ↗</a>`
                    : `<div class="alert-error" style="margin:0;">Link CVAT không đúng định dạng job/frame.</div>`
                }
              </div>
            </div>
          </div>

          <div style="display:flex; flex-direction:column; gap:16px;">
            <div class="card">
              <h2 class="section-title">Câu hỏi &amp; Bối cảnh</h2>
              <p style="margin-top:0;">${escapeHtml(c.question)}</p>
              ${
                c.proposed_decision
                  ? `<p class="helper-text"><strong>Đề xuất của người tạo:</strong> ${escapeHtml(c.proposed_decision)}</p>`
                  : ""
              }
              <div class="case-meta" style="margin-top:10px;">
                <span>Đối tượng: <strong>${escapeHtml(c.category)}</strong></span>
                ${(c.tags || []).map((t) => `<span class="tag-chip">#${escapeHtml(t)}</span>`).join("")}
              </div>
            </div>

            <div class="card">
              <h2 class="section-title">Quyết định chính thức</h2>
              ${
                c.status === "approved"
                  ? `<div class="decision-box">
                      <p style="margin:0 0 8px;"><strong>Kết luận:</strong> ${escapeHtml(c.decision)}</p>
                      <p style="margin:0 0 8px;"><strong>Lý do:</strong> ${escapeHtml(c.rationale)}</p>
                      <p class="helper-text" style="margin:0;">Reviewer: ${escapeHtml(c.reviewed_by)} · ${formatDate(c.reviewed_at)} · Guideline ${escapeHtml(c.guideline_version || "v1.0")}</p>
                    </div>`
                  : `<div class="pending-box">
                      <p style="margin:0;"><strong>Trạng thái:</strong> ${c.status === "rejected" ? "Cần chỉnh sửa / Từ chối" : "Đang chờ Reviewer duyệt"}.</p>
                      ${c.rationale ? `<p style="margin:8px 0 0;"><strong>Ghi chú Reviewer:</strong> ${escapeHtml(c.rationale)}</p>` : ""}
                      <p class="helper-text" style="margin:8px 0 0;">Luồng duyệt trực tiếp sẽ được ghép ở T10 (Module Review).</p>
                    </div>`
              }
            </div>
          </div>
        </div>
      `;

      const imgEl = container.querySelector("#detail-case-img");
      imgEl?.addEventListener("click", () => openImageModal(c.image_url, `${c.id} · ${c.title}`));
      imgEl?.addEventListener("error", () => {
        imgEl.alt = "Không tải được ảnh minh họa";
      });
    } catch (err) {
      container.innerHTML = `
        <div class="empty-box">
          <p><strong>${escapeHtml(err.message || "Không tìm thấy case.")}</strong></p>
          <a href="#/cases" class="btn btn-primary">Quay lại danh sách</a>
        </div>
      `;
    }
  }

  global.M14Cases = {
    renderCaseList,
    renderCreateCase,
    renderCaseDetail,
  };
})(window);
