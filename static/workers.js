const filter = document.getElementById("categoryFilter");
const cards = document.querySelectorAll(".worker-card");

filter.addEventListener("change", function(){

    const value = this.value;

    cards.forEach(card => {

        if(value === "all"){
            card.style.display = "block";
        }
        else if(card.classList.contains(value)){
            card.style.display = "block";
        }
        else{
            card.style.display = "none";
        }

    });

});