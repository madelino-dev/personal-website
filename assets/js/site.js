// "Show all abstracts" toggle on the research page
document.querySelectorAll(".toggle-abstracts").forEach(function (btn) {
  btn.addEventListener("click", function () {
    var open = btn.getAttribute("aria-pressed") !== "true";
    document.querySelectorAll("details.abstract").forEach(function (d) { d.open = open; });
    btn.setAttribute("aria-pressed", String(open));
    btn.textContent = open ? "Hide all abstracts" : "Show all abstracts";
  });
});

// Open a paper's abstract when arriving via a link like /research/#paper-slug
if (location.hash) {
  var el = document.getElementById(location.hash.slice(1));
  var d = el && el.querySelector("details.abstract");
  if (d) d.open = true;
}

