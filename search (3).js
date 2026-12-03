// Search box and category filter.
// This only shows or hides cards. The business rules stay in the Python classes.

const searchBox = document.getElementById("search");
const chips = document.querySelectorAll(".chip");
const cards = document.querySelectorAll(".card");
const noResults = document.getElementById("no-results");

let activeCategory = "all";

function applyFilter() {
    const text = searchBox.value.trim().toLowerCase();
    let visibleCount = 0;

    cards.forEach(function (card) {
        const matchesText = card.dataset.name.includes(text);
        const matchesCategory =
            activeCategory === "all" || card.dataset.category === activeCategory;
        const show = matchesText && matchesCategory;

        card.hidden = !show;
        if (show) {
            visibleCount++;
        }
    });

    noResults.hidden = visibleCount !== 0;
}

// Runs every time the person types in the search box
searchBox.addEventListener("input", applyFilter);

// Runs every time a category button is clicked
chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
        activeCategory = chip.dataset.category;
        chips.forEach(function (other) {
            other.classList.remove("active");
        });
        chip.classList.add("active");
        applyFilter();
    });
});