const $ = (selector) => document.querySelector(selector);
const content = $("#content");
const modal = $("#modal");
const sections = {
  resumen: ["▦", "Resumen"], fuentes: ["▤", "Fuentes"], artefactos: ["▱", "Artefactos"],
  trazabilidad: ["⇄", "Trazabilidad"], validacion: ["✓", "Validación"],
  asistente: ["✧", "Asistente"], exportacion: ["↓", "Exportación"],
};
const kinds = ["Necesidad", "Requisito", "Arquitectura", "Prueba"];
const categories = {
  Necesidad: ["Necesidad", "Restricción", "Actor"], Requisito: [],
  Arquitectura: ["Arquitectura", "Diseño"], Prueba: ["Verificación", "Validación"],
};
const stages = {
  fuentes: ["Analizar fuentes", "Candidatos a necesidad, restricción y actor con una cita de origen.", null],
  requisitos: ["Especificar requisitos", "Propuestas con el patrón «El sistema deberá…» a partir de necesidades aprobadas.", "Necesidad"],
  arquitectura: ["Modelar arquitectura", "Paquetes SysML v2 a partir de requisitos aprobados.", "Requisito"],
  diseno: ["Detallar diseño", "Componentes internos del diseño en SysML v2.", "Requisito"],
  verificacion: ["Preparar verificación", "Escenarios Gherkin para comprobar cada requisito.", "Requisito"],
  validacion: ["Preparar validación", "Escenarios de aceptación desde la perspectiva del interesado.", "Requisito"],
};
const metricNames = {
  needs_requirements: "Necesidades con requisito", requirements_architecture: "Requisitos con arquitectura",
  requirements_tests: "Requisitos con prueba", complete: "Cadenas completas",
};
const state = { projects: [], project: null, route: "resumen", config: {}, kind: "", phase: "fuentes", report: null };
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);
const base = () => `/api/projects/${encodeURIComponent(state.project.id)}`;
const list = () => state.project.artifacts;
const lookup = (id) => list().find((item) => item.id === id);
const fmt = (date) => new Date(date).toLocaleString("es-ES", { dateStyle: "medium", timeStyle: "short" });
const button = (label, action, id = "", style = "secondary") =>
  `<button type="button" class="button ${style}" data-action="${action}" data-id="${esc(id)}">${esc(label)}</button>`;
const option = (value, label, active = "") => `<option value="${esc(value)}" ${value === active ? "selected" : ""}>${esc(label)}</option>`;
const tag = (text, style = "neutral") => `<span class="chip ${style}">${esc(text)}</span>`;
const title = (name, description, actions = "") => `
  <div class="page-heading"><div><h1>${esc(name)}</h1><p>${esc(description)}</p></div><div class="actions">${actions}</div></div>`;
const empty = (message) => `<div class="empty">${esc(message)}</div>`;
const idButton = (id) => `<button type="button" class="text-link mono" data-action="view-artifact" data-id="${esc(id)}">${esc(id)}</button>`;
const blank = "<span class=\"muted\">—</span>";
const stateTag = (row) => tag(row.status, { Aprobado: "positive", Propuesto: "pending", Rechazado: "danger" }[row.status]);
const cards = (heading, body, extra = "") => `<article class="card"><div class="card-header"><h2>${esc(heading)}</h2>${extra}</div>${body}</article>`;
const providerField = () => `<label>Motor <select name="provider">${option("demo", "Plantillas locales")}${state.config.copilot ? option("copilot", "Copilot · IA generativa") : ""}</select></label>`;
let noticeTimer;

async function api(url, method = "GET", body) {
  const form = body instanceof FormData;
  const res = await fetch(url, { method, headers: body && !form ? { "Content-Type": "application/json" } : {},
    body: body && !form ? JSON.stringify(body) : body });
  const result = await res.json();
  if (!res.ok) {
    const detail = result.detail;
    throw new Error(Array.isArray(detail) ? detail.map((item) => `${item.loc.at(-1)} · ${item.msg}`).join(" / ") : detail || "Operación fallida.");
  }
  return result;
}

function notify(message, error = false) {
  const notice = $("#notice");
  notice.textContent = message;
  notice.classList.toggle("error", error);
  notice.hidden = false;
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => { notice.hidden = true; }, error ? 8500 : 4200);
}

