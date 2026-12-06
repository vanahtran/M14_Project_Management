/**
 * M14 - CVAT link helper (T07)
 *
 * Kiểm tra và hiển thị link CVAT trỏ tới đúng job/frame. Helper chỉ làm việc
 * với URL, không gọi API CVAT và không tải nội dung từ link người dùng nhập.
 *
 * Cách dùng trong browser:
 *   <script src="js/cvat-link.js"></script>
 *   const info = M14CvatLink.parseCvatUrl(url);
 *
 * Cách dùng trong Node/test:
 *   const cvat = require("./cvat-link.js");
 *   cvat.parseCvatUrl("https://app.cvat.ai/tasks/12/jobs/42?frame=185");
 */
(function (root, factory) {
  "use strict";

  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.M14CvatLink = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var DEFAULT_ALLOWED_HOSTS = Object.freeze(["app.cvat.ai"]);
  var MAX_URL_LENGTH = 2048;
  var TASK_JOB_PATH = /^\/tasks\/([1-9]\d*)\/jobs\/([1-9]\d*)\/?$/;
  var JOB_ONLY_PATH = /^\/jobs\/([1-9]\d*)\/?$/;
  var FRAME_VALUE = /^\d+$/;
  var PLACEHOLDER_VALUE = /^(?:TBD(?:[_\s:-]|$)|PENDING_T07|PLACEHOLDER)/i;

  var REASONS = Object.freeze({
    EMPTY: "EMPTY",
    NOT_A_URL: "NOT_A_URL",
    TOO_LONG: "TOO_LONG",
    UNSUPPORTED_PROTOCOL: "UNSUPPORTED_PROTOCOL",
    CREDENTIALS_NOT_ALLOWED: "CREDENTIALS_NOT_ALLOWED",
    HOST_NOT_ALLOWED: "HOST_NOT_ALLOWED",
    INVALID_PATH: "INVALID_PATH",
    MISSING_FRAME: "MISSING_FRAME",
    INVALID_FRAME: "INVALID_FRAME",
    PLACEHOLDER: "PLACEHOLDER",
  });

  var MESSAGES = Object.freeze({
    EMPTY: "Chưa có link CVAT.",
    NOT_A_URL: "Link CVAT không đúng định dạng URL.",
    TOO_LONG: "Link CVAT dài quá giới hạn 2048 ký tự.",
    UNSUPPORTED_PROTOCOL: "Link CVAT chỉ hỗ trợ http hoặc https.",
    CREDENTIALS_NOT_ALLOWED: "Link CVAT không được chứa tên đăng nhập hoặc mật khẩu.",
    HOST_NOT_ALLOWED: "Tên miền CVAT không nằm trong danh sách được phép.",
    INVALID_PATH: "Link phải trỏ tới job CVAT (dạng /tasks/{task}/jobs/{job} hoặc /jobs/{job}).",
    MISSING_FRAME: "Link CVAT thiếu tham số frame.",
    INVALID_FRAME: "Frame phải là số nguyên không âm.",
    PLACEHOLDER: "Đây là link tạm, chưa phải link CVAT thật.",
  });

  function fail(reason) {
    return {
      ok: false,
      href: null,
      host: null,
      taskId: null,
      jobId: null,
      frame: null,
      label: "",
      reason: reason,
      message: MESSAGES[reason] || "Link CVAT không hợp lệ.",
    };
  }

  function allowedHostsFrom(options) {
    var source = null;

    if (options && options.allowedHosts != null) {
      source = options.allowedHosts;
    } else if (typeof globalThis !== "undefined" && globalThis.M14_CVAT_ALLOWED_HOSTS != null) {
      source = globalThis.M14_CVAT_ALLOWED_HOSTS;
    } else if (
      typeof globalThis !== "undefined" &&
      globalThis.M14_CVAT_CONFIG &&
      globalThis.M14_CVAT_CONFIG.allowedHosts != null
    ) {
      source = globalThis.M14_CVAT_CONFIG.allowedHosts;
    } else {
      source = DEFAULT_ALLOWED_HOSTS;
    }

    var list = Array.isArray(source) ? source : typeof source === "string" ? source.split(",") : [];
    var allowed = Object.create(null);

    list.forEach(function (host) {
      var normalized = String(host == null ? "" : host).trim().toLowerCase();
      if (normalized) {
        allowed[normalized] = true;
      }
    });

    return allowed;
  }

  function frameFromUrl(url) {
    var value = url.searchParams.get("frame");
    if (value !== null) {
      return value;
    }

    if (!url.hash) {
      return null;
    }

    var hash = url.hash.slice(1);
    if (hash.indexOf("frame=") === -1) {
      return null;
    }

    try {
      value = new URLSearchParams(hash).get("frame");
      if (value !== null) {
        return value;
      }
    } catch (error) {
      // Hash không phải query string; thử regex bên dưới.
    }

    var match = hash.match(/(?:^|[?&])frame=([^&]*)/);
    return match ? match[1] : null;
  }

  function parseCvatUrl(input, options) {
    var text = typeof input === "string" ? input.trim() : "";

    if (!text) {
      return fail(REASONS.EMPTY);
    }

    if (text.length > MAX_URL_LENGTH) {
      return fail(REASONS.TOO_LONG);
    }

    if (PLACEHOLDER_VALUE.test(text)) {
      return fail(REASONS.PLACEHOLDER);
    }

    var url;
    try {
      url = new URL(text);
    } catch (error) {
      return fail(REASONS.NOT_A_URL);
    }

    if (url.protocol !== "http:" && url.protocol !== "https:") {
      return fail(REASONS.UNSUPPORTED_PROTOCOL);
    }

    if (url.username || url.password) {
      return fail(REASONS.CREDENTIALS_NOT_ALLOWED);
    }

    var host = url.hostname.toLowerCase();
    var allowedHosts = allowedHostsFrom(options);
    if (!allowedHosts[host]) {
      return fail(REASONS.HOST_NOT_ALLOWED);
    }

    var taskId = null;
    var jobId = null;
    var taskJobMatch = url.pathname.match(TASK_JOB_PATH);
    var jobOnlyMatch = url.pathname.match(JOB_ONLY_PATH);

    if (taskJobMatch) {
      taskId = taskJobMatch[1];
      jobId = taskJobMatch[2];
    } else if (jobOnlyMatch) {
      jobId = jobOnlyMatch[1];
    } else {
      return fail(REASONS.INVALID_PATH);
    }

    var frameValue = frameFromUrl(url);
    if (frameValue === null || frameValue === "") {
      return fail(REASONS.MISSING_FRAME);
    }

    if (!FRAME_VALUE.test(frameValue)) {
      return fail(REASONS.INVALID_FRAME);
    }

    var frame = Number(frameValue);
    if (!Number.isSafeInteger(frame)) {
      return fail(REASONS.INVALID_FRAME);
    }

    var label = taskId
      ? "Task " + taskId + " · Job " + jobId + " · Frame " + frame
      : "Job " + jobId + " · Frame " + frame;

    return {
      ok: true,
      href: url.href,
      host: host,
      taskId: taskId,
      jobId: jobId,
      frame: frame,
      label: label,
      reason: null,
      message: null,
    };
  }

  function isValidCvatUrl(input, options) {
    return parseCvatUrl(input, options).ok;
  }

  function isCvatPlaceholder(input) {
    return typeof input === "string" && PLACEHOLDER_VALUE.test(input.trim());
  }

  function getCvatFrame(input, options) {
    var info = parseCvatUrl(input, options);
    return info.ok ? info.frame : null;
  }

  function getCvatJobId(input, options) {
    var info = parseCvatUrl(input, options);
    return info.ok ? info.jobId : null;
  }

  function formatCvatLabel(input, options) {
    var info = parseCvatUrl(input, options);
    return info.ok ? info.label : "";
  }

  function createCvatAnchor(input, options) {
    var info = parseCvatUrl(input, options);

    if (!info.ok || typeof document === "undefined" || !document.createElement) {
      return null;
    }

    var anchor = document.createElement("a");
    anchor.href = info.href;
    anchor.textContent = info.label;
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
    anchor.className = "cvat-link";
    anchor.setAttribute("data-cvat-task-id", info.taskId || "");
    anchor.setAttribute("data-cvat-job-id", info.jobId);
    anchor.setAttribute("data-cvat-frame", String(info.frame));
    return anchor;
  }

  function describeCvatError(reason) {
    return MESSAGES[reason] || "Link CVAT không hợp lệ.";
  }

  return {
    DEFAULT_ALLOWED_HOSTS: DEFAULT_ALLOWED_HOSTS,
    MAX_URL_LENGTH: MAX_URL_LENGTH,
    REASONS: REASONS,
    parseCvatUrl: parseCvatUrl,
    isValidCvatUrl: isValidCvatUrl,
    isCvatPlaceholder: isCvatPlaceholder,
    getCvatFrame: getCvatFrame,
    getCvatJobId: getCvatJobId,
    formatCvatLabel: formatCvatLabel,
    createCvatAnchor: createCvatAnchor,
    describeCvatError: describeCvatError,
  };
});
