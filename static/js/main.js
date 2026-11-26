/**
 * AI Enterprise HelpDesk - Global Client-Side Interactions & Performance Optimization
 */

document.addEventListener("DOMContentLoaded", () => {
    // ------------------------------------------------------------
    // 0. WEBP CAPABILITY DETECTION FOR BACKGROUND FALLBACKS
    // ------------------------------------------------------------
    const webpTest = new Image();
    webpTest.onload = () => {
        if (webpTest.width <= 0 || webpTest.height <= 0) {
            document.documentElement.classList.add("no-webp");
        }
    };
    webpTest.onerror = () => {
        document.documentElement.classList.add("no-webp");
    };
    webpTest.src = "data:image/webp;base64,UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==";

    // ------------------------------------------------------------
    // 1. AUTOMATIC CSRF HEADER INJECTION FOR ALL FETCH REQUESTS
    // ------------------------------------------------------------
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

    const originalFetch = window.fetch;
    window.fetch = function(url, options = {}) {
        options = options || {};
        const method = (options.method || "GET").toUpperCase();
        if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
            options.headers = options.headers || {};
            if (options.headers instanceof Headers) {
                if (!options.headers.has("X-CSRFToken")) {
                    options.headers.append("X-CSRFToken", csrfToken);
                }
            } else if (Array.isArray(options.headers)) {
                if (!options.headers.some(h => h[0].toLowerCase() === "x-csrftoken")) {
                    options.headers.push(["X-CSRFToken", csrfToken]);
                }
            } else {
                if (!options.headers["X-CSRFToken"]) {
                    options.headers["X-CSRFToken"] = csrfToken;
                }
            }
        }
        return originalFetch(url, options);
    };

    // ------------------------------------------------------------
    // 2. CLICKABLE TABLE ROW REDIRECTION
    // ------------------------------------------------------------
    document.querySelectorAll(".click-row[data-href]").forEach(row => {
        row.style.cursor = "pointer";
        row.addEventListener("click", (e) => {
            if (e.target.closest("button") || e.target.closest("a") || e.target.closest("input") || e.target.closest(".copy-badge")) {
                return;
            }
            window.location.href = row.dataset.href;
        });
    });

    // ------------------------------------------------------------
    // 3. PASSWORD VISIBILITY TOGGLE
    // ------------------------------------------------------------
    document.querySelectorAll(".password-toggle-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const input = document.getElementById(targetId);
            if (input) {
                const icon = btn.querySelector("i");
                if (input.type === "password") {
                    input.type = "text";
                    if (icon) {
                        icon.classList.remove("bi-eye");
                        icon.classList.add("bi-eye-slash");
                    }
                } else {
                    input.type = "password";
                    if (icon) {
                        icon.classList.remove("bi-eye-slash");
                        icon.classList.add("bi-eye");
                    }
                }
            }
        });
    });

    // ------------------------------------------------------------
    // 4. DEBOUNCED TABLE FILTER / SEARCH (Performance Optimized)
    // ------------------------------------------------------------
    const tableSearchInput = document.getElementById("tableSearchInput");
    if (tableSearchInput) {
        let debounceTimer = null;
        tableSearchInput.addEventListener("input", () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                const query = tableSearchInput.value.toLowerCase().trim();
                const targetTable = document.querySelector(".table-searchable tbody");
                if (targetTable) {
                    const rows = targetTable.querySelectorAll("tr");
                    rows.forEach(row => {
                        const text = row.textContent.toLowerCase();
                        row.style.display = text.includes(query) ? "" : "none";
                    });
                }
            }, 180); // 180ms debounce for smooth responsiveness
        });
    }

    // ------------------------------------------------------------
    // 5. 1-CLICK COPY TO CLIPBOARD FOR TICKET NUMBERS
    // ------------------------------------------------------------
    document.querySelectorAll(".copy-badge, [data-copy]").forEach(el => {
        el.style.cursor = "pointer";
        el.title = "Click to copy";
        el.addEventListener("click", async (e) => {
            e.stopPropagation();
            const textToCopy = el.getAttribute("data-copy") || el.textContent.trim();
            try {
                await navigator.clipboard.writeText(textToCopy);
                if (window.PhoenixSound) window.PhoenixSound.playSuccess();
                const originalText = el.innerHTML;
                el.innerHTML = `<i class="bi bi-check2 text-success me-1"></i>Copied!`;
                setTimeout(() => {
                    el.innerHTML = originalText;
                }, 1800);
            } catch (err) {
                console.warn("Clipboard copy failed:", err);
            }
        });
    });

    // ------------------------------------------------------------
    // 6. BATTERY & NETWORK OPTIMIZED NOTIFICATION POLLING
    // ------------------------------------------------------------
    const badge = document.getElementById("unreadBadge");
    if (badge) {
        let pollTimer = null;
        let lastUnreadCount = null;

        async function checkUnreadNotifications() {
            // Avoid network calls if user has switched tabs
            if (document.hidden) return;

            try {
                const res = await fetch("/notifications/unread-count");
                if (res.ok) {
                    const data = await res.json();
                    const count = Number(data.unread_count || 0);
                    if (lastUnreadCount !== null && count > lastUnreadCount && window.PhoenixSound) {
                        window.PhoenixSound.playNotification();
                    }
                    lastUnreadCount = count;
                    if (count > 0) {
                        badge.textContent = count > 99 ? "99+" : count;
                        badge.style.display = "inline-block";
                    } else {
                        badge.style.display = "none";
                    }
                }
            } catch (err) {
                // Silently ignore transient network drops
            }
        }

        // Start polling every 30 seconds
        pollTimer = setInterval(checkUnreadNotifications, 30000);
        checkUnreadNotifications();

        // Immediately check when tab becomes active again
        document.addEventListener("visibilitychange", () => {
            if (!document.hidden) {
                checkUnreadNotifications();
            }
        });
    }

    // ------------------------------------------------------------
    // 7. FORM SUBMIT PREVENT DOUBLE-CLICK SPINNER
    // ------------------------------------------------------------
    document.querySelectorAll("form:not(#chatForm)").forEach(form => {
        form.addEventListener("submit", () => {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                submitBtn.dataset.originalHtml = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span> Processing...`;
                // Auto-restore after 8s in case of validation interruption
                setTimeout(() => {
                    if (submitBtn.disabled) {
                        submitBtn.disabled = false;
                        if (submitBtn.dataset.originalHtml) {
                            submitBtn.innerHTML = submitBtn.dataset.originalHtml;
                        }
                    }
                }, 8000);
            }
        });
    });

    // ------------------------------------------------------------
    // 8. INTERACTIVE PASSWORD COMPLEXITY & MATCH CHECKLIST
    // ------------------------------------------------------------
    const passwordInput = document.getElementById("password");
    const confirmInput = document.getElementById("confirm_password");
    const checklist = document.getElementById("passwordChecklist");

    if (passwordInput && checklist) {
        const ruleLength = document.getElementById("ruleLength");
        const ruleCase = document.getElementById("ruleCase");
        const ruleNumber = document.getElementById("ruleNumber");
        const ruleSpecial = document.getElementById("ruleSpecial");

        const updateRule = (el, valid, text) => {
            if (!el) return;
            if (valid) {
                el.innerHTML = `<i class="bi bi-check-circle-fill text-success me-1"></i> <span class="text-success fw-medium">${text}</span>`;
            } else {
                el.innerHTML = `<i class="bi bi-x-circle text-danger me-1"></i> <span class="text-muted">${text}</span>`;
            }
        };

        const validate = () => {
            const val = passwordInput.value;
            const hasLength = val.length >= 8;
            const hasCase = /[A-Z]/.test(val) && /[a-z]/.test(val);
            const hasNumber = /[0-9]/.test(val);
            const hasSpecial = /[@$!%*?&#^_\-+=\[\]{}|:;\"'<>,.~`]/.test(val);

            updateRule(ruleLength, hasLength, "Minimum 8 characters");
            updateRule(ruleCase, hasCase, "Uppercase & Lowercase");
            updateRule(ruleNumber, hasNumber, "At least 1 number (0-9)");
            updateRule(ruleSpecial, hasSpecial, "Special symbol (!@#$%^&*)");

            if (confirmInput && confirmInput.value) {
                if (confirmInput.value === val) {
                    confirmInput.classList.remove("is-invalid");
                    confirmInput.classList.add("is-valid");
                } else {
                    confirmInput.classList.remove("is-valid");
                    confirmInput.classList.add("is-invalid");
                }
            }
        };

        passwordInput.addEventListener("input", validate);
        if (confirmInput) {
            confirmInput.addEventListener("input", validate);
        }
    }
});
