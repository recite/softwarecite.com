"use strict";
const input = document.querySelector("#query");
const results = document.querySelector("#results");
const statusLine = document.querySelector("#status");
let catalog;
input.value = new URLSearchParams(location.search).get("q") || "";

function search() {
  const query = input.value.trim().toLowerCase();
  results.replaceChildren();
  if (!catalog) return;
  if (!query) {
    statusLine.textContent = "";
    return;
  }
  const hits = catalog.filter(row => row.name.toLowerCase().includes(query));
  hits.sort((a, b) => Number(b.name.toLowerCase() === query) - Number(a.name.toLowerCase() === query));
  statusLine.textContent = hits.length === 0 ? "No matching packages in this snapshot."
    : `Showing ${Math.min(30, hits.length)} of ${hits.length} matching records.`;
  for (const row of hits.slice(0, 30)) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = row.page;
    link.textContent = `${row.name} · ${row.label}`;
    item.append(link, ` — ${row.deposits.toLocaleString("en-US")} deposits`);
    results.append(item);
  }
}
input.addEventListener("input", search);
document.querySelector("form").addEventListener("submit", event => {
  event.preventDefault();
  const url = new URL(location.href);
  url.searchParams.set("q", input.value);
  history.replaceState(null, "", url);
  search();
});
fetch("./catalog.json").then(response => {
  if (!response.ok) throw new Error("Catalog unavailable");
  return response.json();
}).then(rows => { catalog = rows; search(); }).catch(() => {
  statusLine.textContent = "The catalog could not load. Reload the page to try again.";
});
