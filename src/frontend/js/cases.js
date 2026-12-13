/**
 * M14 Case Views (T08 + T10 + T14 — nối API thật FastAPI)
 */
(function (global) {
  const STATUS_LABELS = {
    open: { text: "Mở (Chờ duyệt)", cls: "badge-pending" },
    needs_info: { text: "Cần bổ sung", cls: "badge-pending" },
    resolved: { text: "Đã chốt", cls: "badge-approved" },
    rejected: { text: "Từ chối", cls: "badge-rejected" },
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

  function renderStatusBadge(item) {
    const info = STATUS_LABELS[item.status] || { text: item.status, cls: "badge-pending" };
    return `<span class="badge ${info.cls}">${info.text}</span>`;
  }

  function renderLoginPrompt(container) {
    container.innerHTML = `
      <div class="empty-box">
        <h2>Bạn chưa đăng nhập</h2>
        <p>Vui lòng đăng nhập để xem danh sách case, tạo câu hỏi và tra cứu guideline.</p>
        <a href="login.html" class="btn btn-primary">Đăng nhập ngay</a>
      </div>
    `;
  }

  // 1. Màn hình Danh sách & Tìm kiếm case
  async function renderCaseList(container, state) {
    let filterOptions;
    try {
      filterOptions = await global.M14Api.getFilterOptions();
    } catch (err) {
      if (err.needsLogin) return renderLoginPrompt(container);
      filterOptions = { projects: [], tags: [], releases: [] };
    }

    const projects = filterOptions.projects || [];
    if (state.filters.release_id && state.filters.release_id !== "all") {
      const release = (filterOptions.releases || []).find(
        (r) => String(r.id) === String(state.filters.release_id) && r.status === "published"
      );
      if (release && projects.some((p) => String(p.id) === String(release.project_id))) {
        state.filters.project_id = String(release.project_id);
        state.filters.scope = "all";
      } else {
        state.filters.release_id = "all";
      }
    }
    if (
      state.filters.project_id && state.filters.project_id !== "all"
      && !projects.some((p) => String(p.id) === String(state.filters.project_id))
    ) {
      state.filters.project_id = "all";
    }

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Danh sách &amp; Tìm kiếm Case</h1>
          <p class="page-subtitle">Tra cứu quyết định gán nhãn từ Backend API thật.</p>
        </div>
        <a href="#/cases/new" class="btn btn-primary">+ Tạo case mới</a>
      </div>

      ${global.M14Search.renderFilterBar(state.filters, filterOptions)}

      <div id="search-summary" class="helper-text" style="margin-bottom:10px;"></div>
      <div id="case-list-body">
        <div class="loading-box">Đang tải danh sách case...</div>
      </div>
    `;

    const listBody = container.querySelector("#case-list-body");
    const summaryEl = container.querySelector("#search-summary");

    let searchRequest = 0;
    async function loadAndDraw() {
      const request = ++searchRequest;
      const filters = { ...state.filters };
      const isCurrent = () => request === searchRequest
        && container.querySelector("#case-list-body") === listBody;
      summaryEl.textContent = "";
      listBody.innerHTML = `<div class="loading-box">Đang tải danh sách case...</div>`;
      try {
        const res = await global.M14Api.listCases(filters);
        if (!isCurrent()) return;
        const items = res.items || [];
        summaryEl.textContent = `Tìm thấy ${res.total ?? items.length} case.`;

        if (items.length === 0) {
          listBody.innerHTML = `
            <div class="empty-box">
              <p>Không tìm thấy case phù hợp với bộ lọc hiện tại.</p>
              <button type="button" id="empty-reset-btn" class="btn btn-secondary">Xóa bộ lọc</button>
              <a href="#/cases/new" class="btn btn-primary">+ Tạo case mới</a>
            </div>
          `;
          listBody.querySelector("#empty-reset-btn")?.addEventListener("click", () => {
            state.filters = global.M14Search.createDefaultFilters();
            renderCaseList(container, state);
          });
          return;
        }

        listBody.innerHTML = `<div class="case-list">
          ${items
            .map(
              (c) => `
            <a class="case-card" href="#/cases/${encodeURIComponent(c.id)}">
              ${
                c.image_url
                  ? `<img class="case-thumb" src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.title)}" loading="lazy" width="152" height="108" />`
                  : `<div class="case-thumb" style="display:flex;align-items:center;justify-content:center;color:#64748b;font-size:12px;">Không có ảnh</div>`
              }
              <div>
                <div class="case-card-top">
                  <h2 class="case-card-title">${escapeHtml(c.display_id)} · ${escapeHtml(c.title)}</h2>
                  ${renderStatusBadge(c)}
                </div>
                <p class="case-card-question">${escapeHtml(c.question)}</p>
                <div class="case-meta">
                  <span>Dự án: <strong>${escapeHtml(c.project_name)}</strong></span>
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
        if (!isCurrent()) return;
        if (err.needsLogin) return renderLoginPrompt(container);
        listBody.innerHTML = `
          <div class="alert-error">
            <strong>Không thể tải danh sách case:</strong> ${escapeHtml(err.message)}
          </div>
        `;
      }
    }

    global.M14Search.bindFilterEvents(container, state, loadAndDraw);
    await loadAndDraw();
  }

  // 2. Màn hình Tạo case mới (gửi multipart/form-data tới POST /api/cases)
  async function renderCreateCase(container) {
    let projects = [];
    try {
      const projRes = await global.M14Api.listProjects();
      projects = projRes.items || [];
    } catch (err) {
      if (err.needsLogin) return renderLoginPrompt(container);
    }

    container.innerHTML = `
      <div class="page-header">
        <div>
          <h1 class="page-title">Tạo Case mới</h1>
          <p class="page-subtitle">Gửi câu hỏi và ảnh minh họa trực tiếp lên Backend API.</p>
        </div>
        <a href="#/cases" class="btn btn-secondary">← Quay lại danh sách</a>
      </div>

      <div id="form-banner-error" class="alert-error" style="display:none;"></div>

      <form id="create-case-form" class="form-layout" novalidate>
        <div class="card">
          <div class="form-group">
            <label for="case-title">Tiêu đề case <span class="required">*</span></label>
            <input type="text" id="case-title" maxlength="200" placeholder="Vd: Người đi bộ bị che khuất sau xe buýt" />
            <div class="error-text" data-err="title"></div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="case-project">Dự án <span class="required">*</span></label>
              <select id="case-project">
                <option value="">-- Chọn dự án --</option>
                ${projects
                  .map(
                    (p) => `<option value="${escapeHtml(p.id)}">${escapeHtml(p.name)}</option>`
                  )
                  .join("")}
              </select>
              <div class="error-text" data-err="project_id"></div>
            </div>
            <div class="form-group">
              <label for="case-category">Đối tượng bounding box</label>
              <select id="case-category">
                <option value="">-- Chọn đối tượng --</option>
                <option value="person">person (Người)</option>
                <option value="vehicle">vehicle (Phương tiện)</option>
                <option value="other">other (Khác)</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label for="case-question">Câu hỏi / Điểm phân vân <span class="required">*</span></label>
            <textarea id="case-question" rows="4" placeholder="Mô tả rõ tình huống và câu hỏi cần Reviewer chốt..."></textarea>
            <div class="error-text" data-err="question"></div>
          </div>

          <div class="form-group">
            <label for="case-description">Mô tả bổ sung / Đề xuất (tùy chọn)</label>
            <textarea id="case-description" rows="2" placeholder="Gợi ý hướng xử lý hoặc bối cảnh thêm..."></textarea>
          </div>

          <div class="form-group">
            <label for="case-cvat">Link CVAT (tùy chọn, host hợp lệ: app.cvat.ai)</label>
            <input type="url" id="case-cvat" placeholder="https://app.cvat.ai/tasks/12/jobs/45?frame=185" />
            <div class="error-text" data-err="cvat_url"></div>
          </div>

          <div class="form-group">
            <label for="case-tags">Tags (phân cách bằng dấu phẩy, tối đa 10)</label>
            <input type="text" id="case-tags" placeholder="pedestrian, occluded, night" />
          </div>

          <div class="form-actions">
            <a href="#/cases" class="btn btn-secondary">Hủy</a>
            <button type="submit" id="btn-submit-case" class="btn btn-primary">Gửi case</button>
          </div>
        </div>

        <div class="card">
          <label for="case-image-file">Ảnh minh họa (1–5 file JPEG/PNG, ≤ 5MB) <span class="required">*</span></label>
          <div class="image-preview-box" id="image-preview-box">
            <span class="helper-text">Chưa chọn ảnh minh họa (JPEG hoặc PNG)</span>
          </div>
          <div class="form-group">
            <input type="file" id="case-image-file" accept="image/png,image/jpeg" multiple />
            <div class="error-text" data-err="images"></div>
          </div>
          <div class="form-group">
            <label for="case-source-ref">Nguồn ảnh (image_source_ref) <span class="required">*</span></label>
            <input type="text" id="case-source-ref" value="CVAT local capture" maxlength="500" />
            <div class="error-text" data-err="image_source_ref"></div>
          </div>
          <div class="form-group">
            <label for="case-source-note">Ghi chú quyền dùng ảnh (image_source_note) <span class="required">*</span></label>
            <input type="text" id="case-source-note" value="Ảnh mẫu nội bộ được phép chia sẻ cho M14" maxlength="2000" />
            <div class="error-text" data-err="image_source_note"></div>
          </div>
        </div>
      </form>
    `;

    const form = container.querySelector("#create-case-form");
    const fileInput = container.querySelector("#case-image-file");
    const previewBox = container.querySelector("#image-preview-box");
    const bannerErr = container.querySelector("#form-banner-error");
    const submitBtn = container.querySelector("#btn-submit-case");

    fileInput.addEventListener("change", () => {
      const file = fileInput.files?.[0];
      if (!file) {
        previewBox.innerHTML = `<span class="helper-text">Chưa chọn ảnh minh họa (JPEG hoặc PNG)</span>`;
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        previewBox.innerHTML = `<img src="${escapeHtml(String(reader.result || ""))}" alt="Preview ảnh minh họa" />`;
      };
      reader.readAsDataURL(file);
    });

    function clearErrors() {
      bannerErr.style.display = "none";
      container.querySelectorAll("[data-err]").forEach((el) => (el.textContent = ""));
    }

    function setFieldError(field, msg) {
      const errEl = container.querySelector(`[data-err="${field}"]`);
      if (errEl) errEl.textContent = msg;
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearErrors();

      const title = container.querySelector("#case-title").value.trim();
      const project_id = Number(container.querySelector("#case-project").value);
      const category = container.querySelector("#case-category").value || null;
      const question = container.querySelector("#case-question").value.trim();
      const description = container.querySelector("#case-description").value.trim();
      const cvat_url = container.querySelector("#case-cvat").value.trim() || null;
      const image_source_ref = container.querySelector("#case-source-ref").value.trim();
      const image_source_note = container.querySelector("#case-source-note").value.trim();
      const tags = container
        .querySelector("#case-tags")
        .value.split(",")
        .map((t) => t.trim())
        .filter(Boolean);
      const files = Array.from(fileInput.files || []);

      let valid = true;
      if (!title) {
        setFieldError("title", "Vui lòng nhập tiêu đề case.");
        valid = false;
      }
      if (!project_id) {
        setFieldError("project_id", "Vui lòng chọn dự án.");
        valid = false;
      }
      if (!question) {
        setFieldError("question", "Vui lòng nhập câu hỏi.");
        valid = false;
      }
      if (files.length === 0) {
        setFieldError("images", "Vui lòng chọn ít nhất 1 file ảnh JPEG hoặc PNG.");
        valid = false;
      }
      if (!image_source_ref) {
        setFieldError("image_source_ref", "Vui lòng nhập nguồn ảnh.");
        valid = false;
      }
      if (!image_source_note) {
        setFieldError("image_source_note", "Vui lòng nhập ghi chú quyền dùng ảnh.");
        valid = false;
      }

      if (!valid) return;

      submitBtn.disabled = true;
      submitBtn.textContent = "Đang gửi...";

      try {
        const created = await global.M14Api.createCase(
          {
            project_id,
            title,
            question,
            description,
            category,
            tags,
            cvat_url,
            image_source_ref,
            image_source_note,
          },
          files
        );
        global.M14Toast?.show(`Đã tạo case ${created.display_id} thành công!`, "success");
        global.location.hash = `#/cases/${encodeURIComponent(created.id)}`;
      } catch (err) {
        bannerErr.textContent = err.message || "Không thể tạo case. Vui lòng thử lại.";
        bannerErr.style.display = "block";
        global.M14Toast?.show(bannerErr.textContent, "error");
        submitBtn.disabled = false;
        submitBtn.textContent = "Gửi case";
      }
    });
  }

  // 3. Màn hình Chi tiết case + Form Review (khi có quyền can_review)
  async function renderCaseDetail(container, caseId, openImageModal) {
    container.innerHTML = `<div class="loading-box">Đang tải chi tiết case...</div>`;

    try {
      const c = await global.M14Api.getCase(caseId);
      const validCvatUrl = Boolean(
        global.M14CvatLink && global.M14CvatLink.isValidCvatUrl(c.cvat_url)
      );

      container.innerHTML = `
        <div class="page-header">
          <div>
            <p class="page-subtitle">${escapeHtml(c.display_id)} · Dự án: <strong>${escapeHtml(c.project_name)}</strong> · Tạo bởi ${escapeHtml(c.created_by_name)} (${formatDate(c.created_at)})</p>
            <h1 class="page-title">${escapeHtml(c.title)}</h1>
          </div>
          <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
            ${renderStatusBadge(c)}
            <a href="#/history/${encodeURIComponent(c.id)}" class="btn btn-secondary">Lịch sử case</a>
            <a href="#/cases" class="btn btn-secondary">← Danh sách</a>
          </div>
        </div>

        <div class="detail-grid">
          <div class="card">
            <h2 class="section-title">Ảnh minh họa &amp; Liên kết CVAT</h2>
            ${
              c.image_url
                ? `<img id="detail-case-img" class="detail-image" src="${escapeHtml(c.image_url)}" alt="${escapeHtml(c.title)}" />`
                : `<div class="empty-box">Case này chưa có ảnh đính kèm.</div>`
            }
            <p class="helper-text">Click vào ảnh để phóng to.</p>
            <div style="margin-top:12px;">
              <strong>Link CVAT:</strong><br/>
              <span class="helper-text" style="word-break:break-all;">${escapeHtml(c.cvat_url || "Chưa gắn link CVAT")}</span>
              ${
                validCvatUrl
                  ? `<div style="margin-top:10px;"><a href="${escapeHtml(c.cvat_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">Mở trên CVAT ↗</a></div>`
                  : ""
              }
            </div>
          </div>

          <div style="display:flex; flex-direction:column; gap:16px;">
            <div class="card">
              <h2 class="section-title">Câu hỏi &amp; Bối cảnh</h2>
              <p style="margin-top:0;">${escapeHtml(c.question)}</p>
              ${c.description ? `<p class="helper-text"><strong>Mô tả thêm:</strong> ${escapeHtml(c.description)}</p>` : ""}
              <div class="case-meta" style="margin-top:10px;">
                <span>Đối tượng: <strong>${escapeHtml(c.category || "—")}</strong></span>
                <span>Version dòng: <strong>v${escapeHtml(c.row_version)}</strong></span>
                ${(c.tags || []).map((t) => `<span class="tag-chip">#${escapeHtml(t)}</span>`).join("")}
              </div>
            </div>

            <div class="card">
              <h2 class="section-title">Quyết định chính thức</h2>
              ${
                c.decision_text
                  ? `<div class="decision-box">
                      <p style="margin:0 0 8px;"><strong>Kết luận:</strong> ${escapeHtml(c.decision_text)}</p>
                      <p style="margin:0 0 8px;"><strong>Lý do:</strong> ${escapeHtml(c.decision_rationale)}</p>
                      <p class="helper-text" style="margin:0;">Reviewer: ${escapeHtml(c.reviewed_by_name)} · ${formatDate(c.reviewed_at)}</p>
                    </div>
                    ${
                      c.effective_decision?.release_item_id && c.effective_decision?.id
                        ? `<div style="margin-top:12px;">
                            <button type="button" id="btn-record-reuse" class="btn btn-primary">Áp dụng quyết định (Ghi reuse)</button>
                          </div>`
                        : `<p class="helper-text" style="margin:10px 0 0;">Chờ phát hành release để ghi nhận áp dụng (reuse).</p>`
                    }`
                  : `<div class="pending-box">
                      <p style="margin:0;">Chưa có quyết định duyệt chính thức (Trạng thái: <strong>${escapeHtml(c.status)}</strong>).</p>
                    </div>`
              }
            </div>

            ${
              c.permissions?.can_edit && c.permissions?.can_resubmit
                ? `<div class="card">
                    <h2 class="section-title">Bổ sung và gửi lại case</h2>
                    <p class="helper-text">Cập nhật thông tin reviewer yêu cầu, rồi gửi lại để duyệt.</p>
                    <div id="resubmit-error" class="alert-error" role="alert" style="display:none;"></div>
                    <form id="case-resubmit-form">
                      <div class="form-group"><label for="resubmit-title">Tiêu đề</label>
                        <input id="resubmit-title" value="${escapeHtml(c.title)}" maxlength="200" required /></div>
                      <div class="form-group"><label for="resubmit-question">Câu hỏi</label>
                        <textarea id="resubmit-question" rows="3" maxlength="10000" required>${escapeHtml(c.question)}</textarea></div>
                      <div class="form-group"><label for="resubmit-description">Thông tin bổ sung</label>
                        <textarea id="resubmit-description" rows="3" maxlength="10000">${escapeHtml(c.description || "")}</textarea></div>
                      <div class="form-group"><label for="resubmit-cvat">Link CVAT</label>
                        <input id="resubmit-cvat" value="${escapeHtml(c.cvat_url || "")}" maxlength="2048" /></div>
                      <div class="form-group"><label for="resubmit-tags">Tags (phân cách bằng dấu phẩy)</label>
                        <input id="resubmit-tags" value="${escapeHtml((c.tags || []).join(", "))}" /></div>
                      <div class="form-group"><label for="resubmit-images">Ảnh bổ sung (không bắt buộc)</label>
                        <input type="file" id="resubmit-images" accept="image/jpeg,image/png" multiple /></div>
                      <div class="form-group"><label for="resubmit-source-ref">Nguồn ảnh bổ sung</label>
                        <input id="resubmit-source-ref" maxlength="500" /></div>
                      <div class="form-group"><label for="resubmit-source-note">Ghi chú quyền dùng ảnh bổ sung</label>
                        <input id="resubmit-source-note" maxlength="2000" /></div>
                      <div style="display:flex; gap:8px; flex-wrap:wrap;">
                        <button type="submit" id="btn-resubmit-case" class="btn btn-primary">Lưu bổ sung và gửi lại</button>
                        <button type="button" id="btn-refresh-case" class="btn btn-secondary">Tải lại dữ liệu</button>
                      </div>
                    </form>
                  </div>`
                : ""
            }

            ${
              c.permissions?.can_review
                ? `<div class="card">
                    <div class="case-card-top" style="margin-bottom:10px;">
                      <h2 class="section-title" style="margin:0;">
                        ${c.status === "resolved" ? "Cập nhật quyết định" : "Review quyết định"}
                      </h2>
                      ${
                        c.status === "resolved"
                          ? `<button type="button" id="btn-toggle-update-review" class="btn btn-secondary">Thay đổi quyết định</button>`
                          : ""
                      }
                    </div>
                    <div id="review-form-wrapper" ${c.status === "resolved" ? "hidden" : ""}>
                      <div id="review-error" class="alert-error" style="display:none;"></div>
                      <form id="review-form">
                        <div class="form-group">
                          <label for="review-action">Hành động</label>
                          <select id="review-action">
                            <option value="approve">Duyệt (approve)</option>
                            <option value="request_info">Yêu cầu bổ sung (request_info)</option>
                            <option value="reject">Từ chối (reject)</option>
                          </select>
                        </div>
                        <div class="form-group">
                          <label for="review-decision">Kết luận quyết định (bắt buộc khi Duyệt)</label>
                          <textarea id="review-decision" rows="2" placeholder="Nhập quy tắc gán nhãn chính thức..."></textarea>
                        </div>
                        <div class="form-group">
                          <label for="review-guideline-ref">Mã tham chiếu Guideline (bắt buộc khi Duyệt)</label>
                          <input type="text" id="review-guideline-ref" maxlength="500" placeholder="Vd: GL-ADAS-01" />
                        </div>
                        <div class="form-group">
                          <label for="review-reason">Lý do / Ghi chú <span class="required">*</span></label>
                          <textarea id="review-reason" rows="2" placeholder="Nêu căn cứ hoặc yêu cầu bổ sung..." required></textarea>
                        </div>
                        <div style="display:flex; gap:8px; justify-content:flex-end;">
                          ${
                            c.status === "resolved"
                              ? `<button type="button" id="btn-cancel-update-review" class="btn btn-secondary">Đóng</button>`
                              : ""
                          }
                          <button type="submit" id="btn-submit-review" class="btn btn-primary">
                            ${c.status === "resolved" ? "Xác nhận cập nhật review" : "Xác nhận Review"}
                          </button>
                        </div>
                      </form>
                    </div>
                  </div>`
                : ""
            }
          </div>
        </div>
      `;

      const imgEl = container.querySelector("#detail-case-img");
      imgEl?.setAttribute("tabindex", "0");
      imgEl?.setAttribute("role", "button");
      imgEl?.setAttribute("aria-label", "Phóng to ảnh minh họa");
      imgEl?.addEventListener("click", () => openImageModal(c.image_url, `${c.display_id} · ${c.title}`));
      imgEl?.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openImageModal(c.image_url, `${c.display_id} · ${c.title}`);
        }
      });
      imgEl?.addEventListener("error", () => {
        imgEl.alt = "Không tải được ảnh minh họa";
      });

      if (c.permissions?.can_edit && c.permissions?.can_resubmit) {
        const form = container.querySelector("#case-resubmit-form");
        const submit = container.querySelector("#btn-resubmit-case");
        const refresh = container.querySelector("#btn-refresh-case");
        const error = container.querySelector("#resubmit-error");
        const images = container.querySelector("#resubmit-images");
        let current = c;
        let pending = false;
        refresh.addEventListener("click", () => {
          if (!pending) return renderCaseDetail(container, caseId, openImageModal);
        });
        form.addEventListener("submit", async (event) => {
          event.preventDefault();
          if (pending) return;
          error.style.display = "none";
          const title = container.querySelector("#resubmit-title").value.trim();
          const question = container.querySelector("#resubmit-question").value.trim();
          const description = container.querySelector("#resubmit-description").value.trim();
          const cvat_url = container.querySelector("#resubmit-cvat").value.trim() || null;
          const tags = [...new Set(container.querySelector("#resubmit-tags").value
            .split(",").map(tag => tag.trim().toLowerCase()).filter(Boolean))];
          const files = Array.from(images.files || []);
          const sourceRef = container.querySelector("#resubmit-source-ref").value.trim();
          const sourceNote = container.querySelector("#resubmit-source-note").value.trim();
          if (!title || !question || (files.length && (!sourceRef || !sourceNote))) {
            error.textContent = "Nhập đủ tiêu đề, câu hỏi; ảnh bổ sung cần nguồn và ghi chú quyền dùng.";
            error.style.display = "block";
            return;
          }
          pending = true;
          submit.disabled = refresh.disabled = true;
          submit.textContent = "Đang lưu và gửi lại...";
          try {
            const changes = {};
            for (const [key, value] of Object.entries({ title, question, description, cvat_url, tags })) {
              if (JSON.stringify(value) !== JSON.stringify(current[key])) changes[key] = value;
            }
            if (Object.keys(changes).length) {
              current = await global.M14Api.updateCase(c.id, { expected_version: current.row_version, ...changes });
            }
            if (files.length) {
              const uploaded = await global.M14Api.addCaseAttachments(c.id, current.row_version, files, sourceRef, sourceNote);
              current = { ...current, row_version: uploaded.row_version, attachments: uploaded.attachments };
              images.value = "";
            }
            current = await global.M14Api.resubmitCase(c.id, current.row_version);
            global.M14Toast?.show("Đã gửi lại case để reviewer duyệt.", "success");
            // A late response must not replace another route the user has opened.
            if (container.querySelector("#case-resubmit-form") === form) {
              await renderCaseDetail(container, caseId, openImageModal);
            }
          } catch (err) {
            error.textContent = err.message || "Chưa gửi lại được. Có thể tải lại dữ liệu để kiểm tra phiên bản mới.";
            error.style.display = "block";
          } finally {
            pending = false;
            submit.disabled = refresh.disabled = false;
            submit.textContent = "Lưu bổ sung và gửi lại";
          }
        });
      }

      const toggleUpdateBtn = container.querySelector("#btn-toggle-update-review");
      const reuseBtn = container.querySelector("#btn-record-reuse");
      reuseBtn?.addEventListener("click", () => {
        global.M14Reuse?.open({
          release_item_id: c.effective_decision.release_item_id,
          revision_id: c.effective_decision.id,
          label: `${c.display_id} · ${c.title}`,
          default_cvat_url: c.cvat_url || "",
        });
      });
      const cancelUpdateBtn = container.querySelector("#btn-cancel-update-review");
      const reviewWrapper = container.querySelector("#review-form-wrapper");

      toggleUpdateBtn?.addEventListener("click", () => {
        if (reviewWrapper) reviewWrapper.hidden = false;
        toggleUpdateBtn.hidden = true;
      });
      cancelUpdateBtn?.addEventListener("click", () => {
        if (reviewWrapper) reviewWrapper.hidden = true;
        if (toggleUpdateBtn) toggleUpdateBtn.hidden = false;
      });

      const reviewForm = container.querySelector("#review-form");
      reviewForm?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const errBox = container.querySelector("#review-error");
        const btn = container.querySelector("#btn-submit-review");
        const isUpdate = c.status === "resolved";
        const defaultBtnText = isUpdate ? "Xác nhận cập nhật review" : "Xác nhận Review";
        errBox.style.display = "none";

        const action = container.querySelector("#review-action").value;
        const decision_text = container.querySelector("#review-decision").value.trim() || null;
        const guideline_ref = container.querySelector("#review-guideline-ref").value.trim() || null;
        const reason = container.querySelector("#review-reason").value.trim();

        if (!reason) {
          errBox.textContent = "Vui lòng nhập lý do review.";
          errBox.style.display = "block";
          return;
        }
        if (action === "approve" && (!decision_text || !guideline_ref)) {
          errBox.textContent = "Khi Duyệt cần nhập đủ Kết luận quyết định và Mã tham chiếu Guideline.";
          errBox.style.display = "block";
          return;
        }

        const confirmed = await global.M14Confirm.ask(
          isUpdate ? "Xác nhận cập nhật quyết định" : "Xác nhận duyệt quyết định",
          isUpdate
            ? "Bạn có chắc chắn muốn thay đổi quyết định chính thức? Hệ thống sẽ tạo một revision mới thay thế bản hiện tại."
            : "Bạn có chắc chắn muốn gửi quyết định review này cho case?",
          isUpdate ? "Cập nhật quyết định" : "Xác nhận gửi"
        );
        if (!confirmed) return;

        btn.disabled = true;
        btn.textContent = "Đang gửi...";
        try {
          const reviewPayload = {
            expected_version: c.row_version,
            action,
            reason,
            decision_text: action === "approve" ? decision_text : null,
            guideline_ref: action === "approve" ? guideline_ref : null,
          };
          if (action === "approve" && isUpdate && c.latest_decision?.id) {
            reviewPayload.supersedes_revision_id = c.latest_decision.id;
            reviewPayload.change_reason = reason;
          }
          await global.M14Api.submitReview(c.id, reviewPayload);
          global.M14Toast?.show(
            isUpdate
              ? "Đã cập nhật quyết định (revision mới) thành công!"
              : "Đã lưu quyết định review thành công!",
            "success"
          );
          await renderCaseDetail(container, caseId, openImageModal);
        } catch (err) {
          errBox.textContent = err.message || "Không thể gửi review.";
          errBox.style.display = "block";
          global.M14Toast?.show(errBox.textContent, "error");
          btn.disabled = false;
          btn.textContent = defaultBtnText;
        }
      });
    } catch (err) {
      if (err.needsLogin) return renderLoginPrompt(container);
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
