(() => {
  const button = document.querySelector(".oa-command button");
  const command = document.querySelector(".oa-command code");
  if (!button || !command) return;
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
