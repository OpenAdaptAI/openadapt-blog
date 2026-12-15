(() => {
  const rows = Array.from(document.querySelectorAll(".oa-result"));
  const tasks = document.getElementById("oa-task");
  const receipt = document.getElementById("oa-receipt");
  const outcomes = document.getElementById("oa-outcomes");
  function inspect(track = true) {
    const task = tasks.selectedOptions[0].dataset;
    for (const row of rows) {
      const active = row.dataset.app === task.app;
      row.setAttribute("aria-pressed", String(active));
      if (active) document.getElementById("oa-app-note").textContent = row.dataset.note;
      row.querySelectorAll("[data-task]").forEach(dot =>
        dot.classList.toggle("selected", dot.dataset.task === tasks.value));
    }
    document.getElementById("oa-change").textContent = task.drift;
    outcomes.textContent = "First run " + task.initial + " · Warm replay " + task.warm + " · ASI " + task.asi;
    receipt.href = task.evidence;
    if (track) window.oaTrack?.("study_result_inspect");
  }
  for (const row of rows) {
    row.addEventListener("click", event => {
      tasks.value = event.target.dataset.task || row.dataset.example;
      inspect();
    });
  }
  tasks.addEventListener("change", () => inspect());
  inspect(false);
  tasks.parentElement.hidden = false;
  outcomes.parentElement.hidden = false;
  receipt.hidden = false;

  const button = document.querySelector(".oa-command button");
  const command = document.querySelector(".oa-command code");
  button.hidden = false;
  let timer;
  button.addEventListener("click", async () => {
    let copied = false;
    try {
      await navigator.clipboard.writeText(command.textContent);
      copied = true;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(command);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      try { copied = document.execCommand("copy"); } catch { /* Leave the text selected. */ }
      if (copied) selection.removeAllRanges();
    }
    button.textContent = copied ? "Copied" : "Copy manually";
    if (copied) window.oaTrack?.("quickstart_copy");
    clearTimeout(timer);
    timer = setTimeout(() => { button.textContent = "Copy"; }, 2400);
  });
})();
