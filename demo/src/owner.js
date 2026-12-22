// Owner mode: listing simulator, estimate and sample panel. Everything lives in memory only.
(function () {
  "use strict";
  var R = window.GlozRental, ZONES = window.GLOZ_ZONES, KINDS = window.GLOZ_KINDS;
  var IMAGES = { House: "pavilion-house", Condo: "coral-terrace", Townhouse: "cedar-townhouse", Loft: "gallery-loft", Studio: "garden-studio" };
  var SVG = "http://www.w3.org/2000/svg";
  var form = document.getElementById("wizard");
  if (!form) return;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function money(n) { return (n < 0 ? "−$" : "$") + Math.abs(n).toLocaleString("en-CA"); }
  function percent(n) { return Math.round(n * 100) + "%"; }

  // --- Wizard -------------------------------------------------------------
  var steps = Array.from(form.querySelectorAll("[data-step]")), current = 0;
  var fields = form.elements;

  function zones() {
    fields.zone.replaceChildren();
    ZONES[fields.city.value].forEach(function (z) { fields.zone.add(new Option(z, z)); });
  }
  function error(index) {
    if (index === 0) {
      if (R.between(fields.sqm.value, 15, 500) === null) return ["Escribe los m² entre 15 y 500.", fields.sqm];
    }
    if (index === 1 && fields.rent.value.trim() !== "" && R.between(fields.rent.value, 300, 20000) === null)
      return ["La renta debe estar entre $300 y $20,000, o déjala vacía.", fields.rent];
    if (index === 1 && !fields.rent.validity.valid)
      return ["Revisa la renta: usa solo números.", fields.rent];
    return null;
  }
  function show(index) {
    current = index;
    steps.forEach(function (s, i) { s.hidden = i !== index; });
    Array.from($("progress").children).forEach(function (li, i) {
      if (i === index) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    $("back").hidden = index === 0;
    $("next").hidden = index === steps.length - 1;
    $("wizard-error").textContent = "";
  }
  function suggestion() {
    var sqm = R.between(fields.sqm.value, 15, 500);
    return sqm === null ? null : R.suggestedRent(fields.city.value, sqm, Number(fields.beds.value), fields.furnished.checked);
  }
  function go(index) {
    if (index > current) {
      var problem = error(current);
      if (problem) { $("wizard-error").textContent = problem[0]; problem[1].focus(); return; }
    }
    show(index);
    if (index === 1) $("suggest-hint").textContent = "Sugerencia ficticia para estos datos: " + money(suggestion()) + " al mes.";
    if (index === steps.length - 1) preview();
    steps[index].querySelector("h2").focus();
  }

  function preview() {
    var sqm = Number(fields.sqm.value), beds = Number(fields.beds.value), suggested = suggestion();
    var own = R.between(fields.rent.value, 300, 20000), rent = own === null ? suggested : own;
    var kind = fields.kind.value, label = KINDS[kind];
    var img = el("img");
    img.src = "img/" + IMAGES[kind] + "-800.jpg"; img.width = 800; img.height = 600;
    img.alt = "Imagen de ejemplo para un anuncio de tipo " + label.toLowerCase();
    var services = Array.from(form.querySelectorAll("input[name=service]:checked"), function (i) { return i.value; });
    var body = el("div", "preview-body");
    body.append(el("p", "tag-demo", "Vista previa · no se publicó"), el("p", "price price-lg", money(rent) + "/mes"),
      el("h3", "home-card-title", label + " en " + fields.zone.value),
      el("p", "place", fields.zone.value + ", " + fields.city.value),
      el("p", "", (beds ? beds + " rec." : "Estudio") + " · " + fields.baths.value + " baños · " + sqm + " m²"),
      el("p", "", (fields.furnished.checked ? "Amueblado" : "Sin amueblar") + " · " + (fields.pets.checked ? "Se aceptan mascotas" : "Sin mascotas")),
      el("p", "", "Incluye: " + (services.length ? services.join(", ") : "ningún servicio")),
      el("p", "", "Reglas: fumar " + fields.smoking.value + "; visitas " + fields.visits.value + "; silencio " + fields.quiet.value + "."),
      el("p", "muted", "Plazo mínimo " + fields.term.value + " meses · Depósito de ejemplo " + money(rent)));
    $("preview").replaceChildren(img, body);

    var e = R.ownerEstimate(rent, sqm);
    var rows = [
      ["Renta sugerida ficticia", money(suggested) + " al mes", "$" + R.RATE_M2[fields.city.value] + " por m² en " + fields.city.value + " × " + sqm +
        " m² + $" + R.BED_BONUS + " por recámara × " + beds + (fields.furnished.checked ? ", +" + percent(R.FURNISHED_FACTOR) + " por amueblado" : "") + " (redondeado a $10)."],
      ["Ingreso bruto anual", money(e.gross), money(rent) + (own === null ? " (renta sugerida)" : " (tu renta de ejemplo)") + " × 12 meses."],
      ["Mantenimiento", money(e.maintenance), percent(R.MAINTENANCE) + " del ingreso bruto."],
      ["Vacancia", money(e.vacancy), percent(R.VACANCY) + " del ingreso bruto: tiempo sin inquilino."],
      ["Reparaciones", money(e.repairs), "$" + R.REPAIRS_M2 + " por m² al año × " + sqm + " m²."],
      ["Ingreso neto estimado", money(e.net), "Bruto − mantenimiento − vacancia − reparaciones. No resta impuestos, seguro ni costos de financiamiento."]
    ];
    var list = $("estimate");
    list.replaceChildren();
    rows.forEach(function (row) {
      var item = el("div", "estimate-row");
      item.append(el("dt", "", row[0]), el("dd", "estimate-value", row[1]), el("dd", "fine-print", row[2]));
      list.append(item);
    });
  }

  function reset() {
    form.reset();
    zones();
    $("preview").replaceChildren();
    $("estimate").replaceChildren();
    $("suggest-hint").textContent = "";
    show(0);
  }
  fields.city.addEventListener("change", zones);
  form.addEventListener("submit", function (e) { e.preventDefault(); if (current < steps.length - 1) go(current + 1); });
  $("back").addEventListener("click", function () { go(current - 1); });
  $("restart").addEventListener("click", function () { reset(); steps[0].querySelector("h2").focus(); });
  // Browsers may restore form values on reload or back navigation: clear them.
  window.addEventListener("pageshow", reset);
  reset();

  // --- Sample owner panel -------------------------------------------------
  function chart(values, name) {
    var svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("viewBox", "0 0 120 44");
    svg.setAttribute("class", "spark");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Interés ficticio por semana en " + name + ": " + values.join(", ") + " vistas");
    var top = Math.max.apply(null, values.concat(1));
    values.forEach(function (v, i) {
      var bar = document.createElementNS(SVG, "rect"), h = Math.max(1, Math.round(v / top * 40));
      bar.setAttribute("x", i * 20 + 3); bar.setAttribute("y", 44 - h);
      bar.setAttribute("width", 14); bar.setAttribute("height", h);
      svg.append(bar);
    });
    return svg;
  }
  window.GLOZ_OWNER.forEach(function (unit) {
    var card = el("article", "owner-card");
    var badges = el("p", "owner-badges"), button = el("button", "btn btn-outline btn-small");
    button.type = "button";
    function paint() {
      var live = unit.status === "published";
      badges.replaceChildren(el("span", "status " + (live ? "status-live" : "status-paused"), live ? "Publicado" : "En pausa"));
      if (live && unit.visits) badges.append(el("span", "status status-visits", "Con visitas esta semana: " + unit.visits));
      button.textContent = live ? "Pausar" : "Reactivar";
      button.setAttribute("aria-label", button.textContent + ": " + unit.name);
    }
    button.addEventListener("click", function () {
      unit.status = unit.status === "published" ? "paused" : "published";
      paint();
      $("owner-live").textContent = unit.name + (unit.status === "published" ? " publicado" : " en pausa") + " (solo en esta pantalla).";
    });
    paint();
    card.append(el("h3", "title-sm", unit.name), badges, chart(unit.interest, unit.name),
      el("p", "fine-print", "Vistas de las últimas 6 semanas (ficticias)"), button);
    $("owner-units").append(card);
  });
})();
