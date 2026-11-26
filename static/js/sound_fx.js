/**
 * Phoenix Softech - Synthesized Glassmorphism Sound Effects Engine (Web Audio API)
 * Zero external audio assets required; respects browser autoplay & user mute preference.
 */
(function () {
    const STORAGE_KEY = "phoenix_sound_enabled";
    let audioCtx = null;

    function getAudioContext() {
        if (!audioCtx) {
            const Ctx = window.AudioContext || window.webkitAudioContext;
            if (Ctx) {
                audioCtx = new Ctx();
            }
        }
        if (audioCtx && audioCtx.state === "suspended") {
            audioCtx.resume().catch(() => {});
        }
        return audioCtx;
    }

    function isEnabled() {
        try {
            const val = localStorage.getItem(STORAGE_KEY);
            return val === null ? true : val === "true";
        } catch (e) {
            return true;
        }
    }

    function setEnabled(flag) {
        try {
            localStorage.setItem(STORAGE_KEY, flag ? "true" : "false");
        } catch (e) {}
        syncToggleIcon();
    }

    function syncToggleIcon() {
        const icon = document.getElementById("soundIcon");
        const btn = document.getElementById("soundToggleBtn");
        const enabled = isEnabled();
        if (icon) {
            icon.className = enabled ? "bi bi-volume-up-fill fs-5" : "bi bi-volume-mute-fill fs-5 text-muted";
        }
        if (btn) {
            btn.title = enabled ? "Sound Effects: On (Click to Mute)" : "Sound Effects: Muted (Click to Unmute)";
            btn.setAttribute("aria-pressed", enabled ? "true" : "false");
        }
    }

    function playTone(freqStart, freqEnd, durationSec, type = "sine", peakGain = 0.055, delaySec = 0) {
        if (!isEnabled()) return;
        const ctx = getAudioContext();
        if (!ctx) return;

        try {
            const now = ctx.currentTime + delaySec;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = type;
            osc.frequency.setValueAtTime(freqStart, now);
            if (freqEnd !== freqStart) {
                osc.frequency.exponentialRampToValueAtTime(Math.max(20, freqEnd), now + durationSec);
            }

            gain.gain.setValueAtTime(0.0001, now);
            gain.gain.linearRampToValueAtTime(peakGain, now + 0.01);
            gain.gain.exponentialRampToValueAtTime(0.0001, now + durationSec);

            osc.connect(gain);
            gain.connect(ctx.destination);

            osc.start(now);
            osc.stop(now + durationSec + 0.02);
        } catch (e) {}
    }

    const PhoenixSound = {
        isEnabled,
        setEnabled,
        toggle() {
            const next = !isEnabled();
            setEnabled(next);
            if (next) {
                this.playClick();
            }
            return next;
        },
        playClick() {
            playTone(680, 390, 0.04, "sine", 0.045);
        },
        playSuccess() {
            playTone(523.25, 523.25, 0.10, "sine", 0.05, 0.0);
            playTone(659.25, 659.25, 0.16, "sine", 0.055, 0.08);
        },
        playError() {
            playTone(290, 240, 0.11, "triangle", 0.05, 0.0);
            playTone(230, 185, 0.15, "triangle", 0.045, 0.10);
        },
        playNotification() {
            playTone(880, 880, 0.14, "sine", 0.05, 0.0);
            playTone(1318.5, 1318.5, 0.24, "sine", 0.05, 0.09);
        },
        playMessageSent() {
            playTone(440, 640, 0.055, "sine", 0.04);
        },
        playMessageReceived() {
            playTone(587.33, 587.33, 0.09, "sine", 0.045, 0.0);
            playTone(880, 880, 0.15, "sine", 0.045, 0.07);
        },
        playModalOpen() {
            playTone(460, 620, 0.06, "sine", 0.035);
        }
    };

    window.PhoenixSound = PhoenixSound;

    document.addEventListener("DOMContentLoaded", () => {
        syncToggleIcon();

        const toggleBtn = document.getElementById("soundToggleBtn");
        if (toggleBtn) {
            toggleBtn.addEventListener("click", (e) => {
                e.stopPropagation();
                PhoenixSound.toggle();
            });
        }

        // Global UI button / nav click sound (delegated)
        document.addEventListener("click", (e) => {
            const target = e.target.closest("button, .btn, .nav-link, .dropdown-item, .quick-action-card, .quick-btn");
            if (!target) return;
            if (target.id === "soundToggleBtn" || target.disabled || target.classList.contains("disabled")) return;
            PhoenixSound.playClick();
        });

        // Subtle chime when Bootstrap modals open
        document.addEventListener("show.bs.modal", () => {
            PhoenixSound.playModalOpen();
        });
    });
})();
