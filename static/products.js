const categoryFilter = document.getElementById("categoryFilter");

const products = document.querySelectorAll(".product-card");

categoryFilter.addEventListener("change", function () {

    const selectedCategory = this.value.toLowerCase();

    products.forEach(function(product) {

        const category = product.dataset.category.toLowerCase();

        if (
            selectedCategory === "all" ||
            category === selectedCategory
        ) {
            product.style.display = "";
        } else {
            product.style.display = "none";
        }

    });

});


// Category change
categoryFilter.addEventListener("change", filterProducts);




