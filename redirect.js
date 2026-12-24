(function () {
  "use strict";
  var page = location.pathname.split("/").pop();
  var known = ["home.html", "compare.html", "agents.html"].indexOf(page) !== -1 ? page : "";
  location.replace("https://hsoja-gloz.pages.dev/" + known + location.search + location.hash);
})();
