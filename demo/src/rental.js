// Pure rental arithmetic shared by the pages and the tests. No DOM, no network, no storage.
(function (root) {
  "use strict";
  // Invented values for the demo, in CAD per month.
  var RATE_M2 = { Waterloo: 24, Kitchener: 22, Guelph: 21, Toronto: 34 };
  var BED_BONUS = 150, FURNISHED_FACTOR = 0.10;
  var MAINTENANCE = 0.06, VACANCY = 0.05, REPAIRS_M2 = 12;

  function between(value, min, max) {
    if (value === null || value === undefined || String(value).trim() === "") return null;
    var n = Number(value);
    return Number.isFinite(n) && n >= min && n <= max ? n : null;
  }

  function monthlyCost(home, months) {
    var r = home.rental;
    var term = Math.max(r.minMonths, between(months, 1, 60) || r.minMonths);
    var share = Math.round(r.deposit / term);
    return { rent: home.price, utilities: r.utilities, parking: r.parkingFee, internet: r.internet,
      deposit: share, months: term, total: home.price + r.utilities + r.parkingFee + r.internet + share };
  }

  // Percentage of an example income that the rent takes, or null if there is no usable income.
  function incomeShare(rent, income) {
    var n = between(income, 1, 1000000);
    return n === null ? null : Math.round(rent / n * 100);
  }

  function suggestedRent(city, sqm, beds, furnished) {
    var base = (RATE_M2[city] || 0) * sqm + BED_BONUS * beds;
    return Math.round(base * (furnished ? 1 + FURNISHED_FACTOR : 1) / 10) * 10;
  }

  function ownerEstimate(rent, sqm) {
    var gross = rent * 12;
    var maintenance = Math.round(gross * MAINTENANCE), vacancy = Math.round(gross * VACANCY);
    var repairs = sqm * REPAIRS_M2;
    return { gross: gross, maintenance: maintenance, vacancy: vacancy, repairs: repairs,
      net: gross - maintenance - vacancy - repairs };
  }

  // Ids of the cheapest rental per month and of the one with the lowest total cost per m².
  function compareTags(homes, sqmOf) {
    var rentals = homes.filter(function (h) { return h.rental; });
    if (rentals.length < 2) return { cheapest: null, roomiest: null };
    function best(score) {
      return rentals.reduce(function (a, b) { return score(b) < score(a) ? b : a; }).id;
    }
    return { cheapest: best(function (h) { return monthlyCost(h, 12).total; }),
      roomiest: best(function (h) { return monthlyCost(h, 12).total / sqmOf(h); }) };
  }

  var api = { RATE_M2: RATE_M2, BED_BONUS: BED_BONUS, FURNISHED_FACTOR: FURNISHED_FACTOR, MAINTENANCE: MAINTENANCE,
    VACANCY: VACANCY, REPAIRS_M2: REPAIRS_M2, between: between, monthlyCost: monthlyCost, incomeShare: incomeShare,
    suggestedRent: suggestedRent, ownerEstimate: ownerEstimate, compareTags: compareTags };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GlozRental = api;
})(this);
