// ================= CATEGORY FILTER =================

const categoryFilter = document.getElementById("categoryFilter");
const searchInput = document.getElementById("searchInput");
const products = document.querySelectorAll(".product-card");


function filterProducts() {

    const selectedCategory = categoryFilter.value.toLowerCase();
    const searchText = searchInput.value.toLowerCase().trim();

    products.forEach(function(product) {

        const category = product.dataset.category;

        const productText = product.innerText.toLowerCase();

        const categoryMatch =
            selectedCategory === "all" ||
            category === selectedCategory;

        const searchMatch =
            productText.includes(searchText);

        if (categoryMatch && searchMatch) {

            product.style.display = "block";

        } else {

            product.style.display = "none";

        }

    });
}


// Category change
categoryFilter.addEventListener("change", filterProducts);


// Search typing
searchInput.addEventListener("input", filterProducts);



