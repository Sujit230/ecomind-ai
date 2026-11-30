const scanForm = document.getElementById("scan-form");
const chatForm = document.getElementById("chat-form");
const imageInput = document.getElementById("image-input");
const preview = document.getElementById("preview");
const scanResult = document.getElementById("scan-result");
const chatWindow = document.getElementById("chat-window");

imageInput.addEventListener("change", () => {
  const file = imageInput.files[0];
  if (!file) return;
  preview.src = URL.createObjectURL(file);
  preview.classList.remove("hidden");
});

scanForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  scanResult.textContent = "Analysing...";
  const data = new FormData(scanForm);
  try {
    const response = await fetch("/api/analyze", { method: "POST", body: data });
    const result = await response.json();
    if (result.error) throw new Error(result.error);
    scanResult.textContent = result.advice
      ? `Classification: ${result.classification}\n${result.source}\n\n${result.advice}`
      : `${result.classification}\n${result.message}`;
  } catch (error) {
    scanResult.textContent = `Error: ${error.message}`;
  }
});

function addMessage(text, type) {
  const node = document.createElement("div");
  node.className = type === "user" ? "user-message" : "bot-message";
  node.textContent = text;
  chatWindow.appendChild(node);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const input = document.getElementById("question");
  const question = input.value.trim();
  if (!question) return;
  addMessage(question, "user");
  input.value = "";
  const data = new FormData();
  data.append("question", question);
  try {
    const response = await fetch("/api/ask", { method: "POST", body: data });
    const result = await response.json();
    addMessage(result.error || result.answer, "bot");
  } catch {
    addMessage("Sorry, I could not reach the local server.", "bot");
  }
});

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("question").value = button.textContent;
    chatForm.requestSubmit();
  });
});
