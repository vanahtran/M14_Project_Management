/**
 * M14 API Client (T08)
 * - Chế độ mặc định: USE_MOCK = true (lưu tạm trong localStorage để test luồng tạo & xem case ngay).
 * - Khi Backend T09 sẵn sàng: đặt USE_MOCK = false và cấu hình API_BASE_URL.
 */
(function (global) {
  const CONFIG = {
    USE_MOCK: true,
    API_BASE_URL: "http://127.0.0.1:8000/api",
    STORAGE_KEY: "m14_mock_cases_v1",
  };

  function makePlaceholderSvg(label, bg) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">
      <rect width="640" height="360" fill="${bg}"/>
      <rect x="180" y="90" width="120" height="190" fill="none" stroke="#22c55e" stroke-width="4" stroke-dasharray="8,4"/>
      <text x="186" y="80" fill="#22c55e" font-family="Arial" font-size="16" font-weight="bold">person (occluded?)</text>
      <text x="32" y="330" fill="#e2e8f0" font-family="Arial" font-size="16">${label}</text>
    </svg>`;
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  const SEED_CASES = [
    {
      id: "CASE-001",
      title: "Người đi bộ bị che khuất 60% sau cột điện",
      project: "ADAS-Street-2026",
      category: "person",
      question:
        "Có vẽ bounding box bao cả phần thân bị cột điện che khuất không hay chỉ vẽ phần nhìn thấy?",
      proposed_decision: "Vẽ ước lượng toàn thân và bật thuộc tính occluded=true.",
      cvat_url: "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
      image_url: makePlaceholderSvg("CASE-001 · Người đi bộ sau cột điện", "#1e293b"),
      tags: ["pedestrian", "occluded"],
      status: "approved",
      guideline_version: "v1.0",
      decision: "Vẽ box bao gồm phần nhìn thấy + phần thân ước lượng hợp lý.",
      rationale: "Giữ kích thước chuẩn cho model ADAS phát hiện người đi bộ; bắt buộc gắn occluded=true.",
      created_by: "Tạ Xuân Anh Vũ",
      created_at: "2026-12-03T09:30:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-04T14:15:00+07:00",
    },
    {
      id: "CASE-002",
      title: "Xe máy chở hàng cồng kềnh ban đêm",
      project: "ADAS-Street-2026",
      category: "vehicle",
      question:
        "Phần hàng hóa nhô ra phía sau yên xe máy có tính vào bounding box của phương tiện không?",
      proposed_decision: "Bao gồm hàng hóa cố định trên xe để tránh va chạm.",
      cvat_url: "https://app.cvat.ai/tasks/12/jobs/45?frame=92",
      image_url: makePlaceholderSvg("CASE-002 · Xe máy chở hàng ban đêm", "#0f172a"),
      tags: ["vehicle", "night", "cargo"],
      status: "pending",
      guideline_version: null,
      decision: null,
      rationale: null,
      created_by: "Nguyễn Huy Thiên Hòa",
      created_at: "2026-12-05T16:20:00+07:00",
      reviewed_by: null,
      reviewed_at: null,
    },
    {
      id: "CASE-003",
      title: "Hình phản chiếu người trên kính cửa hàng ven đường",
      project: "ADAS-Urban-Night",
      category: "person",
      question: "Có gán nhãn bounding box cho bóng người phản chiếu trên kính cửa hàng không?",
      proposed_decision: "Không gán nhãn vì không phải người thật trên lòng đường/vỉa hè.",
      cvat_url: "https://app.cvat.ai/tasks/14/jobs/41?frame=304",
      image_url: makePlaceholderSvg("CASE-003 · Phản chiếu trên kính", "#334155"),
      tags: ["pedestrian", "reflection"],
      status: "rejected",
      guideline_version: null,
      decision: null,
      rationale: "Cần bổ sung ảnh crop rõ vùng kính cửa hàng và frame liền trước để đối chiếu.",
      created_by: "Tạ Xuân Anh Vũ",
      created_at: "2026-12-04T11:00:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-05T10:00:00+07:00",
    },
  ];

  function loadMockCases() {
    const raw = localStorage.getItem(CONFIG.STORAGE_KEY);
    if (!raw) {
      localStorage.setItem(CONFIG.STORAGE_KEY, JSON.stringify(SEED_CASES));
      return [...SEED_CASES];
    }
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [...SEED_CASES];
    } catch {
      return [...SEED_CASES];
    }
  }

  function saveMockCases(cases) {
    localStorage.setItem(CONFIG.STORAGE_KEY, JSON.stringify(cases));
  }

  async function requestRealApi(path, options = {}) {
    const res = await fetch(`${CONFIG.API_BASE_URL}${path}`, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.detail || `Lỗi API (${res.status})`);
      err.status = res.status;
      err.fieldErrors = data.field_errors || null;
      throw err;
    }
    return data;
  }

  const M14Api = {
    isMockMode() {
      return CONFIG.USE_MOCK;
    },

    resetMockData() {
      localStorage.setItem(CONFIG.STORAGE_KEY, JSON.stringify(SEED_CASES));
      return [...SEED_CASES];
    },

    async listCases(filters = {}) {
      if (!CONFIG.USE_MOCK) {
        const params = new URLSearchParams();
        Object.entries(filters).forEach(([k, v]) => {
          if (v && v !== "all") params.set(k, v);
        });
        const query = params.toString();
        return requestRealApi(`/cases${query ? "?" + query : ""}`);
      }

      const q = (filters.q || "").trim().toLowerCase();
      const project = filters.project || "all";
      const status = filters.status || "all";

      const items = loadMockCases().filter((item) => {
        if (project !== "all" && item.project !== project) return false;
        if (status !== "all" && item.status !== status) return false;
        if (q) {
          const haystack = [
            item.id,
            item.title,
            item.question,
            item.decision || "",
            (item.tags || []).join(" "),
          ]
            .join(" ")
            .toLowerCase();
          if (!haystack.includes(q)) return false;
        }
        return true;
      });

      return { items, total: items.length };
    },

    async getCase(caseId) {
      if (!CONFIG.USE_MOCK) {
        return requestRealApi(`/cases/${encodeURIComponent(caseId)}`);
      }
      const found = loadMockCases().find((c) => c.id === caseId);
      if (!found) {
        const err = new Error("Không tìm thấy case này.");
        err.status = 404;
        throw err;
      }
      return found;
    },

    async createCase(payload) {
      if (!CONFIG.USE_MOCK) {
        return requestRealApi("/cases", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }

      const cases = loadMockCases();
      const nextNum = cases.length + 1;
      const id = `CASE-${String(nextNum).padStart(3, "0")}`;
      const newCase = {
        id,
        title: payload.title,
        project: payload.project,
        category: payload.category,
        question: payload.question,
        proposed_decision: payload.proposed_decision || "",
        cvat_url: payload.cvat_url,
        image_url: payload.image_url,
        tags: payload.tags || [],
        status: "pending",
        guideline_version: null,
        decision: null,
        rationale: null,
        created_by: "Nguyễn Huy Thiên Hòa",
        created_at: new Date().toISOString(),
        reviewed_by: null,
        reviewed_at: null,
      };
      cases.unshift(newCase);
      saveMockCases(cases);
      return newCase;
    },
  };

  global.M14Api = M14Api;
})(window);
