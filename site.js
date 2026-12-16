(function () {
  "use strict";

  var cards = Array.prototype.slice.call(document.querySelectorAll("[data-project-card]"));
  var controls = document.querySelector("[data-project-controls]");
  var searchInput = document.getElementById("project-search");
  var status = document.getElementById("project-status");
  var emptyState = document.querySelector("[data-project-empty]");
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var resetButtons = Array.prototype.slice.call(document.querySelectorAll("[data-reset], [data-reset-empty]"));
  var printButtons = Array.prototype.slice.call(document.querySelectorAll("[data-print]"));
  var activeCategory = "all";

  function normalize(value) {
    return (value || "")
      .toLocaleLowerCase("zh-CN")
      .normalize("NFKC")
      .replace(/\s+/g, " ")
      .trim();
  }

  function updateProjectList() {
    var query = normalize(searchInput ? searchInput.value : "");
    var visibleCount = 0;
    cards.forEach(function (card) {
      var matchesCategory = activeCategory === "all" || card.dataset.category === activeCategory;
      var searchable = normalize(card.dataset.search + " " + card.textContent);
      var matchesQuery = !query || query.split(" ").every(function (term) {
        return searchable.indexOf(term) !== -1;
      });
      var isVisible = matchesCategory && matchesQuery;
      card.hidden = !isVisible;
      if (isVisible) visibleCount += 1;
    });

    if (status) {
      if (visibleCount === 0) {
        status.textContent = "没有匹配的项目";
      } else if (activeCategory === "all" && !query) {
        status.textContent = "显示全部 " + visibleCount + " 个项目";
      } else {
        status.textContent = "显示 " + visibleCount + " / " + cards.length + " 个项目";
      }
    }
    if (emptyState) emptyState.hidden = visibleCount !== 0;
  }

  function setCategory(category) {
    activeCategory = category;
    filterButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.filter === category));
    });
  }

  function resetFilters() {
    if (searchInput) searchInput.value = "";
    setCategory("all");
    updateProjectList();
    if (searchInput) searchInput.focus();
  }

  if (controls) controls.hidden = false;
  cards.forEach(function (card) { card.hidden = false; });
  if (emptyState) emptyState.hidden = true;

  filterButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      setCategory(button.dataset.filter || "all");
      updateProjectList();
    });
  });
  if (searchInput) searchInput.addEventListener("input", updateProjectList);
  resetButtons.forEach(function (button) {
    button.addEventListener("click", resetFilters);
  });
  if (controls) controls.addEventListener("submit", function (event) { event.preventDefault(); });

  printButtons.forEach(function (button) {
    button.hidden = false;
    button.addEventListener("click", function () { window.print(); });
  });
})();
