const test = require("node:test");
const assert = require("node:assert");
const R = require("../src/rental.js");

const home = (id, price, extra) => ({ id, price, rental: { deposit: price, minMonths: 12, utilities: 100, internet: 50, parkingFee: 0, ...extra } });

test("monthly cost adds every item and respects the minimum term", () => {
  assert.equal(R.monthlyCost(home("a", 1200), 12).total, 1200 + 100 + 50 + 100);
  assert.equal(R.monthlyCost(home("a", 1200), 6).months, 12);
  assert.equal(R.monthlyCost(home("a", 1200), 24).deposit, 50);
  assert.equal(R.monthlyCost(home("a", 1200), "abc").months, 12);
});
test("income share ignores unusable input", () => {
  assert.equal(R.incomeShare(1500, "5000"), 30);
  for (const bad of ["", "0", "-1", "NaN", "<script>"]) assert.equal(R.incomeShare(1500, bad), null);
});
test("owner numbers", () => {
  assert.equal(R.suggestedRent("Toronto", 60, 1, false), 2190);
  assert.equal(R.suggestedRent("Toronto", 60, 1, true), 2410);
  assert.deepEqual(R.ownerEstimate(2000, 60), { gross: 24000, maintenance: 1440, vacancy: 1200, repairs: 720, net: 20640 });
});
test("comparison tags need two rentals and skip sales", () => {
  const sqm = (h) => ({ a: 40, b: 100 })[h.id];
  assert.deepEqual(R.compareTags([home("a", 1000), home("b", 1500)], sqm), { cheapest: "a", roomiest: "b" });
  assert.deepEqual(R.compareTags([home("a", 1000), { id: "s", price: 1 }], sqm), { cheapest: null, roomiest: null });
});
