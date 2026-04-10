const feedback = document.getElementById("feedback");

const userForm = document.getElementById("user-form");
const typeForm = document.getElementById("type-form");
const resourceForm = document.getElementById("resource-form");
const reservationForm = document.getElementById("reservation-form");

const usersList = document.getElementById("users-list");
const resourcesList = document.getElementById("resources-list");
const reservationsList = document.getElementById("reservations-list");

const userSelect = document.getElementById("reservation-user");
const resourceSelect = document.getElementById("reservation-resource");
const resourceTypeSelect = document.getElementById("resource-type");

function showMessage(message, type = "success") {
  feedback.textContent = message;
  feedback.className = `feedback ${type}`;
}

function toIsoFromLocal(value) {
  if (!value) return "";
  return new Date(value).toISOString();
}

async function apiRequest(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Falha na requisicao");
  }
  return data;
}

function renderList(element, items, mapper) {
  element.innerHTML = "";
  if (!items.length) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "Sem registros.";
    element.appendChild(li);
    return;
  }

  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = mapper(item);
    element.appendChild(li);
  });
}

function fillSelect(select, items, mapper) {
  select.innerHTML = "";
  items.forEach((item) => {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = mapper(item);
    select.appendChild(option);
  });
}

async function refreshUsers() {
  const users = await apiRequest("/users");
  renderList(usersList, users, (u) => `#${u.id} - ${u.name} (${u.email})`);
  fillSelect(userSelect, users, (u) => `${u.name} (${u.email})`);
}

async function refreshResourceTypes() {
  const types = await apiRequest("/resource-types");
  fillSelect(resourceTypeSelect, types, (t) => `${t.name}`);
}

async function refreshResources() {
  const resources = await apiRequest("/resources");
  renderList(resourcesList, resources, (r) => {
    return `#${r.id} - R$ ${r.value} (${r.classification})`;
  });

  const activeResources = resources.filter((r) => r.is_active);
  fillSelect(resourceSelect, activeResources, (r) => `${r.value}`);
}

async function refreshAll() {
  await refreshUsers();
  await refreshResourceTypes();
  await refreshResources();
  await refreshReservations();
}

userForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(userForm).entries());

  try {
    await apiRequest("/users", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showMessage("Usuario criado com sucesso.");
    userForm.reset();
    await refreshUsers();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

typeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(typeForm).entries());

  try {
    await apiRequest("/resource-types", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showMessage("Categoria criada com sucesso.");
    typeForm.reset();
    await refreshResourceTypes();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

resourceForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const rawPayload = Object.fromEntries(new FormData(resourceForm).entries());

  const payload = {
    value: Number(rawPayload.value),
    classification: rawPayload.classification,
    resource_type_id: Number(rawPayload.resource_type_id),
  };

  try {
    await apiRequest("/resources", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    showMessage("Lançamento criado com sucesso.");
    resourceForm.reset();

    await refreshResources();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

reservationForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const rawPayload = Object.fromEntries(new FormData(reservationForm).entries());
  const payload = {
    ...rawPayload,
    user_id: Number(rawPayload.user_id),
    resource_id: Number(rawPayload.resource_id),
    starts_at: toIsoFromLocal(rawPayload.starts_at),
    ends_at: toIsoFromLocal(rawPayload.ends_at),
  };

  try {
    await apiRequest("/reservations", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showMessage("Reserva criada com sucesso.");
    reservationForm.reset();
    await refreshReservations();
  } catch (error) {
    showMessage(error.message, "error");
  }
});

document.getElementById("refresh-users").addEventListener("click", refreshUsers);
document.getElementById("refresh-resources").addEventListener("click", refreshResources);
document.getElementById("refresh-reservations").addEventListener("click", refreshReservations);

refreshAll().catch((error) => {
  showMessage(`Falha ao carregar dados iniciais: ${error.message}`, "error");
});
