const promptEl = document.getElementById("prompt");
const fileEl = document.getElementById("file-input");
const charCountEl = document.getElementById("char-count");
const modelEl = document.getElementById("model");
const outputEl = document.getElementById("output-tokens");
const buttonEl = document.getElementById("estimate-btn");
const errorEl = document.getElementById("error");
const noteEl = document.getElementById("note");
const cardsEl = document.getElementById("cards");
const tableEl = document.getElementById("table");
const tbodyEl = tableEl.querySelector("tbody");

function usd(value) {
  return `$${Number(value).toFixed(6)}`;
}

function updateCharCount() {
  const n = promptEl.value.length;
  charCountEl.textContent = `${n} character${n === 1 ? "" : "s"}`;
}

function showError(message) {
  errorEl.hidden = !message;
  errorEl.textContent = message || "";
}

function render(data) {
  noteEl.textContent = `${data.character_count} characters. ${data.note}`;
  cardsEl.innerHTML = "";
  tbodyEl.innerHTML = "";

  data.results.forEach((row) => {
    const card = document.createElement("article");
    card.className = "card";
    card.innerHTML = `
      <div class="model">${row.model}</div>
      <div class="total">${usd(row.estimated_cost_usd)}</div>
      <div class="meta">${row.input_tokens} input tokens · ${row.expected_output_tokens} expected output tokens</div>
    `;
    cardsEl.appendChild(card);

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.model}</td>
      <td class="num">${row.input_tokens}</td>
      <td class="num">${row.expected_output_tokens}</td>
      <td class="num">${usd(row.input_cost_usd)}</td>
      <td class="num">${usd(row.estimated_output_cost_usd)}</td>
      <td class="num">${usd(row.estimated_cost_usd)}</td>
    `;
    tbodyEl.appendChild(tr);
  });

  tableEl.hidden = data.results.length === 0;
}

async function estimate() {
  showError("");
  buttonEl.disabled = true;

  try {
    const response = await fetch("/api/estimate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: promptEl.value,
        model: modelEl.value,
        expected_output_tokens: outputEl.value,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      showError(data.error || "Could not estimate cost.");
      return;
    }
    render(data);
  } catch (error) {
    showError("Could not reach the local server. Is python app.py running?");
  } finally {
    buttonEl.disabled = false;
  }
}

promptEl.addEventListener("input", updateCharCount);

fileEl.addEventListener("change", async () => {
  const file = fileEl.files && fileEl.files[0];
  if (!file) {
    return;
  }
  promptEl.value = await file.text();
  updateCharCount();
});

buttonEl.addEventListener("click", estimate);

updateCharCount();
