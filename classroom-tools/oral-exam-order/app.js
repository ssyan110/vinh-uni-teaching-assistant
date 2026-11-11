(() => {
  "use strict";

  if (!window.OralExamRoster) {
    document.querySelector('#classHint').textContent = '请使用本机启动程序加载班级名单。';
    return;
  }
  const { rosters, labels, codes } = window.OralExamRoster;
  const select = document.querySelector("#classSelect");
  const examTypeSelect = document.querySelector("#examTypeSelect");
  const drawButton = document.querySelector("#drawButton");
  const againButton = document.querySelector("#againButton");
  const homeButton = document.querySelector("#homeButton");
  const restartButton = document.querySelector("#restartButton");
  const resultPanel = document.querySelector("#resultPanel");
  const emptyPanel = document.querySelector("#emptyPanel");
  const orderGrid = document.querySelector("#orderGrid");
  const resultTitle = document.querySelector("#resultTitle");
  const studentCount = document.querySelector("#studentCount");
  const drawTime = document.querySelector("#drawTime");
  const stateKey = "vinh-oral-exam-order-v1";

  Object.entries(rosters).forEach(([id, students]) => {
    const option = document.createElement("option");
    option.value = id;
    option.textContent = `${labels[id]}（${students.length} 人）`;
    select.append(option);
  });

  function shuffle(items) {
    const result = items.slice();
    for (let index = result.length - 1; index > 0; index -= 1) {
      const swapIndex = Math.floor(Math.random() * (index + 1));
      [result[index], result[swapIndex]] = [result[swapIndex], result[index]];
    }
    return result;
  }

  function render(classId, order, timestamp, examType, completed = []) {
    resultPanel.hidden = false;
    emptyPanel.hidden = true;
    document.body.classList.add("showing-result");
    const count = order.length;
    const columnCount = Math.min(5, Math.max(1, Math.floor(orderGrid.clientWidth / 240)));
    const rowsPerColumn = Math.ceil(count / columnCount);
    orderGrid.style.setProperty("--rows-per-column", rowsPerColumn);
    orderGrid.style.setProperty("--column-count", columnCount);
    orderGrid.replaceChildren();
    for (let column = 0; column < columnCount; column += 1) {
      for (let row = 0; row < rowsPerColumn; row += 1) {
        const index = column * rowsPerColumn + row;
        const person = order[index];
        if (!person) continue;
        const student = document.createElement("div");
        student.className = "student-row";
        const check = document.createElement("input");
        check.className = "student-check";
        check.type = "checkbox";
        check.checked = completed.includes(index);
        check.setAttribute("aria-label", `第 ${index + 1} 位 ${person.name} 已完成考试`);
        check.addEventListener("change", () => {
          const saved = JSON.parse(localStorage.getItem(stateKey) || "null");
          if (!saved || saved.classId !== classId) return;
          saved.completed = Array.from(orderGrid.querySelectorAll(".student-check"))
            .map((input, inputIndex) => input.checked ? inputIndex : null)
            .filter((value) => value !== null);
          localStorage.setItem(stateKey, JSON.stringify(saved));
        });
        const number = document.createElement("span");
        number.className = "student-number";
        number.textContent = index + 1;
        const name = document.createElement("span");
        name.className = "student-name";
        name.textContent = person.name;
        const code = document.createElement("span");
        code.className = "student-code";
        code.textContent = `学号末三码：${person.code}`;
        name.append(code);
        student.append(check, number, name);
        orderGrid.append(student);
      }
    }
    if (window.ResizeObserver) {
      if (!render.resizeObserver) {
        render.resizeObserver = new ResizeObserver(() => {
          const saved = JSON.parse(localStorage.getItem(stateKey) || "null");
          if (resultPanel.hidden || !saved) return;
          const columns = Math.min(5, Math.max(1, Math.floor(orderGrid.clientWidth / 240)));
          if (columns === Number(orderGrid.style.getPropertyValue("--column-count"))) return;
          render(saved.classId, saved.order, saved.timestamp, saved.examType, saved.completed || []);
        });
        render.resizeObserver.observe(orderGrid);
      }
    }
    resultTitle.textContent = `${examType}｜${labels[classId]}｜口语考试顺序`;
    studentCount.textContent = count;
    drawTime.textContent = `抽取时间：${timestamp}`;
  }

  function draw() {
    const classId = select.value;
    if (!classId) return;
    const roster = rosters[classId].map((name, index) => ({ name, code: codes[classId][index] }));
    const previous = resultPanel.hidden ? roster : JSON.parse(localStorage.getItem(stateKey) || "null")?.order;
    const order = shuffle(roster);
    const examType = examTypeSelect.value;
    const timestamp = new Date().toLocaleString("zh-CN", { hour12: false });
    localStorage.setItem(stateKey, JSON.stringify({ classId, order, timestamp, examType, completed: [] }));
    render(classId, order, timestamp, examType, []);
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const rows = Array.from(orderGrid.children);
      const slots = rows.map(row => row.getBoundingClientRect());
      const positions = new Map((previous || roster).map((person, index) => [person.code, index]));
      rows.forEach((row, index) => {
        const start = slots[positions.get(order[index].code)];
        if (!start) return;
        const dx = start.left - slots[index].left;
        const dy = start.top - slots[index].top;
        row.animate([
          { transform: `translate(${dx}px, ${dy}px) scale(.94)`, opacity: .55 },
          { transform: "none", opacity: 1 }
        ], { duration: 640, delay: (index % 5) * 35, fill: "backwards", easing: "cubic-bezier(.22,.7,.25,1)" });
      });
    }
  }

  select.addEventListener("change", () => {
    drawButton.disabled = !select.value;
    const saved = JSON.parse(localStorage.getItem(stateKey) || "null");
    if (!saved || saved.classId !== select.value) {
      resultPanel.hidden = true;
      emptyPanel.hidden = false;
    }
  });
  drawButton.addEventListener("click", draw);
  againButton.addEventListener("click", draw);
  function showHome() {
    select.value = "";
    drawButton.disabled = true;
    resultPanel.hidden = true;
    emptyPanel.hidden = false;
    document.body.classList.remove("showing-result");
    select.focus();
  }
  homeButton.addEventListener("click", showHome);
  restartButton.addEventListener("click", () => {
    localStorage.removeItem(stateKey);
    showHome();
  });
  document.querySelector("#fullscreenButton").addEventListener("click", async () => {
    if (!document.fullscreenElement) await document.documentElement.requestFullscreen?.();
    else await document.exitFullscreen?.();
  });

  const saved = JSON.parse(localStorage.getItem(stateKey) || "null");
  if (saved && rosters[saved.classId] && Array.isArray(saved.order) && saved.order.every((person) => person && typeof person === "object")) {
    select.value = saved.classId;
    drawButton.disabled = false;
    if (saved.examType) examTypeSelect.value = saved.examType;
    render(saved.classId, saved.order, saved.timestamp, saved.examType || examTypeSelect.value, saved.completed || []);
  }
})();
