// Pure functions shared by the pages and the tests. No DOM, no network.
(function (root) {
  "use strict";
  var MAX_COMPARE = 3;

  function number(value, min, max, fallback) {
    if (value === null || value === undefined || String(value).trim() === "") return fallback;
    var n = Number(value);
    return Number.isFinite(n) && n >= min && n <= max ? n : fallback;
  }

  // Same formula as app/mortgage.py: semi-annual compounding.
  function monthlyPayment(price, downPercent, years, rate) {
    var principal = price - Math.round(price * downPercent / 100);
    var months = years * 12;
    var r = Math.pow(1 + rate / 200, 1 / 6) - 1;
    return Math.round(r === 0 ? principal / months : principal * r / (1 - Math.pow(1 + r, -months)));
  }

  function filterHomes(homes, f) {
    var needle = String(f.q || "").trim().slice(0, 60).toLowerCase();
    var max = number(f.maxPrice, 1, 20000000, null);
    var out = homes.filter(function (h) {
      return (!needle || (h.title + " " + h.area + " " + h.city).toLowerCase().indexOf(needle) !== -1) &&
        (!f.deal || h.deal === f.deal) && (!f.city || h.city === f.city) &&
        (max === null || h.price <= max);
    });
    if (f.sort === "price_asc") out.sort(function (a, b) { return a.price - b.price; });
    if (f.sort === "price_desc") out.sort(function (a, b) { return b.price - a.price; });
    return out;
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

  var api = { MAX_COMPARE: MAX_COMPARE, number: number, monthlyPayment: monthlyPayment,
    filterHomes: filterHomes, knownIds: knownIds, revenue: revenue };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GlozLogic = api;
})(this);
