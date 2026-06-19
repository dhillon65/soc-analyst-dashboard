document.addEventListener("DOMContentLoaded", () => {

    const alertsTable =
        document.getElementById("alertsTable");

    if (!alertsTable) return;

    async function fetchAlert() {

        try {

            const response =
                await fetch("/api/live_alert");

            const alert =
                await response.json();

            const row =
                document.createElement("tr");

            let badgeColor = "bg-success";

            if (alert.severity === "Critical")
                badgeColor = "bg-danger";

            else if (alert.severity === "High")
                badgeColor = "bg-warning text-dark";

            else if (alert.severity === "Medium")
                badgeColor = "bg-info";

            row.innerHTML = `

                <td>${alert.alert_id}</td>

                <td>${alert.source_ip}</td>

                <td>${alert.event_type}</td>

                <td>
                    <span class="badge ${badgeColor}">
                        ${alert.severity}
                    </span>
                </td>

                <td>${alert.status}</td>

            `;

            alertsTable.prepend(row);

        }

        catch(error) {

            console.error(
                "Live alert error:",
                error
            );

        }

    }

    setInterval(
        fetchAlert,
        10000
    );

});