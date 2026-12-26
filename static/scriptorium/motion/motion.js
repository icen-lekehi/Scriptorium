/* ==========================================================================
   SCRIPTORIUM — Contrôleur de motion design (vanilla JS, zéro dépendance)
   Respecte prefers-reduced-motion et data-motion="reduced".
   Ne bloque jamais un clic utile.
   ========================================================================== */
(function () {
  "use strict";

  function isReducedMotion() {
    if (document.documentElement.getAttribute("data-motion") === "reduced") {
      return true;
    }
    if (document.documentElement.getAttribute("data-motion") === "normal") {
      return false;
    }
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  /* 1. Tampon d'archivage */
  function triggerStamp(el) {
    if (!el) return;
    el.classList.remove("is-stamping");
    if (isReducedMotion()) return;
    void el.offsetWidth;
    el.classList.add("is-stamping");
  }

  /* 8. Encre qui sèche */
  function animateInkDry(scope) {
    const root = scope || document;
    const tags = root.querySelectorAll(".sc-ink-tag");
    tags.forEach((tag, idx) => {
      tag.style.setProperty("--ink-i", String(Math.min(idx, 10)));
      tag.classList.remove("is-drying");
      if (isReducedMotion()) return;
      void tag.offsetWidth;
      tag.classList.add("is-drying");
    });
  }

  /* 6. Étagère qui se remplit */
  function animateShelfFill(scope) {
    const root = scope || document;
    root.querySelectorAll(".shelf-rail").forEach((rail) => {
      const spines = rail.querySelectorAll(".shelf-spine");
      spines.forEach((spine, idx) => {
        spine.style.setProperty("--spine-i", String(Math.min(idx, 20)));
      });
      rail.classList.remove("is-filling");
      if (isReducedMotion()) return;
      void rail.offsetWidth;
      rail.classList.add("is-filling");
    });
  }

  /* 4. Trieuse de fiches bristol */
  function runCardSorter(container) {
    if (!container) return;
    const items = Array.from(container.querySelectorAll(".sc-sorter-item")).filter(
      (el) => !el.hidden
    );
    items.forEach((el, idx) => {
      const angle = idx % 2 === 0 ? "-0.8deg" : "0.75deg";
      el.style.setProperty("--fan-angle", angle);
      el.style.setProperty("--stagger", String(Math.min(idx, 16)));
      el.classList.remove("is-sorting");
      if (isReducedMotion()) return;
      void el.offsetWidth;
      el.classList.add("is-sorting");
    });
  }

  /* 5. Bascule « Mode rayon / Mode table » (transition FLIP) */
  function flipLayout(container, nextView) {
    if (!container) return;
    const currentView = container.getAttribute("data-view");
    if (currentView === nextView) return;

    const items = Array.from(container.querySelectorAll(".sc-flip-item")).filter(
      (el) => !el.hidden && el.offsetParent !== null
    );

    if (isReducedMotion() || items.length === 0 || items.length > 100) {
      container.setAttribute("data-view", nextView);
      return;
    }

    // FIRST
    const firstRects = new Map();
    items.forEach((el) => {
      firstRects.set(el, el.getBoundingClientRect());
    });

    // LAST
    container.setAttribute("data-view", nextView);
    const lastRects = new Map();
    items.forEach((el) => {
      lastRects.set(el, el.getBoundingClientRect());
    });

    // INVERT
    items.forEach((el) => {
      const first = firstRects.get(el);
      const last = lastRects.get(el);
      if (!first || !last) return;
      const dx = first.left - last.left;
      const dy = first.top - last.top;
      const sx = last.width ? first.width / last.width : 1;
      const sy = last.height ? first.height / last.height : 1;
      if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5 && Math.abs(sx - 1) < 0.01 && Math.abs(sy - 1) < 0.01) {
        return;
      }
      el.style.transition = "none";
      el.style.transformOrigin = "top left";
      el.style.transform = `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})`;
    });

    // PLAY
    requestAnimationFrame(() => {
      items.forEach((el) => {
        el.style.transition = "transform 260ms cubic-bezier(0.22, 1, 0.36, 1)";
        el.style.transform = "";
      });
      window.setTimeout(() => {
        items.forEach((el) => {
          el.style.transition = "";
          el.style.transformOrigin = "";
        });
      }, 280);
    });
  }

  /* 7. État vide vivant (poussière légère) */
  function initEmptyAlive(scope) {
    const root = scope || document;
    root.querySelectorAll(".sc-empty-alive").forEach((box) => {
      if (box.dataset.dustInit === "1") return;
      box.dataset.dustInit = "1";
      const specks = [
        { left: "16%", top: "68%", delay: "0s" },
        { left: "34%", top: "74%", delay: "1.3s" },
        { left: "62%", top: "70%", delay: "0.7s" },
        { left: "81%", top: "64%", delay: "2.1s" },
      ];
      specks.forEach((s) => {
        const dot = document.createElement("span");
        dot.className = "sc-dust-speck";
        dot.style.left = s.left;
        dot.style.top = s.top;
        dot.style.animationDelay = s.delay;
        box.appendChild(dot);
      });
    });
  }

  /* 2. Aimantation sur l'étagère — Drag & drop + boutons clavier ↑/↓ */
  function initTriLists(scope) {
    const root = scope || document;
    root.querySelectorAll("[data-tri-list]").forEach((list) => {
      const hiddenInput = list
        .closest("form")
        ?.querySelector('input[name="tri_order"]');
      let dragged = null;

      function syncOrder(droppedEl) {
        const items = Array.from(list.querySelectorAll(".tri-item"));
        const order = items.map((el) => el.dataset.triId);
        items.forEach((el, idx) => {
          const rank = el.querySelector(".tri-item__rank");
          if (rank) rank.textContent = String(idx + 1);
        });
        if (hiddenInput) {
          hiddenInput.value = order.join(",");
        }
        if (droppedEl && !isReducedMotion()) {
          droppedEl.classList.remove("is-dropped");
          void droppedEl.offsetWidth;
          droppedEl.classList.add("is-dropped");
        }
      }

      list.addEventListener("dragstart", (e) => {
        const item = e.target.closest(".tri-item");
        if (!item) return;
        dragged = item;
        item.classList.add("is-dragging");
        if (e.dataTransfer) {
          e.dataTransfer.effectAllowed = "move";
          e.dataTransfer.setData("text/plain", item.dataset.triId || "");
        }
      });

      list.addEventListener("dragover", (e) => {
        if (!dragged) return;
        e.preventDefault();
        const target = e.target.closest(".tri-item");
        list.querySelectorAll(".is-magnet-target").forEach((n) => {
          if (n !== target) n.classList.remove("is-magnet-target");
        });
        if (target && target !== dragged) {
          target.classList.add("is-magnet-target");
        }
      });

      list.addEventListener("drop", (e) => {
        if (!dragged) return;
        e.preventDefault();
        const target = e.target.closest(".tri-item");
        list.querySelectorAll(".is-magnet-target").forEach((n) =>
          n.classList.remove("is-magnet-target")
        );
        if (target && target !== dragged) {
          const rect = target.getBoundingClientRect();
          const after = e.clientY > rect.top + rect.height / 2;
          list.insertBefore(dragged, after ? target.nextSibling : target);
          syncOrder(dragged);
        }
      });

      list.addEventListener("dragend", () => {
        if (dragged) dragged.classList.remove("is-dragging");
        list.querySelectorAll(".is-magnet-target").forEach((n) =>
          n.classList.remove("is-magnet-target")
        );
        dragged = null;
      });

      // Fallback clavier / clic direct (↑ / ↓)
      list.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-tri-move]");
        if (!btn) return;
        const item = btn.closest(".tri-item");
        if (!item) return;
        const dir = btn.dataset.triMove;
        if (dir === "up" && item.previousElementSibling) {
          list.insertBefore(item, item.previousElementSibling);
          syncOrder(item);
        } else if (dir === "down" && item.nextElementSibling) {
          list.insertBefore(item.nextElementSibling, item);
          syncOrder(item);
        }
      });

      syncOrder(null);
    });
  }

  /* 2b. Bac à sable d'aimantation (dépôt vers collection/cote dans demo-scriptorium.html) */
  function initMagnetSandbox(scope) {
    const root = scope || document;
    root.querySelectorAll("[data-magnet-sandbox]").forEach((sandbox) => {
      let draggedChip = null;
      sandbox.querySelectorAll("[data-magnet-chip]").forEach((chip) => {
        chip.addEventListener("dragstart", (e) => {
          draggedChip = chip;
          chip.classList.add("is-dragging");
          if (e.dataTransfer) {
            e.dataTransfer.setData("text/plain", chip.dataset.magnetChip || "");
          }
        });
        chip.addEventListener("dragend", () => {
          chip.classList.remove("is-dragging");
          draggedChip = null;
        });
        // Clic accessible : dépose dans la première case libre ou fait tourner
        chip.addEventListener("click", () => {
          const slots = Array.from(sandbox.querySelectorAll(".magnet-slot"));
          const currentSlot = chip.closest(".magnet-slot");
          const targetSlot =
            slots.find((s) => s !== currentSlot && !s.querySelector("[data-magnet-chip]")) ||
            slots[(slots.indexOf(currentSlot) + 1) % slots.length];
          if (targetSlot) {
            targetSlot.appendChild(chip);
            chip.classList.remove("is-dropped");
            if (!isReducedMotion()) {
              void chip.offsetWidth;
              chip.classList.add("is-dropped");
            }
            const status = sandbox.querySelector("[data-magnet-status]");
            if (status) {
              status.textContent = `Déposé dans ${targetSlot.dataset.slotLabel || "le rayon"}.`;
            }
          }
        });
      });

      sandbox.querySelectorAll(".magnet-slot").forEach((slot) => {
        slot.addEventListener("dragover", (e) => {
          if (!draggedChip) return;
          e.preventDefault();
          slot.classList.add("is-over");
        });
        slot.addEventListener("dragleave", () => {
          slot.classList.remove("is-over");
        });
        slot.addEventListener("drop", (e) => {
          if (!draggedChip) return;
          e.preventDefault();
          slot.classList.remove("is-over");
          slot.appendChild(draggedChip);
          draggedChip.classList.remove("is-dropped");
          if (!isReducedMotion()) {
            void draggedChip.offsetWidth;
            draggedChip.classList.add("is-dropped");
          }
          const status = sandbox.querySelector("[data-magnet-status]");
          if (status) {
            status.textContent = `Déposé dans ${slot.dataset.slotLabel || "le rayon"}.`;
          }
        });
      });
    });
  }

  /* 3. Marque-page élastique (fetch JSON progressif + fallback formulaire) */
  function initBookmarkForms() {
    document.querySelectorAll("form[data-bookmark-form]").forEach((form) => {
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const card = form.closest(".sc-bookmark-wrap") || document.querySelector(".sc-bookmark-wrap");
        const buttons = document.querySelectorAll("[data-bookmark-label]");
        try {
          const resp = await fetch(form.action || window.location.href, {
            method: "POST",
            body: new FormData(form),
            headers: {
              "X-Requested-With": "XMLHttpRequest",
              Accept: "application/json",
            },
          });
          if (!resp.ok) {
            form.submit();
            return;
          }
          const data = await resp.json();
          if (card) {
            card.classList.toggle("is-bookmarked", Boolean(data.a_revoir));
            card.classList.remove("is-bookmark-animating");
            if (data.a_revoir && !isReducedMotion()) {
              void card.offsetWidth;
              card.classList.add("is-bookmark-animating");
            }
          }
          buttons.forEach((btn) => {
            btn.textContent = data.label;
            btn.closest("button")?.classList.toggle("is-active", Boolean(data.a_revoir));
          });
          const countEl = document.querySelector("[data-stat-a-revoir]");
          if (countEl && typeof data.nb_a_revoir === "number") {
            countEl.textContent = String(data.nb_a_revoir);
          }
          const tabCount = document.querySelector("[data-tab-a-revoir]");
          if (tabCount && typeof data.nb_a_revoir === "number") {
            tabCount.textContent = String(data.nb_a_revoir);
          }
        } catch (_err) {
          form.submit();
        }
      });
    });
  }

  /* Recherche en direct + filtre sur la trieuse de fiches */
  function initCatalogueControls() {
    const container = document.querySelector("[data-catalogue-cards]");
    const viewButtons = document.querySelectorAll("[data-set-view]");
    if (container && viewButtons.length) {
      const savedView = window.localStorage?.getItem("scriptorium_view");
      if (savedView === "table" || savedView === "rayon") {
        container.setAttribute("data-view", savedView);
        viewButtons.forEach((btn) =>
          btn.classList.toggle("is-active", btn.dataset.setView === savedView)
        );
      }

      viewButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
          const nextView = btn.dataset.setView;
          viewButtons.forEach((b) => b.classList.toggle("is-active", b === btn));
          flipLayout(container, nextView);
          try {
            window.localStorage.setItem("scriptorium_view", nextView);
          } catch (_err) {
            /* ignore storage errors */
          }
        });
      });
    }

    const searchInput = document.querySelector("[data-live-search]");
    if (container && searchInput) {
      const emptyBox = document.querySelector("[data-live-empty]");
      const cards = Array.from(container.querySelectorAll(".sc-sorter-item"));
      const norm = (s) =>
        (s || "")
          .toLowerCase()
          .normalize("NFD")
          .replace(/[\u0300-\u036f]/g, "");

      let timer = null;
      searchInput.addEventListener("input", () => {
        window.clearTimeout(timer);
        timer = window.setTimeout(() => {
          const q = norm(searchInput.value.trim());
          let visible = 0;
          cards.forEach((card) => {
            const hay = norm(card.dataset.search || card.textContent);
            const show = !q || hay.includes(q);
            card.hidden = !show;
            if (show) visible += 1;
          });
          if (emptyBox) {
            emptyBox.hidden = visible > 0;
          }
          runCardSorter(container);
        }, 80);
      });
    }
  }

  /* Initialisation globale */
  function init() {
    initEmptyAlive(document);
    initTriLists(document);
    initMagnetSandbox(document);
    initBookmarkForms();
    initCatalogueControls();

    // Déclenche les animations initiales discrètes
    const verdictStamp = document.querySelector("[data-auto-stamp]");
    if (verdictStamp) {
      triggerStamp(verdictStamp);
    }
    animateShelfFill(document);
    animateInkDry(document.querySelector(".proof-sheet") || document.querySelector(".bristol-head"));

    // Toggle d'indice
    const btnIndice = document.getElementById("btn-indice");
    const blocIndice = document.getElementById("bloc-indice");
    if (btnIndice && blocIndice) {
      btnIndice.addEventListener("click", () => {
        const opening = blocIndice.hidden;
        blocIndice.hidden = !blocIndice.hidden;
        btnIndice.textContent = opening ? "Masquer l'indice" : "Afficher l'indice";
      });
    }

    // Focus doux sur la saisie libre si aucun verdict affiché
    const champ = document.getElementById("champ-reponse");
    if (champ && !verdictStamp && window.location.hash === "#zone-etape") {
      champ.focus({ preventScroll: true });
    }
  }

  window.ScriptoriumMotion = {
    isReducedMotion,
    triggerStamp,
    animateInkDry,
    animateShelfFill,
    runCardSorter,
    flipLayout,
    initEmptyAlive,
    initTriLists,
    initMagnetSandbox,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
