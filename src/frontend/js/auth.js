/** Auth owned by Văn. Session cookies stay HttpOnly; CSRF stays in memory. */
(function (global) {
  "use strict";
  let session = null;

  async function send(path, options = {}) {
    if (!path.startsWith("/api/") || path.includes("://")) {
      throw new Error("Đường dẫn API không hợp lệ.");
    }
    let response;
    try {
      response = await fetch(path, { ...options, credentials: "same-origin", cache: "no-store" });
    } catch {
      throw new Error("Không kết nối được máy chủ. Vui lòng thử lại.");
    }
    const data = response.status === 204 ? null : await response.json().catch(() => null);
    if (!response.ok) {
      if (response.status === 401) session = null;
      const error = new Error(data?.error?.message || "Không thực hiện được yêu cầu. Vui lòng thử lại.");
      error.status = response.status;
      error.code = data?.error?.code;
      throw error;
    }
    return data;
  }

  global.M14Auth = Object.freeze({
    async login(username, password) {
      session = await send("/api/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      return session;
    },
    async me() {
      session = await send("/api/auth/me");
      return session;
    },
    async request(path, options = {}) {
      const headers = new Headers(options.headers);
      if (!["GET", "HEAD", "OPTIONS"].includes((options.method || "GET").toUpperCase())) {
        if (!session) session = await this.me();
        headers.set("X-CSRF-Token", session.csrf_token);
      }
      return send(path, { ...options, headers });
    },
    async logout() {
      await this.request("/api/auth/logout", { method: "POST" });
      session = null;
    },
  });
})(window);
