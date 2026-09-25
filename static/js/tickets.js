/**
 * Phoenix Softech HelpDesk - Ticket Filtering & Table Interactions
 * Fast debounced search across ticket numbers, subjects, queues, and employee names
 */

document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("tableSearchInput");
    if (!searchInput) return;

    let debounceTimer = null;

    searchInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const query = searchInput.value.toLowerCase().trim();

            // Filter Desktop Table Rows
            const tableRows = document.querySelectorAll(".table-searchable tbody tr");
            tableRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? "" : "none";
            });

            // Filter Mobile Cards if present
            const mobileCards = document.querySelectorAll(".mobile-ticket-card");
            mobileCards.forEach(card => {
                const text = card.textContent.toLowerCase();
                card.style.display = text.includes(query) ? "" : "none";
            });
        }, 160);
    });
});
