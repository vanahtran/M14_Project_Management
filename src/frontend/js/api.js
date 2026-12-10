/**
 * M14 API Client (T08 + T14 + T19)
 * - Chế độ mặc định: USE_MOCK = true (mock đầy đủ API & dữ liệu trong lúc chờ Backend Minh T09/T17).
 * - Khi Backend sẵn sàng: đặt USE_MOCK = false và cấu hình API_BASE_URL.
 */
(function (global) {
  const CONFIG = {
    USE_MOCK: true,
    API_BASE_URL: "http://127.0.0.1:8000/api",
    STORAGE_KEY: "m14_mock_cases_v2",
  };

  function makePlaceholderSvg(label, bg) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">
      <rect width="640" height="360" fill="${bg}"/>
      <rect x="180" y="90" width="120" height="190" fill="none" stroke="#22c55e" stroke-width="4" stroke-dasharray="8,4"/>
      <text x="186" y="80" fill="#22c55e" font-family="Arial" font-size="16" font-weight="bold">ADAS bounding box</text>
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
      guideline_version: "v1.1",
      revision_id: "REV-001-2",
      decision: "Vẽ box bao gồm phần nhìn thấy + phần thân ước lượng hợp lý (bổ sung quy tắc chiều cao tối thiểu 20px).",
      rationale: "Cập nhật từ v1.0: thêm ngưỡng 20px để tránh nhiễu ở khoảng cách xa; bắt buộc gắn occluded=true.",
      created_by: "Tạ Xuân Anh Vũ",
      created_at: "2026-12-03T09:30:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-09T10:15:00+07:00",
    },
    {
      id: "CASE-001-OLD",
      title: "Người đi bộ bị che khuất (quyết định cũ v1.0)",
      project: "ADAS-Street-2026",
      category: "person",
      question:
        "Quyết định v1.0 cũ cho người đi bộ bị che khuất sau cột điện.",
      proposed_decision: "Vẽ ước lượng toàn thân.",
      cvat_url: "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
      image_url: makePlaceholderSvg("CASE-001-OLD · Bản v1.0 đã thay thế", "#334155"),
      tags: ["pedestrian", "occluded"],
      status: "superseded",
      guideline_version: "v1.0",
      revision_id: "REV-001-1",
      superseded_by: "CASE-001",
      decision: "Vẽ box bao gồm phần nhìn thấy + phần thân ước lượng hợp lý.",
      rationale: "Đã được thay thế bởi REV-001-2 (v1.1) để bổ sung ngưỡng chiều cao 20px.",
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
      revision_id: null,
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
      revision_id: null,
      decision: null,
      rationale: "Cần bổ sung ảnh crop rõ vùng kính cửa hàng và frame liền trước để đối chiếu.",
      created_by: "Tạ Xuân Anh Vũ",
      created_at: "2026-12-04T11:00:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-05T10:00:00+07:00",
    },
    {
      id: "CASE-004",
      title: "Người đi xe đạp dẫn bộ qua vạch sang đường",
      project: "ADAS-Street-2026",
      category: "person",
      question: "Khi người xuống xe dắt xe đạp qua đường thì gán nhãn pedestrian hay cyclist?",
      proposed_decision: "Gán pedestrian cho người và bicycle riêng cho xe.",
      cvat_url: "https://app.cvat.ai/tasks/12/jobs/48?frame=210",
      image_url: makePlaceholderSvg("CASE-004 · Dẫn bộ xe đạp", "#1e3a8a"),
      tags: ["pedestrian", "bicycle"],
      status: "approved",
      guideline_version: "v1.0",
      revision_id: "REV-004-1",
      decision: "Gán tách riêng person (pedestrian) và bicycle khi người không ngồi trên yên xe.",
      rationale: "Phù hợp hành vi di chuyển tốc độ đi bộ trên vạch sang đường.",
      created_by: "Tạ Xuân Anh Vũ",
      created_at: "2026-12-04T08:15:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-04T15:00:00+07:00",
    },
    {
      id: "CASE-005",
      title: "Đèn pha ô tô gây lóa phần đầu xe ngược chiều ban đêm",
      project: "ADAS-Urban-Night",
      category: "vehicle",
      question: "Khi đèn pha làm lóa mất viền cản trước, có ước lượng mép xe theo bóng bánh xe không?",
      proposed_decision: "Có, bám theo mép lốp xe và phần thân còn nhận diện được.",
      cvat_url: "https://app.cvat.ai/tasks/14/jobs/50?frame=77",
      image_url: makePlaceholderSvg("CASE-005 · Đèn pha ban đêm", "#312e81"),
      tags: ["vehicle", "night", "glare"],
      status: "approved",
      guideline_version: "v1.1",
      revision_id: "REV-005-1",
      decision: "Ước lượng mép dưới theo vị trí tiếp xúc lốp xe với mặt đường, không kéo quá vệt sáng.",
      rationale: "Tránh bounding box phình to do quầng sáng đèn pha ban đêm.",
      created_by: "Nguyễn Thế Tùng",
      created_at: "2026-12-08T19:00:00+07:00",
      reviewed_by: "Trần Anh Văn",
      reviewed_at: "2026-12-09T11:30:00+07:00",
    },
  ];

  // Snapshot bất biến cho các phiên bản guideline (T19 - TC06)
  const MOCK_RELEASES = [
    {
      release_id: "REL-v1.1",
      version: "v1.1",
      title: "Guideline ADAS v1.1 — Bổ sung ngưỡng che khuất & ban đêm",
      published_by: "Trần Anh Văn",
      published_at: "2026-12-09T12:00:00+07:00",
      status: "active",
      notes: "Cập nhật CASE-001 (thêm ngưỡng 20px) và bổ sung CASE-005 (lóa đèn ban đêm).",
      items: [
        {
          case_id: "CASE-001",
          revision_id: "REV-001-2",
          title: "Người đi bộ bị che khuất 60% sau cột điện",
          category: "person",
          decision:
            "Vẽ box bao gồm phần nhìn thấy + phần thân ước lượng hợp lý (bổ sung quy tắc chiều cao tối thiểu 20px).",
          rationale:
            "Cập nhật từ v1.0: thêm ngưỡng 20px để tránh nhiễu ở khoảng cách xa; bắt buộc gắn occluded=true.",
          reviewed_by: "Trần Anh Văn",
          reviewed_at: "2026-12-09T10:15:00+07:00",
          replaces_revision_id: "REV-001-1",
        },
        {
          case_id: "CASE-004",
          revision_id: "REV-004-1",
          title: "Người đi xe đạp dẫn bộ qua vạch sang đường",
          category: "person",
          decision: "Gán tách riêng person (pedestrian) và bicycle khi người không ngồi trên yên xe.",
          rationale: "Phù hợp hành vi di chuyển tốc độ đi bộ trên vạch sang đường.",
          reviewed_by: "Trần Anh Văn",
          reviewed_at: "2026-12-04T15:00:00+07:00",
          replaces_revision_id: null,
        },
        {
          case_id: "CASE-005",
          revision_id: "REV-005-1",
          title: "Đèn pha ô tô gây lóa phần đầu xe ngược chiều ban đêm",
          category: "vehicle",
          decision:
            "Ước lượng mép dưới theo vị trí tiếp xúc lốp xe với mặt đường, không kéo quá vệt sáng.",
          rationale: "Tránh bounding box phình to do quầng sáng đèn pha ban đêm.",
          reviewed_by: "Trần Anh Văn",
          reviewed_at: "2026-12-09T11:30:00+07:00",
          replaces_revision_id: null,
        },
      ],
    },
    {
      release_id: "REL-v1.0",
      version: "v1.0",
      title: "Guideline ADAS v1.0 — Bản phát hành đầu tiên",
      published_by: "Trần Anh Văn",
      published_at: "2026-12-04T16:00:00+07:00",
      status: "archived",
      notes: "Snapshot bất biến tuần 1 gồm các quy tắc người đi bộ che khuất và dẫn bộ xe đạp.",
      items: [
        {
          case_id: "CASE-001",
          revision_id: "REV-001-1",
          title: "Người đi bộ bị che khuất 60% sau cột điện",
          category: "person",
          decision: "Vẽ box bao gồm phần nhìn thấy + phần thân ước lượng hợp lý.",
          rationale: "Giữ kích thước chuẩn cho model ADAS phát hiện người đi bộ; bắt buộc gắn occluded=true.",
          reviewed_by: "Trần Anh Văn",
          reviewed_at: "2026-12-04T14:15:00+07:00",
          replaces_revision_id: null,
        },
        {
          case_id: "CASE-004",
          revision_id: "REV-004-1",
          title: "Người đi xe đạp dẫn bộ qua vạch sang đường",
          category: "person",
          decision: "Gán tách riêng person (pedestrian) và bicycle khi người không ngồi trên yên xe.",
          rationale: "Phù hợp hành vi di chuyển tốc độ đi bộ trên vạch sang đường.",
          reviewed_by: "Trần Anh Văn",
          reviewed_at: "2026-12-04T15:00:00+07:00",
          replaces_revision_id: null,
        },
      ],
    },
  ];

  const MOCK_HISTORY = [
    {
      revision_id: "REV-005-1",
      case_id: "CASE-005",
      release_version: "v1.1",
      status: "active",
      author: "Trần Anh Văn",
      created_at: "2026-12-09T11:30:00+07:00",
      summary: "Phát hành quy tắc mới cho tình huống lóa đèn pha ban đêm.",
      replaces_revision_id: null,
    },
    {
      revision_id: "REV-001-2",
      case_id: "CASE-001",
      release_version: "v1.1",
      status: "active",
      author: "Trần Anh Văn",
      created_at: "2026-12-09T10:15:00+07:00",
      summary: "Bổ sung ngưỡng chiều cao tối thiểu 20px cho người đi bộ bị che khuất.",
      replaces_revision_id: "REV-001-1",
    },
    {
      revision_id: "REV-004-1",
      case_id: "CASE-004",
      release_version: "v1.0",
      status: "active",
      author: "Trần Anh Văn",
      created_at: "2026-12-04T15:00:00+07:00",
      summary: "Chốt quy tắc tách person và bicycle khi dẫn bộ qua đường.",
      replaces_revision_id: null,
    },
    {
      revision_id: "REV-001-1",
      case_id: "CASE-001",
      release_version: "v1.0",
      status: "superseded",
      author: "Trần Anh Văn",
      created_at: "2026-12-04T14:15:00+07:00",
      summary: "Quyết định ban đầu cho người đi bộ bị che khuất sau cột điện (đã được thay thế bởi REV-001-2).",
      replaces_revision_id: null,
      superseded_by: "REV-001-2",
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
          if (v !== undefined && v !== null && v !== "" && v !== "all") {
            params.set(k, String(v));
          }
        });
        const query = params.toString();
        return requestRealApi(`/cases${query ? "?" + query : ""}`);
      }

      const q = (filters.q || "").trim().toLowerCase();
      const project = filters.project || "all";
      const tag = filters.tag || "all";
      const status = filters.status || "all";
      const version = filters.version || "all";
      const includeSuperseded = Boolean(filters.include_superseded);

      const items = loadMockCases().filter((item) => {
        // TC02: Mặc định không lẫn quyết định hết hiệu lực (superseded) trừ khi user chọn lọc riêng
        if (status === "all" && !includeSuperseded && item.status === "superseded") {
          return false;
        }
        if (project !== "all" && item.project !== project) return false;
        if (status !== "all" && item.status !== status) return false;
        if (tag !== "all" && !(item.tags || []).includes(tag)) return false;
        if (version !== "all" && item.guideline_version !== version) return false;
        if (q) {
          const haystack = [
            item.id,
            item.title,
            item.question,
            item.decision || "",
            item.rationale || "",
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

    async getFilterOptions() {
      const cases = loadMockCases();
      const projects = Array.from(new Set(cases.map((c) => c.project).filter(Boolean))).sort();
      const tags = Array.from(new Set(cases.flatMap((c) => c.tags || []))).sort();
      const versions = Array.from(
        new Set(cases.map((c) => c.guideline_version).filter(Boolean))
      ).sort();
      return { projects, tags, versions };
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
        revision_id: null,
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

    async listReleases() {
      if (!CONFIG.USE_MOCK) {
        return requestRealApi("/guidelines/releases");
      }
      return { items: MOCK_RELEASES };
    },

    async getReleaseSnapshot(releaseId) {
      if (!CONFIG.USE_MOCK) {
        return requestRealApi(`/guidelines/releases/${encodeURIComponent(releaseId)}`);
      }
      const rel = MOCK_RELEASES.find((r) => r.release_id === releaseId || r.version === releaseId);
      if (!rel) {
        const err = new Error("Không tìm thấy phiên bản guideline này.");
        err.status = 404;
        throw err;
      }
      return rel;
    },

    async getRevisionHistory(caseId = "") {
      if (!CONFIG.USE_MOCK) {
        const q = caseId ? `?case_id=${encodeURIComponent(caseId)}` : "";
        return requestRealApi(`/guidelines/history${q}`);
      }
      const items = caseId
        ? MOCK_HISTORY.filter((h) => h.case_id === caseId)
        : MOCK_HISTORY;
      return { items };
    },

    async exportGuidelineMarkdown(releaseId) {
      if (!CONFIG.USE_MOCK) {
        return `${CONFIG.API_BASE_URL}/exports/${encodeURIComponent(releaseId)}?format=markdown`;
      }
      const rel = await this.getReleaseSnapshot(releaseId);
      const lines = [
        `# ${rel.title}`,
        ``,
        `- **Release ID:** ${rel.release_id}`,
        `- **Phiên bản:** ${rel.version}`,
        `- **Người phát hành:** ${rel.published_by}`,
        `- **Ngày phát hành:** ${rel.published_at}`,
        `- **Ghi chú:** ${rel.notes}`,
        ``,
        `---`,
        ``,
        ...rel.items.flatMap((it) => [
          `## ${it.case_id} (${it.revision_id}) — ${it.title}`,
          `- **Đối tượng:** ${it.category}`,
          `- **Kết luận:** ${it.decision}`,
          `- **Lý do:** ${it.rationale}`,
          `- **Người duyệt:** ${it.reviewed_by} (${it.reviewed_at})`,
          it.replaces_revision_id ? `- **Thay thế bản:** ${it.replaces_revision_id}` : "",
          ``,
        ]),
      ];
      return {
        filename: `guideline-${rel.version}.md`,
        content: lines.join("\n"),
      };
    },
  };

  global.M14Api = M14Api;
})(window);
