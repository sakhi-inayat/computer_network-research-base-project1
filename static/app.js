const list = document.querySelector("#opportunities");
const form = document.querySelector("#opportunity-form");
const notice = document.querySelector("#notice");
const detailsPanel = document.querySelector("#details-panel");
const fields = [
  "title",
  "description",
  "research_area",
  "faculty_name",
  "department",
  "required_skills",
  "available_positions",
  "application_deadline",
  "status",
];
let noticeTimer;

function showNotice(message, kind = "success") {
  window.clearTimeout(noticeTimer);
  notice.textContent = message;
  notice.className = `notice ${kind}`;
  notice.hidden = false;
  noticeTimer = window.setTimeout(() => { notice.hidden = true; }, 4500);
}

function makeElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

async function api(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "The request could not be completed.");
  return result;
}

function makeOpportunityCard(opportunity) {
  const card = makeElement("article", "opportunity-card");
  const top = makeElement("div", "card-top");
  const area = makeElement("span", "area-tag", opportunity.research_area);
  const status = makeElement("span", `status-tag ${opportunity.status.toLowerCase()}`, opportunity.status);
  top.append(area, status);

  const title = makeElement("h3", "", opportunity.title);
  const summary = makeElement("p", "card-description", opportunity.description);
  const meta = makeElement("div", "card-meta");
  meta.append(
    makeElement("span", "", `${opportunity.faculty_name} · ${opportunity.department}`),
    makeElement("span", "", `${opportunity.available_positions} position${opportunity.available_positions === 1 ? "" : "s"}`),
    makeElement("span", "", `Deadline ${opportunity.application_deadline}`),
  );
  const actions = makeElement("div", "card-actions");
  const details = makeElement("button", "text-button", "View details");
  details.type = "button";
  details.addEventListener("click", () => loadDetails(opportunity.id));
  const edit = makeElement("button", "text-button", "Edit");
  edit.type = "button";
  edit.addEventListener("click", () => startEdit(opportunity));
  actions.append(details, edit);
  if (opportunity.status === "Open") {
    const close = makeElement("button", "text-button", "Close opening");
    close.type = "button";
    close.addEventListener("click", () => changeStatus(opportunity, "Closed"));
    actions.append(close);
  } else {
    const reopen = makeElement("button", "text-button", "Reopen");
    reopen.type = "button";
    reopen.addEventListener("click", () => changeStatus(opportunity, "Open"));
    actions.append(reopen);
  }
  const remove = makeElement("button", "text-button danger-text", "Delete");
  remove.type = "button";
  remove.addEventListener("click", () => deleteOpportunity(opportunity.id));
  actions.append(remove);

  card.append(top, title, summary, meta, actions);
  return card;
}

async function loadOpportunities() {
  list.replaceChildren(makeElement("p", "loading", "Loading opportunities…"));
  try {
    const opportunities = await api("/api/opportunities");
    document.querySelector("#count").textContent = opportunities.length;
    list.replaceChildren();
    document.querySelector("#empty-state").hidden = opportunities.length !== 0;
    opportunities.forEach((opportunity) => list.append(makeOpportunityCard(opportunity)));
  } catch (error) {
    list.replaceChildren();
    showNotice(error.message, "error");
  }
}

async function loadDetails(id) {
  try {
    const opportunity = await api(`/api/opportunities/${id}`);
    document.querySelector("#detail-title").textContent = opportunity.title;
    const content = document.querySelector("#detail-content");
    content.replaceChildren();
    const pairs = [
      ["Research area", opportunity.research_area],
      ["Faculty member", opportunity.faculty_name],
      ["Department", opportunity.department],
      ["Description", opportunity.description],
      ["Required skills", opportunity.required_skills],
      ["Available positions", opportunity.available_positions],
      ["Application deadline", opportunity.application_deadline],
      ["Status", opportunity.status],
    ];
    pairs.forEach(([label, value]) => {
      const row = makeElement("div", "detail-row");
      row.append(makeElement("span", "detail-label", label), makeElement("p", "", String(value)));
      content.append(row);
    });
    detailsPanel.hidden = false;
    detailsPanel.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    showNotice(error.message, "error");
  }
}

function startEdit(opportunity) {
  document.querySelector("#opportunity-id").value = opportunity.id;
  fields.forEach((field) => { form.elements[field].value = opportunity[field]; });
  document.querySelector("#form-title").textContent = "Update opportunity";
  document.querySelector("#form-eyebrow").textContent = "EDIT THE DETAILS";
  document.querySelector("#submit-button").innerHTML = "Save changes <span aria-hidden=\"true\">→</span>";
  document.querySelector("#cancel-edit").hidden = false;
  form.scrollIntoView({ behavior: "smooth", block: "start" });
}

function resetForm() {
  form.reset();
  document.querySelector("#opportunity-id").value = "";
  document.querySelector("#form-title").textContent = "Post an opportunity";
  document.querySelector("#form-eyebrow").textContent = "SHARE AN OPENING";
  document.querySelector("#submit-button").innerHTML = "Publish opportunity <span aria-hidden=\"true\">→</span>";
  document.querySelector("#cancel-edit").hidden = true;
}

async function changeStatus(opportunity, status) {
  try {
    await api(`/api/opportunities/${opportunity.id}`, {
      method: "PUT",
      body: JSON.stringify({ status }),
    });
    showNotice(`Opportunity marked ${status.toLowerCase()}.`);
    await loadOpportunities();
  } catch (error) {
    showNotice(error.message, "error");
  }
}

async function deleteOpportunity(id) {
  if (!window.confirm("Delete this research opportunity? This cannot be undone.")) return;
  try {
    const result = await api(`/api/opportunities/${id}`, { method: "DELETE" });
    showNotice(result.message);
    if (!detailsPanel.hidden) detailsPanel.hidden = true;
    resetForm();
    await loadOpportunities();
  } catch (error) {
    showNotice(error.message, "error");
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const payload = Object.fromEntries(new FormData(form).entries());
  payload.available_positions = Number(payload.available_positions);
  const id = document.querySelector("#opportunity-id").value;
  try {
    await api(id ? `/api/opportunities/${id}` : "/api/opportunities", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    showNotice(id ? "Opportunity updated successfully." : "Opportunity published successfully.");
    resetForm();
    await loadOpportunities();
  } catch (error) {
    showNotice(error.message, "error");
  }
});

document.querySelector("#refresh-button").addEventListener("click", loadOpportunities);
document.querySelector("#cancel-edit").addEventListener("click", resetForm);
document.querySelector("#close-details").addEventListener("click", () => { detailsPanel.hidden = true; });
loadOpportunities();
