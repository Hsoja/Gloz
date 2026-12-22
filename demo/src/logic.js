// Pure functions shared by the pages and the tests. No DOM, no network.
(function (root) {
  "use strict";
  var MAX_COMPARE = 3, MAX_PRICE = 20000000, SQFT_TO_M2 = 0.09290304;

  function number(value, min, max, fallback) {
    if (value === null || value === undefined || String(value).trim() === "") return fallback;
    var n = Number(value);
    return Number.isFinite(n) && n >= min && n <= max ? n : fallback;
  }

  function squareMetres(sqft) { return Math.round(sqft * SQFT_TO_M2); }
  function pricePerM2(h) { return Math.round(h.price / squareMetres(h.sqft)); }

  // Same formula as app/mortgage.py: semi-annual compounding.
  function monthlyPayment(price, downPercent, years, rate) {
    var principal = price - Math.round(price * downPercent / 100);
    var months = years * 12;
    var r = Math.pow(1 + rate / 200, 1 / 6) - 1;
    return Math.round(r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months)));
  }

  function fold(text) {
    return String(text || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function filterHomes(homes, f) {
    var needle = fold(f.q).trim().slice(0, 60);
    var min = number(f.minPrice, 0, MAX_PRICE, null);
    var max = number(f.maxPrice, 1, MAX_PRICE, null);
    var beds = number(f.beds, 0, 5, 0), baths = number(f.baths, 0, 5, 0);
    var out = homes.filter(function (h) {
      return (!needle || fold(h.title + " " + h.area + " " + h.city).indexOf(needle) !== -1) &&
        (!f.deal || h.deal === f.deal) && (!f.city || h.city === f.city) && (!f.kind || h.kind === f.kind) &&
        h.beds >= beds && h.baths >= baths &&
        (!f.furnished || h.furnished) && (!f.pets || h.pets) && (!f.parking || h.parking) &&
        (min === null || h.price >= min) && (max === null || h.price <= max);
    });
    if (f.sort === "price_asc") out.sort(function (a, b) { return a.price - b.price; });
    if (f.sort === "price_desc") out.sort(function (a, b) { return b.price - a.price; });
    return out;
  }

  // Distinct prices, ascending: the stops of the price sliders.
  function priceSteps(homes, deal) {
    return homes.filter(function (h) { return !deal || h.deal === deal; })
      .map(function (h) { return h.price; })
      .sort(function (a, b) { return a - b; })
      .filter(function (p, i, all) { return i === 0 || p !== all[i - 1]; });
  }

  // Keeps only known ids, without duplicates.
  function knownIds(homes, ids, limit) {
    var out = [];
    (Array.isArray(ids) ? ids : []).forEach(function (id) {
      if (out.length < limit && out.indexOf(id) === -1 && homes.some(function (h) { return h.id === id; })) out.push(id);
    });
    return out;
  }

  // Scenario arithmetic for the business page, not a forecast.
  function revenue(agents, brokerages, agentPrice, brokerPrice) {
    var monthly = Math.floor(number(agents, 0, 10000, 0)) * agentPrice +
      Math.floor(number(brokerages, 0, 1000, 0)) * brokerPrice;
    return { monthly: monthly, yearly: monthly * 12 };
  }

  var api = { MAX_COMPARE: MAX_COMPARE, number: number, squareMetres: squareMetres, pricePerM2: pricePerM2,
    monthlyPayment: monthlyPayment, filterHomes: filterHomes, priceSteps: priceSteps,
    knownIds: knownIds, revenue: revenue };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GlozLogic = api;
})(this);
