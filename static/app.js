const table = document.querySelector("#evidenceTable");
const emptyState = document.querySelector("#emptyState");
const searchInput = document.querySelector("#searchInput");
const statusFilter = document.querySelector("#statusFilter");
const modalBackdrop = document.querySelector("#modalBackdrop");
const form = document.querySelector("#evidenceForm");
const formError = document.querySelector("#formError");
const appError = document.querySelector("#appError");

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function statusClass(status) {
  return status.toLowerCase().replaceAll(" ", "-");
}

async function readJson(response) {
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Request failed (${response.status})`);
  }
  return data;
}

async function loadDashboard() {
  const data = await readJson(await fetch("/api/dashboard"));
  document.querySelector("#totalCount").textContent = data.total;
  document.querySelector("#approvedCount").textContent = data.approved;
  document.querySelector("#reviewCount").textContent = data.in_review;
  document.querySelector("#riskCount").textContent = data.high_risk;
}

async function loadEvidence() {
  const params = new URLSearchParams({
    search: searchInput.value,
    status: statusFilter.value,
  });
  const records = await readJson(await fetch(`/api/evidence?${params}`));

  table.innerHTML = records.map((record) => `
    <tr>
      <td class="evidence-name">
        <strong>${escapeHtml(record.title)}</strong>
        <small>${escapeHtml(record.control)}</small>
      </td>
      <td>${escapeHtml(record.ai_system)}</td>
      <td>${escapeHtml(record.framework)}</td>
      <td>${escapeHtml(record.owner)}</td>
      <td><span class="badge ${statusClass(record.status)}">${escapeHtml(record.status)}</span></td>
      <td><span class="risk ${record.risk.toLowerCase()}">${escapeHtml(record.risk)}</span></td>
      <td>${escapeHtml(record.evidence_date)}</td>
      <td><button class="delete-button" data-id="${record.id}" aria-label="Delete ${escapeHtml(record.title)}">×</button></td>
    </tr>
  `).join("");

  emptyState.hidden = records.length !== 0;
  table.closest("table").hidden = records.length === 0;
}

async function refresh() {
  try {
    await Promise.all([loadDashboard(), loadEvidence()]);
    appError.hidden = true;
  } catch (error) {
    appError.textContent = `Unable to load TrustTrack data: ${error.message}`;
    appError.hidden = false;
  }
}

function openModal() {
  modalBackdrop.hidden = false;
  form.reset();
  formError.hidden = true;
  form.elements.title.focus();
}

function closeModal() {
  modalBackdrop.hidden = true;
}

document.querySelector("#openModal").addEventListener("click", openModal);
document.querySelector("#closeModal").addEventListener("click", closeModal);
document.querySelector("#cancelModal").addEventListener("click", closeModal);
modalBackdrop.addEventListener("click", (event) => {
  if (event.target === modalBackdrop) closeModal();
});

searchInput.addEventListener("input", loadEvidence);
statusFilter.addEventListener("change", loadEvidence);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formError.hidden = true;

  const evidence = Object.fromEntries(new FormData(form).entries());
  try {
    await readJson(await fetch("/api/evidence", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(evidence),
    }));
    closeModal();
    await refresh();
  } catch (error) {
    formError.textContent = `Unable to save evidence: ${error.message}`;
    formError.hidden = false;
  }
});

table.addEventListener("click", async (event) => {
  const button = event.target.closest(".delete-button");
  if (!button || !window.confirm("Delete this evidence record?")) return;

  try {
    const response = await fetch(`/api/evidence/${button.dataset.id}`, { method: "DELETE" });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || `Request failed (${response.status})`);
    }
    await refresh();
  } catch (error) {
    appError.textContent = `Unable to delete evidence: ${error.message}`;
    appError.hidden = false;
  }
});

refresh();
