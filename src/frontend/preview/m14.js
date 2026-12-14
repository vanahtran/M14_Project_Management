"use strict";
(() => {
  const steps = [
    { status: "● MỞ", avatar: "A", actor: "Annotator", role: "Người gán nhãn", kicker: "CÂU HỎI", title: "Hai người bị che khuất có nên gộp cùng một box?", description: "Ảnh, nguồn và vị trí CVAT đi cùng câu hỏi. Người duyệt có thể xem lại đúng ngữ cảnh.", record: "job / frame + ảnh + câu hỏi", heading: "Đặt câu hỏi.\nGiữ đủ bối cảnh.", copy: "Người gán nhãn mô tả điều đang phân vân, đính kèm ảnh có nguồn và link CVAT đến đúng job, frame.", points: ["Câu hỏi rõ, ảnh có nguồn.", "Lưu bền case và ảnh đã gửi.", "Đưa vào hàng chờ reviewer."] },
    { status: "● CẦN BỔ SUNG", avatar: "R", actor: "Reviewer → Chủ case", role: "Làm rõ trước khi quyết định", kicker: "YÊU CẦU BỔ SUNG", title: "Cần nhìn rõ phần cơ thể còn phân biệt được.", description: "Reviewer ghi lý do cụ thể. Chủ case bổ sung bối cảnh và gửi lại trên chính hồ sơ này.", record: "Mở → Cần bổ sung → Gửi lại", heading: "Hỏi rõ hơn.\nGiữ cùng hồ sơ.", copy: "Một yêu cầu chưa đủ thông tin được gửi lại cho người tạo. Lần bổ sung và lần gửi lại đều có lịch sử.", points: ["Reviewer nêu rõ điều còn thiếu.", "Chủ case bổ sung và gửi lại.", "Không tách thành câu hỏi rời rạc."] },
    { status: "● ĐÃ CHỐT", avatar: "R", actor: "Reviewer", role: "Người duyệt quyết định", kicker: "QUYẾT ĐỊNH MINH HỌA", title: "Tách từng người thành một box theo phần nhìn thấy.", description: "Kết luận đi cùng lý do, quy tắc tham chiếu, người duyệt và thời điểm để cả đội truy lại.", record: "Kết luận + lý do + quy tắc + lịch sử", heading: "Một quyết định.\nCó đủ căn cứ.", copy: "Quyền duyệt được kiểm tra ở backend. Kiểm phiên bản dòng giúp phát hiện sửa đồng thời và tránh ghi đè âm thầm.", points: ["Annotator không có quyền duyệt.", "Lưu người duyệt và thời điểm.", "Truy lại lịch sử xử lý."] },
    { status: "● ĐÃ PHÁT HÀNH", avatar: "G", actor: "Reviewer", role: "Phát hành guideline", kicker: "SNAPSHOT / PHIÊN BẢN", title: "Quyết định được đưa vào bản guideline cố định.", description: "Bản phát hành giữ revision và ảnh trong snapshot. Nội dung cũ còn nguyên khi có bản mới.", record: "Revision → Release → Markdown / PDF", heading: "Chốt phiên bản.\nGiữ nguyên bản cũ.", copy: "Reviewer tạo và publish release qua API. Trên ứng dụng, người dùng chọn đúng bản để xem và xuất tài liệu.", points: ["Mỗi release cố định nội dung đã chọn.", "v1.0 vẫn đọc được sau v1.1.", "File xuất đúng snapshot và ảnh."] },
    { status: "● GHI NHẬN REUSE", avatar: "A", actor: "Annotator", role: "Áp dụng cho cảnh tương tự", kicker: "DẤU VẾT ÁP DỤNG", title: "Tìm quyết định đã phát hành trước khi hỏi lại.", description: "Người dùng đọc bối cảnh, đối chiếu tình huống rồi ghi task, cảnh và cách đã áp dụng.", record: "Gửi cùng dữ liệu hai lần → một event", heading: "Tìm lại được.\nDùng tiếp được.", copy: "Reuse ghi nhận áp dụng lại và khử trùng khi gửi lặp. Dashboard tổng hợp từ API; dữ liệu demo và pilot được phân biệt.", points: ["Tra theo từ khóa, project và phiên bản.", "Ghi đúng ngữ cảnh áp dụng.", "Không tính trùng do gửi lại dữ liệu."] }
  ];
  const tabs = [...document.querySelectorAll("[data-step]")];
  let current = 0;
  const text = (id, value) => { document.getElementById(id).textContent = value; };
  function show(index, moveFocus = false) {
    current = index;
    const step = steps[index];
    tabs.forEach((tab, i) => { tab.setAttribute("aria-selected", String(i === index)); tab.tabIndex = i === index ? 0 : -1; });
    document.getElementById("journey-panel").setAttribute("aria-labelledby", `tab-${index}`);
    for (const key of ["status", "avatar", "actor", "role", "kicker", "title", "description"]) text(`demo-${key}`, step[key]);
    text("demo-record", "↳ " + step.record);
    text("step-counter", `BƯỚC ${String(index + 1).padStart(2, "0")} / 05`);
    const heading = document.getElementById("step-title");
    heading.replaceChildren();
    step.heading.split("\n").forEach((line, i) => { if (i) heading.append(document.createElement("br")); heading.append(document.createTextNode(line)); });
    text("step-copy", step.copy);
    const points = document.getElementById("step-points");
    points.replaceChildren(...step.points.map(point => { const li = document.createElement("li"); li.textContent = point; return li; }));
    text("next-step", index === 4 ? "Xem lại từ đầu ↺" : "Đến bước tiếp theo →");
    if (moveFocus) tabs[index].focus();
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => show(index));
    tab.addEventListener("keydown", event => {
      let next;
      if (event.key === "ArrowRight") next = (index + 1) % steps.length;
      if (event.key === "ArrowLeft") next = (index + steps.length - 1) % steps.length;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = steps.length - 1;
      if (next !== undefined) { event.preventDefault(); show(next, true); }
    });
  });
  document.getElementById("next-step").addEventListener("click", () => show((current + 1) % steps.length, true));
})();