function navigate(route) {
  if (state.route !== route) location.hash = route;
}

async function reload(id = state.project?.id) {
  state.projects = await api("/api/projects");
  const active = state.projects.find((project) => project.id === id) || state.projects[0];
  state.project = active ? await api(`/api/projects/${active.id}`) : null;
  state.report = null;
  render();
}

function readRoute() {
  const route = location.hash.slice(1);
  state.route = Object.hasOwn(sections, route) ? route : "resumen";
  render();
}

function render() {
  const project = state.project;
  $("#projects").innerHTML = state.projects.length ? state.projects.map((p) => option(p.id, p.name, project?.id)).join("") : option("", "Sin proyectos");
  $("#projects").disabled = !state.projects.length;
  $("#nav").innerHTML = Object.entries(sections).map(([key, [icon, label]]) => `<a href="#${key}" ${state.route === key ? 'aria-current="page"' : ""}><span aria-hidden="true">${icon}</span>${label}</a>`).join("");
  $("#breadcrumb").innerHTML = `${esc(project?.name || "Proyecto")} <span>/</span> ${sections[state.route][1]}`;
  $("#top-export").hidden = !project;
  if (project) $("#top-export").href = `${base()}/export`;
  $("#provider-badge").textContent = state.config.copilot ? "Copilot configurado" : "Modo demo";
  content.setAttribute("aria-busy", "false");
  if (!project) {
    content.innerHTML = title("Proyectos", "Crea un proyecto para añadir fuentes y artefactos.", button("＋ Nuevo proyecto", "new-project", "", "primary"));
    return;
  }
  content.innerHTML = views[state.route]();
}

