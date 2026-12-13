/**
 * M14 API Client — Đã nối Backend thật (FastAPI + M14Auth cookie/CSRF).
 */
(function (global) {
  const CONFIG = {
    USE_MOCK: false,
    API_BASE_URL: "/api",
  };

  async function requestRealApi(path, options = {}) {
    if (!global.M14Auth) {
      throw new Error("Thiếu module xác thực M14Auth (js/auth.js).");
    }
    const fullPath = path.startsWith("/api/") ? path : `${CONFIG.API_BASE_URL}${path}`;
    try {
      return await global.M14Auth.request(fullPath, options);
    } catch (err) {
      if (err.status === 401) {
        err.needsLogin = true;
      }
      throw err;
    }
  }

  function normalizeCase(c) {
    const decision = c.effective_decision || c.latest_decision || null;
    const firstAttachment = (c.attachments && c.attachments[0]) || null;
    return {
      ...c,
      display_id: c.case_code || `CASE-${c.id}`,
      project_name: c.project?.name || "—",
      image_url: c.thumbnail_url || firstAttachment?.url || "",
      created_by_name: c.created_by?.display_name || "—",
      decision_text: decision?.decision_text || null,
      decision_rationale: decision?.rationale || null,
      decision_guideline_ref: decision?.guideline_ref || null,
      reviewed_by_name: decision?.approved_by?.display_name || null,
      reviewed_at: decision?.approved_at || null,
    };
  }

  const M14Api = {
    isMockMode() {
      return CONFIG.USE_MOCK;
    },

    async listProjects() {
      return requestRealApi("/projects?page=1&page_size=100");
    },

    async listCases(filters = {}) {
      const params = new URLSearchParams();
      if ((filters.q || "").trim()) params.set("q", filters.q.trim());
      if (filters.project_id && filters.project_id !== "all") {
        params.set("project_id", String(filters.project_id));
      }
      if (filters.tag && filters.tag !== "all") {
        params.set("tag", String(filters.tag));
      }
      if (filters.status && filters.status !== "all") {
        params.set("status", String(filters.status));
      }
      if (filters.scope && filters.scope !== "all") {
        params.set("scope", String(filters.scope));
      }
      if (filters.release_id && filters.release_id !== "all") {
        params.set("release_id", String(filters.release_id));
      }
      params.set("page", String(filters.page || 1));
      params.set("page_size", String(filters.page_size || 20));

      const res = await requestRealApi(`/cases?${params.toString()}`);
      return {
        ...res,
        items: (res.items || []).map(normalizeCase),
      };
    },

    async getFilterOptions() {
      const [projRes, casesRes, relRes] = await Promise.all([
        this.listProjects().catch(() => ({ items: [] })),
        this.listCases({ page: 1, page_size: 100 }).catch(() => ({ items: [] })),
        this.listReleases().catch(() => ({ items: [] })),
      ]);

      const projects = projRes.items || [];
      const tags = Array.from(
        new Set((casesRes.items || []).flatMap((c) => c.tags || []))
      ).sort();
      const releases = relRes.items || [];

      return { projects, tags, releases };
    },

    async getCase(caseId) {
      const res = await requestRealApi(`/cases/${encodeURIComponent(caseId)}`);
      return normalizeCase(res);
    },

    async createCase(payload, files) {
      const formData = new FormData();
      formData.append("metadata", JSON.stringify(payload));
      for (const file of files) {
        formData.append("images", file);
      }
      const res = await requestRealApi("/cases", {
        method: "POST",
        body: formData,
      });
      return normalizeCase(res);
    },

    async updateCase(caseId, payload) {
      const res = await requestRealApi(`/cases/${encodeURIComponent(caseId)}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      return normalizeCase(res);
    },

    async addCaseAttachments(caseId, expectedVersion, files, sourceRef, sourceNote) {
      const body = new FormData();
      body.append("expected_version", String(expectedVersion));
      body.append("image_source_ref", sourceRef);
      body.append("image_source_note", sourceNote);
      for (const file of files) body.append("images", file);
      // This endpoint returns an attachment/version delta, not a full CaseDetail.
      return requestRealApi(`/cases/${encodeURIComponent(caseId)}/attachments`, {
        method: "POST", body,
      });
    },

    async resubmitCase(caseId, expectedVersion) {
      return normalizeCase(await requestRealApi(`/cases/${encodeURIComponent(caseId)}/resubmit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ expected_version: expectedVersion }),
      }));
    },

    async submitReview(caseId, payload) {
      const res = await requestRealApi(`/cases/${encodeURIComponent(caseId)}/reviews`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      return res;
    },

    async listReleases() {
      return requestRealApi("/guideline-releases?page=1&page_size=50");
    },

    async getReleaseSnapshot(releaseId) {
      return requestRealApi(`/guideline-releases/${encodeURIComponent(releaseId)}`);
    },

    async getCaseHistory(caseId) {
      return requestRealApi(`/cases/${encodeURIComponent(caseId)}/history?page=1&page_size=50`);
    },

    async recordReuseEvent(payload) {
      return requestRealApi("/reuse-events", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    },

    getExportUrl(releaseId, format = "markdown") {
      return `${CONFIG.API_BASE_URL}/guideline-releases/${encodeURIComponent(
        releaseId
      )}/export?format=${encodeURIComponent(format)}`;
    },
  };

  global.M14Api = M14Api;
})(window);
