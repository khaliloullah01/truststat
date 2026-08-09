// Le frontend est servi par nginx sur le port 8080, le backend Flask sur
// le port 5000 — tous deux exposés sur la machine hôte par docker-compose.yml.
// Depuis le navigateur (hors réseau Docker interne), on appelle donc le
// backend via localhost, pas via le nom de service "backend".
const API_BASE = "http://localhost:5000/api";

const map = L.map("map").setView([14.4974, -14.4524], 7); // centré sur le Sénégal

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap",
}).addTo(map);

function couleurSelonIndice(indice) {
  if (indice >= 66) return "#c0392b"; // vulnérabilité élevée
  if (indice >= 33) return "#e67e22"; // vulnérabilité moyenne
  return "#27ae60"; // vulnérabilité faible
}

function afficherDetail(region) {
  document.getElementById("panel-content").innerHTML = `
    <p><strong>${region.nom}</strong></p>
    <p>Indice de vulnérabilité : <strong>${region.indice_vulnerabilite}</strong> / 100</p>
  `;
}

async function chargerRegions() {
  const reponse = await fetch(`${API_BASE}/regions`);
  const regions = await reponse.json();

  regions.forEach((region) => {
    const geometry = JSON.parse(region.geom);
    const layer = L.geoJSON(geometry, {
      style: {
        color: "#333",
        weight: 1,
        fillColor: couleurSelonIndice(region.indice_vulnerabilite),
        fillOpacity: 0.6,
      },
    });
    layer.bindTooltip(`${region.nom} — ${region.indice_vulnerabilite}`);
    layer.on("click", () => afficherDetail(region));
    layer.addTo(map);
  });
}

chargerRegions().catch((err) => {
  document.getElementById("panel-content").textContent =
    "Impossible de charger les régions — vérifie que le backend tourne (docker compose logs backend).";
  console.error(err);
});
