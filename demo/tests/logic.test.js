const test = require("node:test");
const assert = require("node:assert");
const L = require("../src/logic.js");

const homes = [
  { id: "a", title: "Alpha", area: "Uptown", city: "Waterloo", deal: "sale", price: 500 },
  { id: "b", title: "Beta", area: "Midtown", city: "Kitchener", deal: "rent", price: 100 },
];

test("payment matches the Python implementation", () => {
  assert.equal(L.monthlyPayment(125000, 20, 25, 5), 582);
  assert.equal(L.monthlyPayment(300000, 20, 20, 0), 1000);
});
test("bad numbers fall back", () => {
  for (const bad of ["", null, "abc", "NaN", "Infinity", "-1", "99"]) assert.equal(L.number(bad, 0, 20, 5), 5);
});
test("filters and sorting", () => {
  assert.deepEqual(L.filterHomes(homes, { deal: "rent" }).map((h) => h.id), ["b"]);
  assert.deepEqual(L.filterHomes(homes, { sort: "price_asc" }).map((h) => h.id), ["b", "a"]);
  assert.equal(L.filterHomes(homes, { q: "<img src=x onerror=alert(1)>" }).length, 0);
});
test("only known ids survive, from URL or storage", () => {
  assert.deepEqual(L.knownIds(homes, ["a", "a", "zz", "<script>", "b"], 3), ["a", "b"]);
  assert.deepEqual(L.knownIds(homes, { not: "a list" }, 3), []);
});
test("revenue scenario", () => {
  assert.deepEqual(L.revenue("25", "3", 39, 149), { monthly: 1422, yearly: 17064 });
  assert.equal(L.revenue("-5", "abc", 39, 149).monthly, 0);
});
