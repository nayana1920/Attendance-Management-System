// Confirm before deleting a student
document.querySelectorAll(".confirm-delete").forEach(function (form) {
    form.addEventListener("submit", function (e) {
        if (!confirm("Delete this student and their attendance records?")) {
            e.preventDefault();
        }
    });
});

// "Mark all present" button
var markAll = document.getElementById("mark-all-present");
if (markAll) {
    markAll.addEventListener("click", function () {
        document.querySelectorAll('input[type="radio"][value="Present"]').forEach(function (r) {
            r.checked = true;
        });
    });
}

// Filter table rows by name
var search = document.getElementById("search");
if (search) {
    search.addEventListener("input", function () {
        var q = search.value.toLowerCase();
        document.querySelectorAll("#data-table tbody tr").forEach(function (row) {
            var name = row.querySelector(".name");
            if (name) {
                row.style.display = name.textContent.toLowerCase().includes(q) ? "" : "none";
            }
        });
    });
}