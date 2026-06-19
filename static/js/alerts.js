document.addEventListener("DOMContentLoaded", () => {

    const searchInput =
        document.getElementById("alertSearch");

    if (!searchInput) return;

    searchInput.addEventListener(
        "keyup",
        function() {

            let filter =
                this.value.toLowerCase();

            let rows =
                document.querySelectorAll(
                    "#alertsTable tr"
                );

            rows.forEach(row => {

                let text =
                    row.textContent.toLowerCase();

                if (
                    text.includes(filter)
                ) {
                    row.style.display = "";
                }
                else {
                    row.style.display = "none";
                }

            });

        }
    );

});