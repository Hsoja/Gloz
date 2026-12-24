// Renders the static demo. All text goes through textContent; nothing leaves the browser.
(function () {
  "use strict";
  var R = window.GlozRental, L = window.GlozLogic, HOMES = window.GLOZ_HOMES, KINDS = window.GLOZ_KINDS;
  var FAV_KEY = "gloz-demo-shortlist"; // localStorage: fictional home ids only
  var CMP_KEY = "gloz-demo-compare";   // sessionStorage: ids only, gone when the tab closes
  var FILTER_KEY = "gloz-demo-filters"; // sessionStorage: picks from lists and buttons, never typed text
  var SAVED_LISTS = ["city", "minPrice", "maxPrice", "beds", "baths", "kind", "sort"];
  var SAVED_BOXES = ["furnished", "pets", "parking"];
  var params = new URLSearchParams(location.search);
  var page = document.body.getAttribute("data-page");
  var memory = {};

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function svg(tag, attrs, text) {
    var node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function money(n) { return "$" + n.toLocaleString("en-CA"); }
  function price(h) { return money(h.price) + " / mes"; }
  function perM2(h) { return money(L.pricePerM2(h)) + "/m² al mes"; }
  function beds(h) { return h.beds ? h.beds + (h.beds === 1 ? " recámara" : " recámaras") : "Estudio"; }
  function baths(h) { return h.baths + (h.baths === 1 ? " baño" : " baños"); }
  function m2(h) { return L.squareMetres(h.sqft) + " m²"; }
  function place(h) { return h.area + ", " + h.city; }
  function published(h) { return "Publicado hace " + h.days + (h.days === 1 ? " día" : " días"); }
  function link(h) { return "home.html?id=" + encodeURIComponent(h.id); }
  function home(id) { return HOMES.find(function (h) { return h.id === id; }); }

  // --- Stored ids --------------------------------------------------------
  function read(box, key) {
    try {
      var raw = window[box].getItem(key);
      if (raw === null) return memory[key] || null;
      return JSON.parse(raw);
    } catch (e) { return memory[key] || null; }
  }
  function write(box, key, ids) {
    memory[key] = ids;
    try { window[box].setItem(key, JSON.stringify(ids)); } catch (e) { /* storage blocked */ }
  }
  function favorites() { return L.knownIds(HOMES, read("localStorage", FAV_KEY), 20); }
  function compared() { return L.knownIds(HOMES, read("sessionStorage", CMP_KEY), L.MAX_COMPARE); }
  function setCompared(ids) { write("sessionStorage", CMP_KEY, ids); }
  function toggle(list, id) {
    var i = list.indexOf(id);
    if (i === -1) list.push(id); else list.splice(i, 1);
    return list;
  }
  function say(text) { var live = $("live"); if (live) live.textContent = text; }

  function heartButton(h) {
    var button = el("button", "heart");
    button.type = "button";
    var icon = svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" });
    icon.append(svg("path", { d: "M12 21s-8-5.2-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.8-8 11-8 11z" }));
    button.append(icon);
    function paint() {
      var on = favorites().indexOf(h.id) !== -1;
      button.setAttribute("aria-pressed", String(on));
      button.setAttribute("aria-label", (on ? "Quitar de favoritos: " : "Guardar en favoritos: ") + h.title);
    }
    button.addEventListener("click", function () {
      write("localStorage", FAV_KEY, toggle(favorites(), h.id));
      paint();
    });
    paint();
    return button;
  }

  function compareButton(h, after) {
    var button = el("button", "btn btn-outline btn-small");
    button.type = "button";
    function paint() {
      var on = compared().indexOf(h.id) !== -1;
      button.textContent = on ? "En comparador ✓" : "Comparar";
      button.setAttribute("aria-pressed", String(on));
      button.setAttribute("aria-label", button.textContent + ": " + h.title);
    }
    button.addEventListener("click", function () {
      var ids = compared();
      if (ids.indexOf(h.id) === -1 && ids.length >= L.MAX_COMPARE) {
        say("Solo puedes comparar " + L.MAX_COMPARE + " depas. Quita uno para agregar otro.");
        return;
      }
      setCompared(toggle(ids, h.id));
      say("");
      paint();
      if (after) after();
    });
    paint();
    return button;
  }

  function photo(h, eager) {
    var img = el("img");
    img.src = "img/" + h.image + "-800.jpg"; img.alt = h.alt; img.width = 800; img.height = 600;
    img.loading = eager ? "eager" : "lazy"; img.decoding = "async";
    return img;
  }
  function badge(h) {
    if (h.oldPrice) return el("span", "badge badge-drop", "Bajó la renta");
    if (h.days <= 7) return el("span", "badge badge-new", "Nuevo");
    return null;
  }

  function card(h, index, onCompare) {
    var article = el("article", "home-card"); article.id = "card-" + h.id; article.tabIndex = -1;
    var media = el("div", "home-card-media");
    media.append(photo(h, index < 2), el("span", "deal-tag deal-" + h.deal, "En renta"));
    var tag = badge(h);
    if (tag) media.append(tag);
    media.append(heartButton(h));
    var body = el("div", "home-card-body");
    var title = el("h3", "home-card-title"), a = el("a", "", h.title); a.href = link(h); title.append(a);
    body.append(el("p", "price", price(h)), el("p", "total-cost", "Total estimado: " + money(R.monthlyCost(h, 12).total) + " al mes"), title, el("p", "place", place(h)),
      el("p", "muted", beds(h) + " · " + baths(h) + " · " + m2(h)),
      el("p", "fine-print", published(h)), compareButton(h, onCompare));
    article.append(media, body);
    return article;
  }

  // --- Illustrated map ---------------------------------------------------
  function drawMap(found) {
    var map = $("map");
    map.replaceChildren();
    map.append(svg("rect", { width: 600, height: 360, "class": "map-land" }),
      svg("path", { d: "M330 360C380 330 450 345 500 325S570 300 600 305V360Z", "class": "map-water" }),
      svg("path", { d: "M0 180C120 150 220 210 340 170S500 160 600 130M150 0C170 90 130 250 160 360M330 0C350 100 440 180 470 325", "class": "map-road" }));
    [["Waterloo", 70, 40], ["Guelph", 360, 40], ["Kitchener", 70, 320], ["Toronto", 455, 195]].forEach(function (c) {
      map.append(svg("text", { x: c[1], y: c[2], "class": "map-city" }, c[0]));
    });
    found.forEach(function (h) {
      var pin = svg("g", { "class": "pin", transform: "translate(" + h.x + " " + h.y + ")", tabindex: "0", role: "button",
        "aria-label": "Ver " + h.title + ", " + price(h) + ", " + place(h) });
      pin.append(svg("circle", { r: 22, "class": "pin-hit" }),
        svg("path", { d: "M0 12C-9 2-12-3-12-9a12 12 0 0 1 24 0c0 6-3 11-12 21z" }), svg("circle", { cy: -9, r: 4.5, "class": "pin-dot" }));
      function choose() {
        document.querySelectorAll(".home-card.is-active, .pin.is-active").forEach(function (n) { n.classList.remove("is-active"); });
        var target = $("card-" + h.id);
        pin.classList.add("is-active");
        target.classList.add("is-active");
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: "center" });
      }
      pin.addEventListener("click", choose);
      pin.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); choose(); }
      });
      map.append(pin);
    });
  }

  function browse() {
    var form = $("filters"), fields = form.elements;
    var sheet = $("sheet"), opener = $("open-filters"), mapBox = $("map-box");
    var phone = window.matchMedia("(max-width: 760px)"), stacked = window.matchMedia("(max-width: 960px)"), refreshCompare = null;

    function values() { return Object.fromEntries(new FormData(form)); }
    // A value is applied only if the list or button group already offers it.
    function choose(name, value) {
      var field = fields[name], list = field instanceof RadioNodeList ? Array.from(field) : Array.from(field.options);
      var found = list.find(function (item) { return item.value === value; });
      if (!found) return;
      if (field instanceof RadioNodeList) found.checked = true; else field.value = value;
    }
    function save() {
      var kept = {};
      SAVED_LISTS.forEach(function (n) { kept[n] = fields[n].value; });
      SAVED_BOXES.forEach(function (n) { kept[n] = fields[n].checked; });
      write("sessionStorage", FILTER_KEY, kept);
    }
    function restore() {
      var kept = read("sessionStorage", FILTER_KEY);
      if (!kept || typeof kept !== "object") return;
      SAVED_LISTS.forEach(function (n) { if (typeof kept[n] === "string") choose(n, kept[n]); });
      SAVED_BOXES.forEach(function (n) { fields[n].checked = kept[n] === true; });
    }
    // Links can name a city, a search and a maximum rent.
    function fromLink() {
      if (params.get("q")) fields.q.value = params.get("q").slice(0, 60);
      if (params.get("city")) choose("city", params.get("city"));
      var max = L.number(params.get("maxPrice"), 1, 20000000, null);
      if (max === null) return;
      var list = fields.maxPrice;
      if (!Array.from(list.options).some(function (o) { return o.value === String(max); })) list.add(new Option(money(max), String(max)));
      list.value = String(max);
    }
    function tray() {
      var n = compared().length;
      if (refreshCompare) refreshCompare();
      $("tray").hidden = !n;
      $("tray-text").textContent = n + " de " + L.MAX_COMPARE + " en el comparador";
    }
    function draw() {
      var found = L.filterHomes(HOMES, values());
      var text = found.length + (found.length === 1 ? " depa" : " depas");
      $("count").textContent = text + (fields.city.value ? " en " + fields.city.value : "");
      $("apply-filters").textContent = "Ver " + text;
      $("results").replaceChildren.apply($("results"), found.map(function (h, i) { return card(h, i, tray); }));
      $("empty").hidden = !!found.length;
      drawMap(found);
      activeFilters();
      tray();
      save();
    }
    // One removable chip per active filter; the sort order is not a filter.
    function activeFilters() {
      var box = $("active-filters"), list = [];
      function add(label, remove) { list.push([label, remove]); }
      // A radio group ignores value = "", so its "any" option is checked directly.
      function blank(name) {
        return function () {
          var field = fields[name];
          if (field instanceof RadioNodeList) field[0].checked = true; else field.value = "";
        };
      }
      if (fields.q.value.trim()) add("“" + fields.q.value.trim() + "”", blank("q"));
      if (fields.city.value) add(fields.city.value, blank("city"));
      if (fields.minPrice.value) add("Desde " + money(Number(fields.minPrice.value)), blank("minPrice"));
      if (fields.maxPrice.value) add("Hasta " + money(Number(fields.maxPrice.value)), blank("maxPrice"));
      if (fields.beds.value) add(fields.beds.value + "+ recámaras", blank("beds"));
      if (fields.baths.value) add(fields.baths.value + "+ baños", blank("baths"));
      if (fields.kind.value) add(KINDS[fields.kind.value], blank("kind"));
      [["furnished", "Amueblado"], ["pets", "Mascotas"], ["parking", "Estacionamiento"]].forEach(function (c) {
        if (fields[c[0]].checked) add(c[1], function () { fields[c[0]].checked = false; });
      });
      box.replaceChildren.apply(box, list.map(function (item, i) {
        var button = el("button", "active-chip", item[0] + " ×");
        button.type = "button";
        button.setAttribute("aria-label", item[0] + " ×, quitar filtro");
        button.addEventListener("click", function () {
          item[1]();
          draw();
          var next = box.children[Math.min(i, box.children.length - 1)];
          (next || $("f-q")).focus();
        });
        return button;
      }));
    }
    function clear() {
      form.reset();
      draw();
    }
    // Phones get a bottom sheet that holds the focus; wider screens unfold the filters in place.
    function openSheet(open) {
      sheet.classList.toggle("is-open", open);
      document.body.classList.toggle("sheet-open", open);
      opener.setAttribute("aria-expanded", String(open));
      if (phone.matches) (open ? $("close-filters") : opener).focus();
    }

    restore();
    fromLink();
    mapBox.open = !stacked.matches;
    form.addEventListener("input", draw);
    form.addEventListener("submit", function (e) {
      e.preventDefault(); draw(); $("results-head").scrollIntoView();
    });
    $("clear-filters").addEventListener("click", clear);
    $("clear-empty").addEventListener("click", function () { clear(); $("f-q").focus(); });
    opener.addEventListener("click", function () { openSheet(!sheet.classList.contains("is-open")); });
    $("close-filters").addEventListener("click", function () { openSheet(false); });
    $("apply-filters").addEventListener("click", function () { openSheet(false); });
    document.addEventListener("keydown", function (e) {
      if (!phone.matches || !sheet.classList.contains("is-open")) return;
      if (e.key === "Escape") openSheet(false);
      if (e.key !== "Tab") return;
      var focusable = sheet.querySelectorAll("button, input, select");
      var first = focusable[0], last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    refreshCompare = compare(draw);
    phone.addEventListener("change", function () {
      if (sheet.classList.contains("is-open")) openSheet(false);
    });
    stacked.addEventListener("change", function () { mapBox.open = !stacked.matches; });
    draw();
  }

  // --- Two modes -------------------------------------------------------------
  function modes() {
    var buttons = { search: $("mode-search"), owner: $("mode-owner") };
    function set(mode) {
      ["search", "owner"].forEach(function (m) {
        buttons[m].setAttribute("aria-pressed", String(m === mode));
        $("view-" + m).hidden = m !== mode;
      });
    }
    function go() {
      var id = location.hash.slice(1);
      if (id === "publicar") set("owner");
      else if (id === "comparar" || id === "explorar" || id === "") set("search");
      var target = id && $(id === "publicar" ? "view-owner" : id);
      if (target) target.scrollIntoView();
    }
    function plain() { history.replaceState(null, "", location.pathname + location.search); }
    buttons.search.addEventListener("click", function () { plain(); set("search"); });
    buttons.owner.addEventListener("click", function () { history.replaceState(null, "", "#publicar"); set("owner"); });
    // Header links to this same page must not reload it, or the filters would be lost.
    document.querySelectorAll('.demo-nav a[href^="index.html"]').forEach(function (a) {
      a.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        var hash = a.hash || "";
        history.replaceState(null, "", location.pathname + location.search + hash);
        if (!hash) { set("search"); window.scrollTo(0, 0); } else go();
      });
    });
    window.addEventListener("hashchange", go);
    go();
  }

  // --- Rental detail ----------------------------------------------------------
  function longDate(iso) {
    return new Date(iso + "T12:00:00").toLocaleDateString("es-MX", { day: "numeric", month: "long", year: "numeric" });
  }
  function items(id, list) { list.forEach(function (text) { $(id).append(el("li", "", text)); }); }

  function rental(h) {
    var r = h.rental, form = $("cost");
    $("rental").hidden = false;
    $("terms").textContent = "Disponible (fecha ficticia): " + longDate(r.available) + " · Plazo mínimo: " + r.minMonths +
      " meses · Depósito: " + money(r.deposit);
    items("includes", r.includes); items("excludes", r.excludes); items("requirements", r.requirements);
    items("rules", Object.keys(r.rules).map(function (k) { return k + ": " + r.rules[k]; }));
    items("nearby", r.nearby.map(function (n) { return n[0] + " · " + n[1]; }));
    Array.from(form.elements.term.options).forEach(function (o) { o.disabled = Number(o.value) < r.minMonths; });

    function draw() {
      var c = R.monthlyCost(h, form.elements.term.value);
      $("breakdown").replaceChildren();
      [["Renta", c.rent], ["Servicios estimados", c.utilities], ["Estacionamiento", c.parking], ["Internet", c.internet],
        ["Depósito ÷ " + c.months + " meses", c.deposit]].forEach(function (row) {
        var line = el("div");
        line.append(el("dt", "", row[0]), el("dd", "", money(row[1])));
        $("breakdown").append(line);
      });
      $("total").textContent = "Total: " + money(c.total) + " al mes";
      var share = R.incomeShare(h.price, form.elements.income.value);
      $("share").textContent = share === null ? "" : "La renta es el " + share + "% del ingreso de ejemplo.";
    }
    form.addEventListener("input", draw);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    window.addEventListener("pageshow", function () { form.reset(); draw(); });
    draw();
    visit();
  }

  // Kept in the page only: reloading forgets it, and nothing is requested from anyone.
  function visit() {
    var form = $("visit"), open = $("visit-open"), done = $("visit-done");
    function choices(box, name, values) {
      values.forEach(function (v, i) {
        var label = el("label", "chip"), input = el("input");
        input.type = "radio"; input.name = name; input.value = v; input.defaultChecked = i === 0;
        label.append(input, el("span", "", v));
        $(box).append(label);
      });
    }
    choices("days", "day", ["jueves", "viernes", "sábado", "domingo"]);
    choices("hours", "hour", ["11:00 am", "1:30 pm", "5:00 pm"]);
    function state(name) {
      open.hidden = name !== "closed";
      form.hidden = name !== "choosing";
      done.hidden = name !== "booked";
      open.setAttribute("aria-expanded", String(name === "choosing"));
    }
    open.addEventListener("click", function () { state("choosing"); form.querySelector("input").focus(); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      state("booked");
      $("visit-text").textContent = "Visita simulada: " + form.elements.day.value + " " + form.elements.hour.value;
      $("visit-text").focus();
    });
    $("visit-cancel").addEventListener("click", function () { form.reset(); state("closed"); open.focus(); });
  }

  // Simple schematic drawn from the room counts; not a real floor plan.
  function sketch(h) {
    var drawing = svg("svg", { viewBox: "0 0 400 300", "class": "sketch", role: "img",
      "aria-label": "Plano ilustrativo de " + h.title });
    var rooms = ["Sala", "Cocina"];
    for (var i = 1; i <= h.beds; i++) rooms.push("Rec. " + i);
    rooms.push("Baño");
    var cols = rooms.length > 4 ? 3 : 2, rows = Math.ceil(rooms.length / cols);
    rooms.forEach(function (name, n) {
      var w = 360 / cols, hgt = 260 / rows, x = 20 + (n % cols) * w, y = 20 + Math.floor(n / cols) * hgt;
      drawing.append(svg("rect", { x: x, y: y, width: w, height: hgt }),
        svg("text", { x: x + w / 2, y: y + hgt / 2 + 5 }, name));
    });
    return drawing;
  }

  function detail() {
    var h = home(params.get("id"));
    if (!h) { $("missing").hidden = false; return; }
    $("home").hidden = false;
    document.title = h.title + " | Gloz demo";

    var views = [["Foto", function () { return photo(h, true); }], ["Plano ilustrativo", function () { return sketch(h); }]];
    var thumbs = $("thumbs");
    views.forEach(function (view, i) {
      var button = el("button", "chip-button", view[0]);
      button.type = "button";
      button.addEventListener("click", function () { show(i); });
      thumbs.append(button);
    });
    function show(i) {
      $("photo").replaceChildren(views[i][1]());
      Array.from(thumbs.children).forEach(function (b, n) { b.setAttribute("aria-pressed", String(n === i)); });
    }
    show(0);

    $("title").textContent = h.title;
    $("place").textContent = place(h);
    $("price").textContent = price(h);
    $("per-m2").textContent = perM2(h);
    $("facts").textContent = [KINDS[h.kind], beds(h), baths(h), m2(h)].filter(function (v, i, all) { return all.indexOf(v) === i; }).join(" · ");
    $("published").textContent = published(h) + (h.oldPrice ? " · Antes " + money(h.oldPrice) + " / mes" : "");
    $("summary").textContent = h.summary;
    h.features.concat(h.furnished ? [] : ["Sin amueblar"], h.pets ? ["Se aceptan mascotas"] : ["No se aceptan mascotas"],
      h.parking ? ["Con estacionamiento"] : ["Sin estacionamiento"])
      .forEach(function (f) { $("features").append(el("li", "", f)); });
    $("actions").append(heartButton(h), compareButton(h));

    rental(h);
  }

  // changed: tells the home page to repaint its cards after the comparator is edited.
  function compare(changed) {
    var form = $("pick"), add = $("add");
    var wanted = params.getAll("home");
    if (wanted.length) setCompared(L.knownIds(HOMES, wanted, L.MAX_COMPARE));
    else if (page === "compare" && read("sessionStorage", CMP_KEY) === null) setCompared(favorites().slice(0, L.MAX_COMPARE));
    var rows = [["Costo total al mes (12 meses)", function (h) { return money(R.monthlyCost(h, 12).total); }],
      ["Depósito", function (h) { return money(h.rental.deposit); }], ["Renta", price], ["Superficie", m2], ["Renta por m²", perM2],
      ["Mascotas", function (h) { return h.pets ? "Sí" : "No"; }], ["Amueblado", function (h) { return h.furnished ? "Sí" : "No"; }],
      ["Disponible", function (h) { return longDate(h.rental.available); }],
      ["Recámaras", function (h) { return h.beds || "Estudio"; }], ["Baños", function (h) { return h.baths; }], ["Barrio", place]];
    function draw() {
      var ids = compared(), chosen = ids.map(home), table = $("table");
      add.replaceChildren(new Option(ids.length >= L.MAX_COMPARE ? "Comparador lleno" : "Elige un depa", ""));
      HOMES.forEach(function (h) { if (ids.indexOf(h.id) === -1) add.add(new Option(h.title + " (" + price(h) + ")", h.id)); });
      add.disabled = ids.length >= L.MAX_COMPARE;
      table.replaceChildren();
      $("table-wrap").hidden = !chosen.length;
      $("nothing").hidden = !!chosen.length;
      $("clear").disabled = !chosen.length;
      if (!chosen.length) return;
      var tags = R.compareTags(chosen, function (h) { return L.squareMetres(h.sqft); });
      var head = table.createTHead().insertRow();
      head.append(el("th", "", "Dato"));
      chosen.forEach(function (h) {
        var th = el("th"), a = el("a", "", h.title), remove = el("button", "btn btn-quiet", "Quitar");
        a.href = link(h);
        remove.type = "button";
        remove.setAttribute("aria-label", "Quitar del comparador: " + h.title);
        remove.addEventListener("click", function () { setCompared(toggle(compared(), h.id)); draw(); notify(); add.focus(); });
        th.append(a);
        if (tags.cheapest === h.id) th.append(el("span", "win", "Menor costo al mes"));
        if (tags.roomiest === h.id) th.append(el("span", "win", "Más espacio por tu dinero"));
        th.append(remove);
        head.append(th);
      });
      var body = table.createTBody();
      rows.forEach(function (row) {
        var tr = body.insertRow(); tr.append(el("th", "", row[0]));
        chosen.forEach(function (h) { tr.append(el("td", "", String(row[1](h)))); });
      });
    }
    function notify() { if (changed) changed(); }
    add.addEventListener("change", function () {
      var ids = compared();
      if (add.value) ids.push(add.value);
      setCompared(L.knownIds(HOMES, ids, L.MAX_COMPARE));
      draw();
      notify();
    });
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    $("clear").addEventListener("click", function () { setCompared([]); draw(); notify(); });
    $("clear-favorites").addEventListener("click", function () {
      write("localStorage", FAV_KEY, []);
      say("Favoritos borrados.");
      notify();
    });
    draw();
    return draw;
  }

  function agents() {
    var scenario = $("scenario"), preview = $("builder");
    function totals() {
      var r = L.revenue(scenario.elements.agents.value, scenario.elements.brokerages.value, 39, 149);
      $("rev-month").textContent = money(r.monthly) + " al mes";
      $("rev-year").textContent = money(r.yearly) + " al año, antes de costos";
    }
    function listing() {
      var e = preview.elements;
      $("pv-title").textContent = e.title.value.trim() || "Título de tu anuncio";
      $("pv-area").textContent = e.area.value.trim() || "Barrio, ciudad";
      $("pv-price").textContent = money(L.number(e.price.value, 0, 20000000, 0));
    }
    [scenario, preview].forEach(function (f) { f.addEventListener("submit", function (e) { e.preventDefault(); }); });
    scenario.addEventListener("input", totals);
    preview.addEventListener("input", listing);
    totals(); listing();
  }

  ({ browse: browse, detail: detail, compare: compare, agents: agents })[page]();
  if (page === "browse") modes();
  if (page === "agents") window.addEventListener("pageshow", function () { $("builder").reset(); $("builder").dispatchEvent(new Event("input")); });
})();
