const test = require("node:test");
const assert = require("node:assert");
const L = require("../src/logic.js");

const homes = [
  { id: "a", title: "Alpha", area: "Uptown", city: "Waterloo", deal: "sale", kind: "House", price: 500, beds: 3, baths: 2.5, furnished: false, pets: true, parking: true },
  { id: "b", title: "Café Beta", area: "Midtown", city: "Kitchener", deal: "rent", kind: "Studio", price: 100, beds: 0, baths: 1, furnished: true, pets: false, parking: false },
];
const ids = (f) => L.filterHomes(homes, f).map((h) => h.id);

test("payment matches the Python implementation", () => {
  assert.equal(L.monthlyPayment(125000, 20, 25, 5), 582);
  assert.equal(L.monthlyPayment(300000, 20, 20, 0), 1000);
});
test("bad numbers fall back", () => {
  for (const bad of ["", null, "abc", "NaN", "Infinity", "-1", "99"]) assert.equal(L.number(bad, 0, 20, 5), 5);
});
test("filters and sorting", () => {
  assert.deepEqual(ids({ deal: "rent" }), ["b"]);
  assert.deepEqual(ids({ sort: "price_asc" }), ["b", "a"]);
  assert.deepEqual(ids({ q: "<img src=x onerror=alert(1)>" }), []);
  assert.deepEqual(ids({ q: "cafe" }), ["b"]);
});
test("secondary filters", () => {
  assert.deepEqual(ids({ beds: "3" }), ["a"]);
  assert.deepEqual(ids({ baths: "2" }), ["a"]);
  assert.deepEqual(ids({ kind: "Studio" }), ["b"]);
  assert.deepEqual(ids({ furnished: "1" }), ["b"]);
  assert.deepEqual(ids({ pets: "1", parking: "1" }), ["a"]);
  assert.deepEqual(ids({ minPrice: 200 }), ["a"]);
  assert.deepEqual(ids({ maxPrice: "200" }), ["b"]);
  assert.deepEqual(ids({ maxPrice: "-3" }), ["a", "b"]);
});
test("area and price per square metre", () => {
  assert.equal(L.squareMetres(1000), 93);
  assert.equal(L.pricePerM2({ price: 930000, sqft: 1000 }), 10000);
});
test("slider steps are sorted and per deal", () => {
  assert.deepEqual(L.priceSteps(homes, ""), [100, 500]);
  assert.deepEqual(L.priceSteps(homes, "sale"), [500]);
});
test("only known ids survive, from URL or storage", () => {
  assert.deepEqual(L.knownIds(homes, ["a", "a", "zz", "<script>", "b"], 3), ["a", "b"]);
  assert.deepEqual(L.knownIds(homes, { not: "a list" }, 3), []);
});
test("revenue scenario", () => {
  assert.deepEqual(L.revenue("25", "3", 39, 149), { monthly: 1422, yearly: 17064 });
  assert.equal(L.revenue("-5", "abc", 39, 149).monthly, 0);
});
