const $ = id => document.getElementById(id);
const rows = $("rows"), status = $("status");
let items = [];

async function loadModels() {
  try {
    const list = await (await fetch("/api/models")).json();
    if (list.length) $("model").innerHTML = list.map(m => `<option>${m}</option>`).join("");
    else status.textContent = "⚠️ Ollama connect aagala — extension-based fallback use aagum.";
  } catch {}
}

function esc(s) { return s.replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

function addRow(it, i) {
  const tr = document.createElement("tr");
  tr.innerHTML = `
    <td><input type="checkbox" class="sel" data-i="${i}" checked></td>
    <td class="fname">${esc(it.src)}</td>
    <td><input type="text" list="cats" data-i="${i}" data-k="category" value="${esc(it.category)}"></td>
    <td><input type="text" data-i="${i}" data-k="new_name" value="${esc(it.new_name)}"></td>
    <td class="reason">${esc(it.reason)}<span class="badge ${it.source}">${it.source}</span></td>`;
  rows.appendChild(tr);
}

rows.addEventListener("input", e => {
  const k = e.target.dataset.k;
  if (k) items[e.target.dataset.i][k] = e.target.value;
});

$("all").onchange = e => document.querySelectorAll(".sel").forEach(c => c.checked = e.target.checked);

$("scan").onclick = async () => {
  const folder = $("folder").value.trim();
  if (!folder) return (status.textContent = "Folder path kudunga.");
  rows.innerHTML = ""; items = []; $("results").hidden = false;
  status.textContent = "Scanning… AI ovvoru file-um padikkudhu 🤔";
  const res = await fetch("/api/scan", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({folder, model: $("model").value, recursive: $("recursive").checked}),
  });
  if (!res.ok) { status.textContent = "❌ " + (await res.json()).error; $("results").hidden = true; return; }
  const reader = res.body.getReader(), dec = new TextDecoder();
  let buf = "";
  while (true) {
    const {done, value} = await reader.read();
    if (done) break;
    buf += dec.decode(value, {stream: true});
    const lines = buf.split("\n"); buf = lines.pop();
    for (const l of lines) if (l.trim()) { const it = JSON.parse(l); items.push(it); addRow(it, items.length - 1); status.textContent = `${items.length} files scanned…`; }
  }
  status.textContent = items.length ? `✅ ${items.length} files ready. Check pannitu Apply pannunga.` : "Files edhuvum illa.";
};

$("apply").onclick = async () => {
  const chosen = [...document.querySelectorAll(".sel")].filter(c => c.checked).map(c => items[c.dataset.i]);
  if (!chosen.length) return;
  const r = await (await fetch("/api/apply", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({folder: $("folder").value.trim(), items: chosen}),
  })).json();
  status.textContent = r.error ? "❌ " + r.error : `✅ ${r.moved} files moved, ${r.skipped} skipped. Thappa irundha Undo click pannunga.`;
  if (!r.error) { rows.innerHTML = ""; $("results").hidden = true; }
};

$("undo").onclick = async () => {
  const r = await (await fetch("/api/undo", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({folder: $("folder").value.trim()}),
  })).json();
  status.textContent = r.error ? "❌ " + r.error : "↩️ " + r.message;
  $("results").hidden = false;
};

loadModels();