function table(headers, rows, emptyLabel) {
  return rows.length ? `<div class="table-scroll"><table><thead><tr>${headers.map((value) => `<th scope="col">${esc(value)}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>` : empty(emptyLabel);
}

function originCell(row) {
  if (row.origin.type !== "fuente") return `<span class="origin muted">Ingeniero · ${esc(row.origin.ref)}</span>`;
  const place = state.project.locations?.[row.id];
  if (!place) return blank;
  const where = place.line ? `${place.file} · línea ${place.line}` : place.file;
  const hint = row.evidence ? `${where}\n«${row.evidence}»` : where;
  return `<span class="origin" title="${esc(hint)}">${esc(place.line ? `${place.file} · L${place.line}` : place.file)}</span>`;
}

function artifactTable(rows) {
  return table(["ID", "Artefacto", "Tipo", "Estado", "Origen", "Revisión"], rows.map((row) =>
    `<tr><td>${idButton(row.id)}</td><td><button class="text-link title-link" data-action="view-artifact" data-id="${esc(row.id)}">${esc(row.title)}</button></td><td>${esc(row.category || row.kind)}</td><td>${stateTag(row)}</td><td>${originCell(row)}</td><td>${row.pending ? tag("Pendiente", "pending") : blank}</td></tr>`), "No hay artefactos para este filtro.");
}

function overview() {
  const p = state.project;
  const complete = p.trace.complete;
  const stats = [
    ["▤", "Fuentes", p.sources.length, "fuentes"], ["▱", "Artefactos", list().length, "artefactos"],
    ["✓", "Aprobados", list().filter((row) => row.status === "Aprobado").length, "artefactos"],
    ["◷", "Por revisar", list().filter((row) => row.status === "Propuesto" || row.pending).length, "artefactos"],
  ];
  const tiles = stats.map(([icon, label, count, route]) => `<a href="#${route}" class="stat card"><span class="stat-icon" aria-hidden="true">${icon}</span><span>${label}</span><strong>${count}</strong></a>`).join("");
  const metrics = Object.entries(metricNames).slice(0, 3).map(([key, name]) => {
    const metric = p.trace[key];
    return `<div class="metric"><div><span>${name}</span><strong>${metric.percent}%</strong></div><progress max="100" value="${metric.percent}" aria-label="${name}"></progress></div>`;
  }).join("");
  const flow = kinds.map((kind, index) => `<a href="#artefactos" class="flow-step" data-filter="${kind}"><span class="step-icon tone-${index}" aria-hidden="true">${["◇", "≡", "▦", "✓"][index]}</span><span><strong>${kind}</strong><small>${list().filter((row) => row.kind === kind && row.status === "Aprobado").length} aprobados</small></span></a>`).join("");
  const recent = [...list()].sort((a, b) => b.updated_at.localeCompare(a.updated_at)).slice(0, 4);
  return title(p.name, p.description, button("✧ Generar propuestas", "go-assistant", "", "primary")) + `
    <div class="stats-grid">${tiles}</div>
    <div class="overview-grid">
      ${cards("Cobertura de trazabilidad", `<div class="coverage"><div class="donut" style="--pct:${complete.percent}%"><div><strong>${complete.percent}%</strong><small>Cadenas completas</small></div></div><div class="metrics">${metrics}</div></div><div class="card-foot"><span>${complete.count} de ${complete.total} necesidades cubiertas de extremo a extremo</span><strong>Objetivo ≥ 90 %</strong></div>`, '<a href="#trazabilidad" class="text-link">Ver matriz →</a>')}
      ${cards("Ciclo de vida", `<div class="flow">${flow}</div>`)}
    </div>
    ${cards("Artefactos recientes", artifactTable(recent), '<a href="#artefactos" class="text-link">Ver todos →</a>')}`;
}

function sourcesView() {
  const rows = state.project.sources.map((row) => `<tr><td><button class="text-link title-link" data-action="view-source" data-id="${esc(row.id)}">${esc(row.filename)}</button><div class="small mono muted">${esc(row.id)}</div></td><td>${esc(row.format)}</td><td>${esc(fmt(row.date))}</td><td>${row.characters.toLocaleString("es-ES")} caracteres</td><td>${tag(row.status, row.characters ? "positive" : "pending")}</td></tr>`);
  return title("Fuentes", "Documentos del contexto del proyecto activo.", button("↑ Cargar fuente", "upload", "", "primary")) + cards("Documentos", table(["Nombre", "Formato", "Fecha de carga", "Texto extraído", "Estado"], rows, "Carga un archivo PDF, TXT, MD o DOCX."));
}

function artifactsView() {
  const tabs = ["", ...kinds].map((kind) => `<button type="button" class="tab ${state.kind === kind ? "active" : ""}" data-action="filter" data-id="${kind}" aria-pressed="${state.kind === kind}">${kind || "Todos"}</button>`).join("");
  return title("Artefactos", "Consulta, edita y revisa elementos del contexto.", button("＋ Nuevo artefacto", "new-artifact", "", "primary")) +
    `<div class="tabs">${tabs}</div>` + cards("Contexto", artifactTable(list().filter((row) => !state.kind || row.kind === state.kind)));
}

function traceView() {
  const metrics = Object.entries(metricNames).map(([key, label]) => {
    const metric = state.project.trace[key];
    return `<div class="card trace-stat"><span>${label}</span><strong>${metric.percent}%</strong><small>${metric.count} de ${metric.total}</small></div>`;
  }).join("");
  const links = (ids) => ids.length ? ids.map(idButton).join(" ") : blank;
  const matrix = state.project.trace.matrix.map((row) => `<tr><td>${idButton(row.requirement)}<div class="small muted">${esc(row.title)}</div></td><td>${links(row.needs)}</td><td>${links(row.architectures)}</td><td>${links(row.tests)}</td><td>${row.needs.length && row.architectures.length && row.tests.length ? tag("Completa", "positive") : tag("Incompleta", "pending")}</td></tr>`);
  const connections = state.project.links.map((row) => `<tr><td>${idButton(row.origin)}</td><td>${idButton(row.target)}</td><td>${stateTag(lookup(row.target))}</td></tr>`);
  return title("Trazabilidad", "Indicadores calculados sobre los artefactos aprobados.", button("＋ Crear enlace", "link", "", "primary")) + `<div class="stats-grid">${metrics}</div>` + cards("Matriz de trazabilidad", table(["Requisito", "Necesidades", "Arquitectura", "Pruebas", "Cadena"], matrix, "Aprueba al menos un requisito para mostrar la matriz."), `<a class="text-link" href="${base()}/matrix.csv">↓ CSV</a>`) + cards("Enlaces del proyecto", table(["Origen", "Destino", "Estado del destino"], connections, "El proyecto todavía no tiene enlaces."));
}

function findingRows(findings) {
  return findings.map((row) => `<tr><td>${esc(row.group)}</td><td>${tag(row.rule, "pending")}</td><td>${row.ids.map(idButton).join(" ")}</td><td>${esc(row.message)}${row.fragment ? `<div class="small muted">«${esc(row.fragment)}»</div>` : ""}</td></tr>`);
}

function validationView() {
  const report = state.report;
  const review = state.project.last_review;
  return title("Validación", "Revisa la calidad léxica, la estructura y la consistencia del proyecto.", button("Ejecutar validaciones", "validate", "", "primary")) +
    cards("Informe de validación", report ? table(["Área", "Regla", "Artefactos", "Detalle"], findingRows(report.findings), "La validación no encontró incidencias.") : empty("Ejecuta INCOSE, SHACL y la comprobación de sintaxis."), report ? tag(`${report.findings.length} incidencias`) : "") +
    cards("Revisión de contradicciones", review ? table(["Área", "Regla", "Artefactos", "Motivo"], findingRows(review.findings), "La última revisión no encontró contradicciones.") : empty("Revisa pares de artefactos aprobados."), button("Revisar consistencia", "review"));
}

function assistantView() {
  const phase = stages[state.phase];
  const inputs = phase[2] ? list().filter((row) => row.kind === phase[2] && row.status === "Aprobado" && (phase[2] !== "Necesidad" || row.category === "Necesidad")) : state.project.sources.filter((row) => row.characters);
  const steps = Object.entries(stages).map(([value, [name]]) => `<button class="phase ${state.phase === value ? "active" : ""}" data-action="phase" data-id="${value}" aria-pressed="${state.phase === value}">${esc(name)}</button>`).join("");
  const selection = inputs.map((row) => `<label class="check-row"><input type="checkbox" name="ids" value="${esc(row.id)}" checked><span>${esc(row.title || row.filename)}</span><small class="mono muted">${esc(row.id)}</small></label>`).join("");
  return title("Asistente", "Genera propuestas a partir del contexto persistente del proyecto activo.") + `<div class="assistant-grid"><aside class="card phases" aria-labelledby="phases-title"><h3 id="phases-title" class="phases-title">Fase</h3>${steps}</aside>` + cards(phase[0], `<form id="generate-form" class="panel-form"><p class="muted">${esc(phase[1])}</p>${providerField()}<fieldset><legend>Entradas de la fase</legend>${selection || empty("Añade fuentes con texto o aprueba artefactos de la fase anterior.")}</fieldset><button type="submit" class="button primary" ${inputs.length ? "" : "disabled"}>✧ Generar propuestas</button></form>`) + "</div>";
}

function exportsView() {
  return title("Exportación", "Descarga el proyecto base para revisarlo o versionarlo con Git.") + `<div class="export-grid">${cards("Paquete de artefactos", `<div class="panel-form"><p>Cuatro archivos Markdown, modelos SysML v2, escenarios Gherkin y matriz de trazabilidad. Incluye los elementos aprobados del proyecto.</p><a class="button primary" href="${base()}/export">↓ Descargar ZIP</a></div>`)}${cards("Matriz de trazabilidad", `<div class="panel-form"><p>Una fila por requisito aprobado, con sus necesidades, arquitecturas y pruebas.</p><a class="button secondary" href="${base()}/matrix.csv">↓ Descargar CSV</a></div>`)}</div>`;
}

const views = { resumen: overview, fuentes: sourcesView, artefactos: artifactsView, trazabilidad: traceView,
  validacion: validationView, asistente: assistantView, exportacion: exportsView };

function dialog(titleText, html) {
  $("#modal-title").textContent = titleText;
  $("#modal-body").innerHTML = html;
  if (!modal.open) modal.showModal();
}

function modalForm(titleText, fields, label, callback) {
  dialog(titleText, `<form id="modal-form" class="panel-form">${fields}<button type="submit" class="button primary">${esc(label)}</button></form>`);
  $("#modal-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await busy(event.submitter, () => callback(form));
  });
}

async function busy(control, callback) {
  if (control) control.disabled = true;
  try { await callback(); } catch (error) { notify(error.message, true); }
  finally { if (control) control.disabled = false; }
}

async function save(message) {
  modal.close();
  await reload();
  notify(message);
}

function newProject() {
  modalForm("Nuevo proyecto", `<label>Nombre<input name="name" required maxlength="100"></label><label>Descripción<textarea name="description" maxlength="500" rows="3"></textarea></label><label>Ingeniero responsable<input name="engineer" value="Equipo 6" required maxlength="100"></label>`, "Crear proyecto", async (form) => {
    const result = await api("/api/projects", "POST", Object.fromEntries(form));
    modal.close();
    navigate("resumen");
    await reload(result.id);
    notify("Proyecto creado.");
  });
}

function upload() {
  modalForm("Cargar fuente", '<label>Documento · PDF, TXT, MD o DOCX<input name="file" type="file" accept=".pdf,.txt,.md,.docx" required></label><p class="muted">Tamaño máximo 10 MiB.</p>', "Registrar fuente", async (form) => {
    await api(`${base()}/sources`, "POST", form);
    await save("Fuente registrada.");
  });
}

async function viewSource(id) {
  const row = await api(`${base()}/sources/${encodeURIComponent(id)}`);
  dialog(row.filename, `<div class="panel-form"><div class="detail-meta">${tag(row.status)}<span class="mono">${esc(row.id)}</span><span>${esc(fmt(row.date))}</span></div><pre>${esc(row.text || "Sin texto extraíble")}</pre></div>`);
}

function artifactForm(row) {
  const fields = row ? "" : `<label>Tipo<select name="kind" id="artifact-kind">${kinds.map((kind) => option(kind, kind, state.kind)).join("")}</select></label><label id="category-field">Categoría<select name="category" id="artifact-category"></select></label><label>Origen<select name="source_id">${option("", `Ingeniero · ${state.project.engineer}`)}${state.project.sources.map((source) => option(source.id, source.filename)).join("")}</select></label>`;
  modalForm(row ? `Editar ${row.id}` : "Nuevo artefacto", `${fields}<label>Título<input name="title" required maxlength="130" value="${esc(row?.title)}"></label><label>Texto<textarea name="text" rows="7" required maxlength="20000">${esc(row?.text)}</textarea></label>`, row ? "Guardar versión" : "Crear propuesta", async (form) => {
    const body = Object.fromEntries(form);
    if (!row) {
      if (!body.source_id) delete body.source_id;
      if (!body.category) delete body.category;
    }
    const result = await api(`${base()}/artifacts${row ? `/${row.id}` : ""}`, row ? "PATCH" : "POST", body);
    if (row && result.history.length === row.history.length) {
      modal.close();
      notify("No hay cambios que guardar.");
      return;
    }
    await save(row ? "Versión guardada. Se marcaron los artefactos enlazados." : "Propuesta creada.");
  });
  if (!row) {
    const kind = $("#artifact-kind");
    const refresh = () => {
      const entries = categories[kind.value];
      $("#category-field").hidden = !entries.length;
      $("#artifact-category").innerHTML = entries.map((category) => option(category, category)).join("");
    };
    kind.addEventListener("change", refresh);
    refresh();
  }
}

function viewArtifact(id) {
  const row = lookup(id);
  if (!row) return;
  const origin = row.origin.type === "fuente" ? button("Ver fuente", "view-source", row.origin.ref) : esc(row.origin.ref);
  const linked = state.project.links.filter((edge) => edge.origin === id || edge.target === id).map((edge) => idButton(edge.origin === id ? edge.target : edge.origin)).join(" ");
  const history = row.history.slice().reverse().map((entry) => `<details><summary>${esc(fmt(entry.date))} · ${esc(entry.title)}</summary><pre>${esc(entry.text)}</pre></details>`).join("");
  dialog(`${row.id} · ${row.title}`, `<div class="panel-form"><div class="detail-meta">${stateTag(row)} ${row.pending ? tag("Pendiente de revisión", "pending") : ""} ${tag(row.category || row.kind)} ${row.provider ? tag(row.provider === "demo" ? "Plantilla local" : "Copilot") : ""}</div><div>Origen · ${origin}</div>${row.evidence ? `<blockquote>${esc(row.evidence)}</blockquote>` : ""}<pre>${esc(row.text)}</pre><div>Enlaces directos · ${linked || blank}</div>${history ? `<section><h3>Versiones anteriores</h3>${history}</section>` : ""}<div class="actions">${button("Editar", "edit-artifact", id)}${row.status === "Propuesto" ? button("Aprobar", "approve", id, "primary") + button("Rechazar", "reject", id) : ""}${row.pending ? button("Marcar revisado", "acknowledge", id) : ""}</div></div>`);
}

function linkModal() {
  const from = list().filter((row) => ["Necesidad", "Requisito"].includes(row.kind));
  const to = list().filter((row) => row.kind !== "Necesidad");
  const label = (row) => `${row.id} · ${row.title}`;
  modalForm("Crear enlace", `<label>Origen<select name="origin" required>${option("", "Selecciona un artefacto")}${from.map((row) => option(row.id, label(row))).join("")}</select></label><label>Destino<select name="target" required>${option("", "Selecciona un artefacto")}${to.map((row) => option(row.id, label(row))).join("")}</select></label><p class="muted">Necesidad → Requisito · Requisito → Arquitectura o Prueba.</p>`, "Crear enlace", async (form) => {
    await api(`${base()}/links`, "POST", Object.fromEntries(form));
    await save("Enlace creado.");
  });
  const origin = $("#modal-form [name=origin]");
  const target = $("#modal-form [name=target]");
  origin.addEventListener("change", () => {
    const candidates = lookup(origin.value)?.kind === "Necesidad" ? ["Requisito"] : ["Arquitectura", "Prueba"];
    target.innerHTML = option("", "Selecciona un artefacto") + to.filter((row) => candidates.includes(row.kind)).map((row) => option(row.id, label(row))).join("");
  });
}

function reviewModal() {
  modalForm("Revisar consistencia", providerField(), "Ejecutar revisión", async (form) => {
    await api(`${base()}/review`, "POST", Object.fromEntries(form));
    await save("Revisión guardada.");
  });
}

const actions = {
  "new-project": newProject, upload, "view-source": viewSource, "new-artifact": () => artifactForm(),
  "view-artifact": viewArtifact, "edit-artifact": (id) => artifactForm(lookup(id)), link: linkModal, review: reviewModal,
  "go-assistant": () => navigate("asistente"), filter: (kind) => { state.kind = kind; render(); },
  phase: (phase) => { state.phase = phase; render(); },
  validate: async () => { state.report = await api(`${base()}/validate`); render(); notify("Validación completada."); },
  approve: async (id) => {
    await api(`${base()}/artifacts/${id}/decision`, "POST", { status: "Aprobado" });
    await save("Artefacto aprobado.");
  },
  reject: async (id) => {
    await api(`${base()}/artifacts/${id}/decision`, "POST", { status: "Rechazado" });
    await save("Artefacto rechazado.");
  },
  acknowledge: async (id) => {
    await api(`${base()}/artifacts/${id}/acknowledge`, "POST");
    await save("Revisión confirmada.");
  },
};

$("#modal-close").addEventListener("click", () => modal.close());
$("#new-project").addEventListener("click", newProject);
$("#projects").addEventListener("change", (event) => busy(event.target, () => reload(event.target.value)));
window.addEventListener("hashchange", readRoute);
document.addEventListener("click", (event) => {
  const control = event.target.closest("[data-action]");
  if (control) busy(control, () => actions[control.dataset.action](control.dataset.id));
  const filter = event.target.closest("[data-filter]");
  if (filter) state.kind = filter.dataset.filter;
});
content.addEventListener("submit", (event) => {
  if (event.target.id !== "generate-form") return;
  event.preventDefault();
  const form = new FormData(event.target);
  const ids = form.getAll("ids");
  if (!ids.length) { notify("Selecciona al menos una entrada.", true); return; }
  busy(event.submitter, async () => {
    event.submitter.textContent = "Generando…";
    try {
      const rows = await api(`${base()}/generate`, "POST", { phase: state.phase, ids, provider: form.get("provider") });
      await reload();
      state.kind = rows[0].kind;
      navigate("artefactos");
      notify(`${rows.length} propuestas listas para revisar.`);
    } finally { event.submitter.textContent = "✧ Generar propuestas"; }
  });
});

state.config = await api("/api/config").catch(() => ({}));
state.route = Object.hasOwn(sections, location.hash.slice(1)) ? location.hash.slice(1) : "resumen";
await reload().catch((error) => {
  content.setAttribute("aria-busy", "false");
  content.innerHTML = empty("No se pudo cargar el espacio de trabajo.");
  notify(error.message, true);
});
