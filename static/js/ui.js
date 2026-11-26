/**
 * Phoenix Softech HelpDesk - Global UI/UX Micro-Interactions
 * Flash auto-dismiss, active navbar highlighting, tooltips, interactive ripples, and toasts
 */

document.addEventListener("DOMContentLoaded", () => {
    // 0. Ensure Bootstrap modals sit directly under <body> so backdrop-filter parents never trap them
    document.querySelectorAll(".modal").forEach(modalEl => {
        if (modalEl.parentElement !== document.body) {
            document.body.appendChild(modalEl);
        }
    });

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
        if (window.PhoenixSound) {
            if (type === "success") window.PhoenixSound.playSuccess();
            else if (type === "danger" || type === "warning") window.PhoenixSound.playError();
            else window.PhoenixSound.playNotification();
        }
        toastEl.addEventListener("hidden.bs.toast", () => {
            toastEl.remove();
        });
    };

    // ------------------------------------------------------------
    // 6. DUAL THEME ENGINE (LIGHT & DARK MODE TOGGLE & SYNC)
    // ------------------------------------------------------------
    const themeToggleBtn = document.getElementById("themeToggleBtn");
    const themeIcon = document.getElementById("themeIcon");

    function applyTheme(theme, showNotification = false) {
        document.documentElement.setAttribute("data-theme", theme);
        if (document.body) {
            document.body.setAttribute("data-theme", theme);
        }
        document.documentElement.classList.remove("theme-light", "theme-dark");
        document.documentElement.classList.add(theme === "dark" ? "theme-dark" : "theme-light");

        if (themeIcon) {
            if (theme === "dark") {
                themeIcon.className = "bi bi-sun-fill fs-5 text-warning";
                if (themeToggleBtn) {
                    themeToggleBtn.setAttribute("title", "Switch to Light Mode");
                    themeToggleBtn.setAttribute("aria-label", "Switch to Light Mode");
                }
            } else {
                themeIcon.className = "bi bi-moon-stars-fill fs-5 text-primary";
                if (themeToggleBtn) {
                    themeToggleBtn.setAttribute("title", "Switch to Dark Mode");
                    themeToggleBtn.setAttribute("aria-label", "Switch to Dark Mode");
                }
            }
        }

        if (showNotification && window.showEnterpriseToast) {
            window.showEnterpriseToast(
                theme === "dark" ? "Dark Mode activated 🌙" : "Light Mode activated ☀️",
                "info"
            );
        }

        // Dispatch custom event for charts or dynamic components
        window.dispatchEvent(new CustomEvent("themeChanged", { detail: { theme: theme } }));
    }

    // Sync UI with current theme on page load
    const currentTheme = document.documentElement.getAttribute("data-theme") || 
                         localStorage.getItem("phoenix_theme") || 
                         (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    applyTheme(currentTheme, false);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", (e) => {
            e.preventDefault();
            const activeTheme = document.documentElement.getAttribute("data-theme") || "light";
            const newTheme = activeTheme === "dark" ? "light" : "dark";
            try {
                localStorage.setItem("phoenix_theme", newTheme);
            } catch(e) {}
            applyTheme(newTheme, true);
        });
    }

    // Listen for OS system theme change if no explicit user preference stored
    if (window.matchMedia) {
        window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", (e) => {
            if (!localStorage.getItem("phoenix_theme")) {
                applyTheme(e.matches ? "dark" : "light", false);
            }
        });
    }

    // ------------------------------------------------------------
    // 7. SLIM TOP NAVIGATION PROGRESS BAR
    // ------------------------------------------------------------
    const navProgress = document.getElementById("resolvixNavProgress");
    if (navProgress) {
        document.querySelectorAll("a[href]").forEach(link => {
            link.addEventListener("click", (e) => {
                const href = link.getAttribute("href");
                if (!href || href.startsWith("#") || href.startsWith("javascript:") || link.target === "_blank" || link.hasAttribute("download") || e.ctrlKey || e.metaKey) {
                    return;
                }
                navProgress.style.opacity = "1";
                navProgress.style.width = "68%";
            });
        });
        document.querySelectorAll("form").forEach(form => {
            form.addEventListener("submit", () => {
                navProgress.style.opacity = "1";
                navProgress.style.width = "75%";
            });
        });
    }

    // ------------------------------------------------------------
    // 8. SCROLL-REVEAL & ANIMATED COUNTERS
    // ------------------------------------------------------------
    const revealEls = document.querySelectorAll(".reveal-on-scroll");
    if (revealEls.length > 0 && "IntersectionObserver" in window) {
        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    revealObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12 });
        revealEls.forEach(el => revealObserver.observe(el));
    } else {
        revealEls.forEach(el => el.classList.add("is-visible"));
    }

    document.querySelectorAll("[data-countup]").forEach(el => {
        const target = parseInt(el.getAttribute("data-countup"), 10);
        if (isNaN(target) || target <= 0) return;
        const suffix = el.getAttribute("data-suffix") || "";
        const duration = 850;
        const startTime = performance.now();
        function step(now) {
            const progress = Math.min((now - startTime) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.round(eased * target);
            el.textContent = current.toLocaleString() + suffix;
            if (progress < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    });

    // ------------------------------------------------------------
    // 9. DASHBOARD LIVE QUICK-SEARCH FILTER
    // ------------------------------------------------------------
    document.querySelectorAll("[data-filter-target]").forEach(input => {
        input.addEventListener("input", () => {
            const query = input.value.trim().toLowerCase();
            const selector = input.getAttribute("data-filter-target");
            document.querySelectorAll(selector).forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? "" : "none";
            });
        });
    });
});
