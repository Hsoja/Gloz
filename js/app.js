// Renders the static demo. All text goes through textContent; nothing leaves the browser.
(function () {
  "use strict";
  var L = window.GlozLogic, HOMES = window.GLOZ_HOMES;
  var KEY = "gloz-demo-shortlist"; // listing ids only, never personal data
  var params = new URLSearchParams(location.search);
  var page = document.body.getAttribute("data-page");
  var memory = [];

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function money(n) { return "$" + n.toLocaleString("en-CA"); }
  function price(h) { return money(h.price) + (h.deal === "rent" ? "/mo" : ""); }
  function link(h) { return "home.html?id=" + encodeURIComponent(h.id); }
  function photo(h) {
    var img = el("img");
    img.src = "img/" + h.image + "-800.jpg"; img.alt = h.alt; img.width = 800; img.height = 600; img.loading = "lazy";
    return img;
  }
  function shortlist() {
    try { memory = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { /* storage blocked */ }
    return L.knownIds(HOMES, memory, 20);
  }
  function store(ids) {
    memory = ids;
    try { localStorage.setItem(KEY, JSON.stringify(ids)); } catch (e) { /* storage blocked */ }
  }
  function card(h) {
    var a = el("a", "home-card-link"); a.href = link(h);
    var media = el("div", "home-card-media"); media.append(photo(h), el("span", "deal-tag deal-" + h.deal, "For " + h.deal));
    var body = el("div", "home-card-body");
    body.append(el("p", "price", price(h)), el("h3", "home-card-title", h.title), el("p", "place", h.area + ", " + h.city),
      el("p", "muted", (h.beds ? h.beds + " bed" : "Studio") + " · " + h.baths + " bath · " + h.sqft.toLocaleString("en-CA") + " sq ft"));
    a.append(media, body);
    var article = el("article", "home-card"); article.append(a);
    return article;
  }

  function browse() {
    var form = $("filters");
    ["q", "deal", "city", "maxPrice", "sort"].forEach(function (n) { if (params.get(n)) form.elements[n].value = params.get(n); });
    function draw() {
      var found = L.filterHomes(HOMES, Object.fromEntries(new FormData(form)));
      $("count").textContent = found.length + (found.length === 1 ? " home" : " homes");
      $("results").replaceChildren.apply($("results"), found.map(card));
    }
    form.addEventListener("input", draw);
    form.addEventListener("submit", function (e) { e.preventDefault(); draw(); });
    draw();
  }

  function detail() {
    var h = HOMES.find(function (x) { return x.id === params.get("id"); });
    if (!h) { $("missing").hidden = false; return; }
    $("home").hidden = false;
    document.title = h.title + " | Gloz demo";
    $("photo").append(photo(h));
    $("title").textContent = h.title;
    $("place").textContent = h.area + ", " + h.city;
    $("price").textContent = price(h);
    $("summary").textContent = h.summary;
    h.features.forEach(function (f) { $("features").append(el("li", "", f)); });
    $("compare-link").href = "compare.html?home=" + h.id;
    var save = $("save");
    function label() {
      var on = shortlist().indexOf(h.id) !== -1;
      save.textContent = on ? "Remove from shortlist" : "Add to shortlist";
      save.setAttribute("aria-pressed", String(on));
    }
    save.addEventListener("click", function () {
      var ids = shortlist(), i = ids.indexOf(h.id);
      if (i === -1) ids.push(h.id); else ids.splice(i, 1);
      store(ids); label();
    });
    label();
    if (h.deal !== "sale") return;
    $("payment").hidden = false;
    var form = $("calc");
    function draw() {
      var e = form.elements;
      $("monthly").textContent = money(L.monthlyPayment(h.price, L.number(e.down.value, 5, 35, 20),
        L.number(e.years.value, 15, 30, 25), L.number(e.rate.value, 0, 20, 5)));
    }
    form.addEventListener("input", draw);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    draw();
  }

  function compare() {
    var form = $("pick"), selects = form.querySelectorAll("select");
    var wanted = params.getAll("home");
    var ids = L.knownIds(HOMES, wanted.length ? wanted : shortlist(), L.MAX_COMPARE);
    selects.forEach(function (s, i) {
      HOMES.forEach(function (h) { s.add(new Option(h.title + " (" + price(h) + ")", h.id)); });
      s.value = ids[i] || "";
    });
    var rows = [["Price", price], ["Location", function (h) { return h.area + ", " + h.city; }],
      ["Type", function (h) { return h.kind; }], ["Bedrooms", function (h) { return h.beds || "Studio"; }],
      ["Bathrooms", function (h) { return h.baths; }], ["Interior", function (h) { return h.sqft.toLocaleString("en-CA") + " sq ft"; }],
      ["Features", function (h) { return h.features.join(", "); }]];
    function draw() {
      var chosen = L.knownIds(HOMES, Array.from(selects, function (s) { return s.value; }), L.MAX_COMPARE)
        .map(function (id) { return HOMES.find(function (h) { return h.id === id; }); });
      var table = $("table");
      table.replaceChildren();
      $("table-wrap").hidden = !chosen.length;
      $("nothing").hidden = !!chosen.length;
      if (!chosen.length) return;
      var head = table.createTHead().insertRow();
      head.append(el("th", "", "Detail"));
      chosen.forEach(function (h) { var th = el("th"), a = el("a", "", h.title); a.href = link(h); th.append(a); head.append(th); });
      var body = table.createTBody();
      rows.forEach(function (row) {
        var tr = body.insertRow(); tr.append(el("th", "", row[0]));
        chosen.forEach(function (h) { tr.append(el("td", "", String(row[1](h)))); });
      });
    }
    form.addEventListener("change", draw);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    $("clear").addEventListener("click", function () { store([]); selects.forEach(function (s) { s.value = ""; }); draw(); });
    draw();
  }

  function agents() {
    var scenario = $("scenario"), preview = $("builder");
    function money_() {
      var r = L.revenue(scenario.elements.agents.value, scenario.elements.brokerages.value, 39, 149);
      $("rev-month").textContent = money(r.monthly);
      $("rev-year").textContent = money(r.yearly) + " a year, before any costs";
    }
    function listing() {
      var e = preview.elements;
      $("pv-title").textContent = e.title.value.trim() || "Your listing title";
      $("pv-area").textContent = e.area.value.trim() || "Neighbourhood, city";
      $("pv-price").textContent = money(L.number(e.price.value, 0, 20000000, 0));
    }
    [scenario, preview].forEach(function (f) { f.addEventListener("submit", function (e) { e.preventDefault(); }); });
    scenario.addEventListener("input", money_);
    preview.addEventListener("input", listing);
    money_(); listing();
  }

  ({ browse: browse, detail: detail, compare: compare, agents: agents })[page]();
})();
