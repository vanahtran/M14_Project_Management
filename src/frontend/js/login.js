(function () {
  "use strict";
  const form = document.getElementById("login-form");
  const panel = document.getElementById("session-panel");
  const error = document.getElementById("auth-error");
  const status = document.getElementById("auth-status");
  const loginButton = document.getElementById("login-button");
  const logoutButton = document.getElementById("logout-button");
  const password = document.getElementById("password");

  function showSession(data) {
    form.hidden = Boolean(data);
    panel.hidden = !data;
    document.getElementById("auth-title").textContent = data ? "Đã đăng nhập" : "Đăng nhập";
    status.textContent = "";
    window.M14HomeLink?.update(data?.user || null);
    if (data) {
      document.getElementById("session-user").textContent = `${data.user.display_name} (${data.user.username})`;
      document.getElementById("session-role").textContent = data.user.role === "reviewer" ? "Reviewer" : "Annotator";
      document.getElementById("session-expiry").textContent = new Date(data.expires_at).toLocaleString("vi-VN");
    }
  }

  function showError(problem) {
    error.textContent = problem.message;
    error.hidden = false;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.hidden = true;
    loginButton.disabled = true;
    status.textContent = "Đang đăng nhập…";
    try {
      await window.M14Auth.login(document.getElementById("username").value, password.value);
      window.location.assign("/index.html#/cases");
    } catch (problem) {
      status.textContent = "";
      showError(problem);
    } finally {
      password.value = "";
      loginButton.disabled = false;
    }
  });

  logoutButton.addEventListener("click", async () => {
    error.hidden = true;
    logoutButton.disabled = true;
    try {
      await window.M14Auth.logout();
      showSession(null);
      status.textContent = "Đã đăng xuất.";
    } catch (problem) {
      if (problem.status === 401) showSession(null);
      showError(problem);
    } finally {
      logoutButton.disabled = false;
    }
  });

  window.M14Auth.me().then(showSession).catch((problem) => {
    showSession(null);
    if (problem.status !== 401) showError(problem);
  });
})();
