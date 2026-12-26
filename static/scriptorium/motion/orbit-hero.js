/* ==========================================================================
   SCRIPTORIUM — Orbit Cards Hero (port vanilla JS) & transition d'entrée
   Anneau 3D de fiches courbées + volet double couverture lors de l'entrée
   dans la Voie du livre ou la Voie des archives.
   ========================================================================== */
(function () {
  "use strict";

  function isReduced() {
    if (document.documentElement.getAttribute("data-motion") === "reduced") return true;
    if (document.documentElement.getAttribute("data-motion") === "normal") return false;
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  /* 1. Scaling adaptatif de la scène 1440×820 */
  function initOrbitStage() {
    const hero = document.querySelector("[data-orbit-hero]");
    const spin = document.querySelector("[data-orbit-spin]");
    if (!hero || !spin) return;

    const updateScale = (width) => {
      const s = Math.max(0.24, Math.min(1, width / 1440));
      hero.style.setProperty("--oh-s", String(s));
    };

    updateScale(hero.getBoundingClientRect().width || window.innerWidth);

    if (window.ResizeObserver) {
      const ro = new ResizeObserver((entries) => {
        if (entries[0]) updateScale(entries[0].contentRect.width);
      });
      ro.observe(hero);
    } else {
      window.addEventListener("resize", () => updateScale(hero.getBoundingClientRect().width));
    }

    /* Cartes courbées de l'anneau (thématisées Scriptorium) */
    const PANELS = [
      { phi: -20, arc: 31, y: -44, h: 74, wing: "livre", bg: "bg-livre", code: "L-01", title: "Marchés", sub: "Sélection & commande" },
      { phi: 20, arc: 32, y: 82, h: 72, wing: "archives", bg: "bg-arch", code: "A-04", title: "DUA", sub: "Cycle des 3 âges" },
      { phi: 60, arc: 31, y: -22, h: 74, wing: "livre", bg: "bg-brass", code: "L-16", title: "UNIMARC", sub: "Zones & ISBD" },
      { phi: 102, arc: 30, y: 68, h: 70, wing: "archives", bg: "bg-arch", code: "A-24", title: "ISAD(G)", sub: "Description & EAD" },
      { phi: 145, arc: 30, y: -32, h: 72, wing: "livre", bg: "bg-livre", code: "L-10", title: "Dewey", sub: "Classification 000–900" },
      { phi: -168, arc: 31, y: 74, h: 72, wing: "archives", bg: "bg-valid", code: "A-07", title: "Récolement", sub: "Contrôle des cotes" },
      { phi: -124, arc: 31, y: -28, h: 74, wing: "livre", bg: "bg-livre", code: "L-21", title: "RAMEAU", sub: "Indexation matière" },
      { phi: -82, arc: 31, y: 76, h: 72, wing: "archives", bg: "bg-brass", code: "A-31", title: "OAIS / SAE", sub: "SIP · AIP · DIP" },
      { phi: -48, arc: 28, y: 42, h: 68, wing: "livre", bg: "bg-valid", code: "L-08", title: "Désherbage", sub: "Critères MUSTIE" },
    ];

    const R = 365;
    const MAXSTEP = 3.8;
    const SPEED = 360 / 48; // 1 tour complet en 48 s (sobre, continu)

    spin.innerHTML = "";
    const oldPath = spin.parentNode?.querySelector(".oh-path");
    if (oldPath) oldPath.remove();

    const path = document.createElement("div");
    path.className = "oh-path";
    path.style.cssText =
      `width:${2 * (R + 4)}px;height:${2 * (R + 4)}px;` +
      `left:${-(R + 4)}px;top:${-(R + 4)}px;` +
      `transform:translateY(-36px) rotateX(90deg)`;
    spin.parentNode.insertBefore(path, spin);

    const panels = PANELS.map((p) => {
      const n = Math.ceil(p.arc / MAXSTEP);
      const d = p.arc / n;
      const rad = Math.PI / 180;
      const W = R * p.arc * rad;
      const slice = W / n;
      const chord = 2 * R * Math.sin((d * rad) / 2) + 1.1;

      const el = document.createElement("div");
      el.className = "oh-pnl";
      let html = "";
      for (let i = 0; i < n; i++) {
        const a = p.phi - p.arc / 2 + d * (i + 0.5);
        const tz = (R * Math.cos((d * rad) / 2)).toFixed(2);
        const leftOffset = (-(i * slice) - (chord - slice) / 2).toFixed(2);
        html +=
          `<div class="oh-st" style="width:${chord.toFixed(2)}px;height:${p.h}px;` +
          `left:${(-chord / 2).toFixed(2)}px;top:${p.y - p.h / 2}px;` +
          `transform:rotateY(${a.toFixed(3)}deg) translateZ(${tz}px)">` +
          `<div style="position:absolute;top:0;left:${leftOffset}px">` +
          `<div class="oh-pn is-${p.wing}" style="width:${W.toFixed(1)}px;height:${p.h}px">` +
          `<div class="ct">` +
          `<i class="${p.bg}">${p.code}</i>` +
          `<b style="top:${p.h / 2 - 19}px">${p.title}</b>` +
          `<small style="top:${p.h / 2 + 4}px">${p.sub}</small>` +
          `</div></div></div></div>`;
      }
      el.innerHTML = html;
      spin.appendChild(el);
      return { el, phi: p.phi, back: null };
    });

    const place = (angleDeg) => {
      spin.style.transform = `rotateY(${angleDeg.toFixed(2)}deg)`;
      panels.forEach((p) => {
        const isBack = Math.cos(((p.phi + angleDeg) * Math.PI) / 180) < 0.05;
        if (isBack !== p.back) {
          p.back = isBack;
          p.el.classList.toggle("oh-bk", isBack);
        }
      });
    };

    place(0);
    if (isReduced()) return;

    let paused = false;
    let angle = 0;
    let last = performance.now();

    hero.addEventListener("pointerenter", () => {
      paused = true;
    });
    hero.addEventListener("pointerleave", () => {
      paused = false;
      last = performance.now();
    });

    const tick = (now) => {
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      if (!paused && !isReduced()) {
        angle += dt * SPEED;
        place(angle);
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /* 2. Animation d'entrée quand on choisit une voie / un livre */
  function initWingTransition() {
    let curtain = document.getElementById("wing-curtain");
    if (!curtain) {
      curtain = document.createElement("div");
      curtain.id = "wing-curtain";
      curtain.className = "wing-curtain";
      curtain.setAttribute("aria-hidden", "true");
      curtain.innerHTML =
        `<div class="wing-curtain__half wing-curtain__half--left"></div>` +
        `<div class="wing-curtain__half wing-curtain__half--right"></div>` +
        `<div class="wing-curtain__label">` +
        `<span class="wing-curtain__cote" data-curtain-cote></span>` +
        `<p class="wing-curtain__title" data-curtain-title></p>` +
        `</div>`;
      document.body.appendChild(curtain);
    }

    const coteEl = curtain.querySelector("[data-curtain-cote]");
    const titleEl = curtain.querySelector("[data-curtain-title]");

    document.addEventListener("click", (e) => {
      const link = e.target.closest("a[data-enter-wing]");
      if (!link) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;

      const href = link.getAttribute("href");
      if (!href || isReduced()) return;

      e.preventDefault();
      const wing = link.dataset.enterWing;
      const isArchives = wing === "circuit-des-archives" || wing === "archives";
      curtain.classList.remove("wing-curtain--livre", "wing-curtain--archives", "is-closing");
      curtain.classList.add(isArchives ? "wing-curtain--archives" : "wing-curtain--livre");

      if (coteEl) {
        coteEl.textContent =
          link.dataset.enterCote || (isArchives ? "Section Archives · A-001 à A-100" : "Section Bibliothèque · L-001 à L-100");
      }
      if (titleEl) {
        titleEl.textContent =
          link.dataset.enterTitle || (isArchives ? "Voie des archives" : "Voie du livre");
      }

      void curtain.offsetWidth;
      curtain.classList.add("is-closing");
      window.setTimeout(() => {
        window.location.href = href;
      }, 310);
    });

    // Nettoyage si l'utilisateur revient avec le bouton Précédent (bfcache)
    window.addEventListener("pageshow", () => {
      curtain.classList.remove("is-closing");
    });
  }

  function init() {
    initOrbitStage();
    initWingTransition();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
