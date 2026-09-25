/**
 * Phoenix Softech HelpDesk - Global UI/UX Micro-Interactions
 * Flash auto-dismiss, active navbar highlighting, tooltips
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Auto-dismiss flash alert banners after 6 seconds with smooth fade
    const alerts = document.querySelectorAll(".flash-wrapper .alert");
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.classList.contains("show")) {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bsAlert) bsAlert.close();
            }
        }, 6000);
    });

    // 2. Active Navbar Item Detection based on window.location.pathname
    const currentPath = window.location.pathname;
    document.querySelectorAll(".navbar-nav .nav-link").forEach(link => {
        const linkPath = link.getAttribute("href");
        if (linkPath && linkPath !== "#" && linkPath !== "/" && currentPath.startsWith(linkPath)) {
            link.classList.add("active");
        } else if (currentPath === "/" && linkPath === "/") {
            link.classList.add("active");
        }
    });

    // 3. Initialize Bootstrap Tooltips if any exist
    if (typeof bootstrap !== "undefined" && bootstrap.Tooltip) {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(el => new bootstrap.Tooltip(el));
    }
});
