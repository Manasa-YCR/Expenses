(function () {
  const toggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      sidebar.classList.toggle("open");
    });
    document.addEventListener("click", function (event) {
      if (window.innerWidth <= 760 && !sidebar.contains(event.target) && !toggle.contains(event.target)) {
        sidebar.classList.remove("open");
      }
    });
  }
  document.querySelectorAll("input, select, textarea").forEach(function (field) {
    if (!field.classList.contains("form-control") && !field.classList.contains("form-select")) {
      field.classList.add(field.tagName === "SELECT" ? "form-select" : "form-control");
    }
  });
  const reportPeriod = document.querySelector("select[name='period']");
  if (reportPeriod) {
    reportPeriod.addEventListener("change", function () {
      const form = reportPeriod.form;
      form.querySelectorAll("input[type='date']").forEach(function (field) { field.value = ""; });
      form.submit();
    });
  }
})();