(() => {
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const intro = document.getElementById("dossier-intro");
  const media = document.getElementById("media-dialog");
  let returnFocus = null;
  let introTimer;
  let frame;
  let slideViewer;
  function unloadMedia() {
    if (frame) { frame.remove(); frame = null; }
    if (slideViewer) { slideViewer.remove(); slideViewer = null; }
  }
  function createSlideViewer() {
    let page = 0;
    const titles = ["Giới thiệu M14", "Bài toán và người dùng", "Phạm vi MVP", "Kiến trúc hệ thống", "Tạo case", "Review và bổ sung", "Release và snapshot", "Tra cứu và reuse", "Video demo", "Kết quả kiểm kỹ thuật", "Phân công nhóm", "Giới hạn và bước tiếp theo"];
    const viewer = document.createElement("div");
    viewer.className = "slide-viewer";
    viewer.tabIndex = 0;
    viewer.setAttribute("role", "region");
    viewer.setAttribute("aria-label", "Trình xem 12 slide M14, dùng phím mũi tên để chuyển trang");
    const image = document.createElement("img");
    image.className = "slide-image";
    image.draggable = false;
    const controls = document.createElement("div");
    controls.className = "slide-controls";
    const previous = document.createElement("button");
    previous.type = "button"; previous.textContent = "←"; previous.setAttribute("aria-label", "Slide trước");
    const next = document.createElement("button");
    next.type = "button"; next.textContent = "→"; next.setAttribute("aria-label", "Slide tiếp theo");
    const counter = document.createElement("span");
    counter.setAttribute("aria-live", "polite");
    const title = document.createElement("span");
    title.className = "slide-current-title";
    function render(index) {
      page = Math.max(0, Math.min(11, index));
      image.src = `preview/slides/slide-${String(page + 1).padStart(2, "0")}.png`;
      image.alt = `Slide ${page + 1} / 12 — ${titles[page]}`;
      counter.textContent = `${page + 1} / 12`;
      title.textContent = titles[page];
      previous.disabled = page === 0;
      next.disabled = page === 11;
    }
    previous.addEventListener("click", () => render(page - 1));
    next.addEventListener("click", () => render(page + 1));
    viewer.addEventListener("keydown", event => {
      if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) {
        event.preventDefault();
        render(event.key === "Home" ? 0 : event.key === "End" ? 11 : page + (event.key === "ArrowRight" ? 1 : -1));
      }
    });
    image.addEventListener("load", () => { document.getElementById("media-loading").hidden = true; });
    controls.append(previous, counter, next, title);
    viewer.append(image, controls);
    render(0);
    return viewer;
  }

  function closeIntro() {
    clearTimeout(introTimer);
    intro.close();
  }
  intro.addEventListener("close", () => {
    clearTimeout(introTimer);
    intro.classList.remove("is-opening");
    document.getElementById("intro-open").disabled = false;
    try { sessionStorage.setItem("m14-preview-dossier-opened", "1"); } catch { /* Preview works without storage. */ }
  });
  document.getElementById("intro-open").addEventListener("click", event => {
    event.currentTarget.disabled = true;
    intro.classList.add("is-opening");
    if (reducedMotion.matches) closeIntro();
    else introTimer = setTimeout(closeIntro, 3000);
  });
  document.getElementById("intro-skip").addEventListener("click", closeIntro);
  document.getElementById("reopen-dossier").addEventListener("click", () => intro.showModal());
  let visited = false;
  try { visited = sessionStorage.getItem("m14-preview-dossier-opened") === "1"; } catch { /* Show introduction without storage. */ }
  if (!visited) intro.showModal();

  if ("IntersectionObserver" in window && !reducedMotion.matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: .12 });
    document.querySelectorAll(".section-heading,.problem-card,.demo-case,.journey-explainer,.snapshot-copy,.snapshot-card,.proof-grid article,.team-card,.closing").forEach((element, i) => {
      element.classList.add("reveal-item");
      element.style.setProperty("--reveal-delay", `${Math.min(i % 3, 2) * 65}ms`);
      observer.observe(element);
    });
    document.documentElement.classList.add("motion-ready");
    reducedMotion.addEventListener("change", event => {
      if (event.matches) document.documentElement.classList.remove("motion-ready");
    });
  }
  const panel = document.getElementById("journey-panel");
  new MutationObserver(() => {
    panel.classList.remove("step-enter");
    requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.add("step-enter")));
  }).observe(panel, { attributes: true, attributeFilter: ["aria-labelledby"] });

  // Embed the same submitted files; never copy, replace, upload or change sharing.
  const sourceLinks = {
    video: document.querySelector('[data-media="video"]').href,
    slides: document.querySelector('[data-media="slides"]').href
  };
  function setMedia(kind) {
    unloadMedia(); // Unload the previous player, including its audio.
    document.querySelectorAll("[data-viewer]").forEach(button => button.setAttribute("aria-pressed", String(button.dataset.viewer === kind)));
    const screen = document.getElementById("media-screen");
    const loading = document.getElementById("media-loading");
    screen.classList.toggle("is-slides", kind === "slides");
    loading.hidden = false;
    const isVideo = kind === "video";
    document.getElementById("media-title").textContent = isVideo ? "Video demo M14" : "Slide giới thiệu M14";
    document.getElementById("media-caption").textContent = isVideo ? "Video demo kỹ thuật trên dữ liệu riêng · 3 phút 25 giây." : "Bộ slide 12 trang đã chuẩn bị · Xem trực tiếp trong khung.";
    if (!isVideo) {
      slideViewer = createSlideViewer();
      screen.append(slideViewer);
      return;
    }
    const id = new URL(sourceLinks[kind]).pathname.split("/").filter(Boolean);
    const fileId = id[id.indexOf("d") + 1];
    frame = document.createElement("iframe");
    frame.title = isVideo ? "Video demo M14 đã nộp" : "Bộ slide giới thiệu M14 đã nộp";
    frame.allow = "autoplay; fullscreen; picture-in-picture";
    frame.allowFullscreen = true;
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.src = `https://drive.google.com/file/d/${fileId}/preview`;
    frame.addEventListener("load", () => { loading.hidden = true; }, { once: true });
    screen.append(frame);
  }
  document.querySelectorAll("[data-media]").forEach(link => link.addEventListener("click", event => {
    // Modified clicks retain the unchanged source link as a standard browser fallback.
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    returnFocus = link;
    setMedia(link.dataset.media);
    media.showModal();
  }));
  document.querySelectorAll("[data-viewer]").forEach(button => button.addEventListener("click", () => setMedia(button.dataset.viewer)));
  document.getElementById("media-close").addEventListener("click", () => media.close());
  media.addEventListener("click", event => {
    if (event.target !== media) return;
    const rect = media.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) media.close();
  });
  media.addEventListener("close", () => {
    unloadMedia();
    media.classList.remove("is-expanded");
    document.getElementById("media-fullscreen").setAttribute("aria-pressed", "false");
    document.getElementById("media-fullscreen").setAttribute("aria-label", "Phóng to khung xem");
    returnFocus?.focus({ preventScroll: true });
  });
  document.getElementById("media-fullscreen").addEventListener("click", event => {
    const expanded = media.classList.toggle("is-expanded");
    event.currentTarget.setAttribute("aria-pressed", String(expanded));
    event.currentTarget.setAttribute("aria-label", expanded ? "Thu nhỏ khung xem" : "Phóng to khung xem");
  });
})();
