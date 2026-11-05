/**
 * Phoenix Softech HelpDesk - Global UI/UX Micro-Interactions
 * Flash auto-dismiss, active navbar highlighting, tooltips, interactive ripples, and toasts
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Auto-dismiss flash alert banners after 5 seconds with smooth fade
    const alerts = document.querySelectorAll(".flash-wrapper .alert");
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.classList.contains("show")) {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bsAlert) bsAlert.close();
            }
        }, 5000);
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

    // 4. Subtle Button Click Ripple / Elevation Micro-Interaction
    document.querySelectorAll(".btn-primary, .btn-success, .btn-warning").forEach(btn => {
        btn.addEventListener("mousedown", () => {
            btn.style.transform = "scale(0.98)";
        });
        btn.addEventListener("mouseup", () => {
            btn.style.transform = "";
        });
        btn.addEventListener("mouseleave", () => {
            btn.style.transform = "";
        });
    });

    // 5. Global Toast Notification System
    window.showEnterpriseToast = function(message, type = "info") {
        let toastContainer = document.getElementById("enterpriseToastContainer");
        if (!toastContainer) {
            toastContainer = document.createElement("div");
            toastContainer.id = "enterpriseToastContainer";
            toastContainer.className = "toast-container position-fixed bottom-0 end-0 p-3";
            toastContainer.style.zIndex = "1090";
            document.body.appendChild(toastContainer);
        }

        const iconMap = {
            success: "check-circle-fill text-success",
            danger: "exclamation-triangle-fill text-danger",
            warning: "exclamation-circle-fill text-warning",
            info: "info-circle-fill text-info"
        };
        const iconClass = iconMap[type] || iconMap.info;

        const toastEl = document.createElement("div");
        toastEl.className = "toast align-items-center border-0 shadow-lg";
        toastEl.setAttribute("role", "alert");
        toastEl.setAttribute("aria-live", "assertive");
        toastEl.setAttribute("aria-atomic", "true");
        toastEl.style.borderRadius = "12px";
        toastEl.innerHTML = `
            <div class="d-flex p-2 bg-white rounded-3 border">
                <div class="toast-body d-flex align-items-center gap-2 text-dark font-medium small flex-grow-1">
                    <i class="bi bi-${iconClass} fs-5"></i>
                    <span>${message}</span>
                </div>
                <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        `;
        toastContainer.appendChild(toastEl);
        const bsToast = new bootstrap.Toast(toastEl, { delay: 4000 });
        bsToast.show();
        toastEl.addEventListener("hidden.bs.toast", () => {
            toastEl.remove();
        });
    };
});
