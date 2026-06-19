document.addEventListener("DOMContentLoaded", () => {

    const chartCanvas =
        document.getElementById("severityChart");

    if (!chartCanvas) return;

    const critical =
        parseInt(
            document.getElementById("criticalCount")?.value || 0
        );

    const high =
        parseInt(
            document.getElementById("highCount")?.value || 0
        );

    const medium =
        parseInt(
            document.getElementById("mediumCount")?.value || 0
        );

    const low =
        parseInt(
            document.getElementById("lowCount")?.value || 0
        );

    new Chart(chartCanvas, {

        type: "doughnut",

        data: {

            labels: [
                "Critical",
                "High",
                "Medium",
                "Low"
            ],

            datasets: [{

                data: [
                    critical,
                    high,
                    medium,
                    low
                ],

                backgroundColor: [
                    "#dc2626",
                    "#f59e0b",
                    "#38bdf8",
                    "#22c55e"
                ],

                borderWidth: 1
            }]
        },

        options: {

            responsive: true,

            plugins: {

                legend: {

                    labels: {
                        color: "#ffffff"
                    }
                }

            }
        }
    });

});