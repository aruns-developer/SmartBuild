const filter = document.getElementById("categoryFilter");
const cards = document.querySelectorAll(".worker-card");

if (filter) {
    filter.addEventListener("change", function () {

        const selected = this.value.toLowerCase().trim();

        cards.forEach(card => {

            const category = card.dataset.category.toLowerCase().trim();

            console.log("Worker Category:", category);
            console.log("Selected Category:", selected);

            if (selected === "all" || category === selected) {
                card.style.display = "";
            } else {
                card.style.display = "none";
            }

        });
    });
}