/* Gemma4Interp — Monograph Choreography & Interactive Controls
   Strict compliance: named Lenis ticker, gsap.matchMedia(), fromTo(),
   static noise tile, zero RAF setState, full reduced-motion fallback. */

(function () {
  const prefersReduced =
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const hasGSAP = typeof window.gsap !== "undefined";
  const hasST = typeof window.ScrollTrigger !== "undefined";
  const hasLenis = typeof window.Lenis !== "undefined";

  if (hasGSAP && hasST) {
    window.gsap.registerPlugin(window.ScrollTrigger);
  }

  /* ── 1. Audio Toggle ────────────────────────────────────────────────── */
  const audioBtn = document.getElementById("audioToggle");
  if (audioBtn && window.VernierAudio) {
    audioBtn.addEventListener("click", function () {
      const next = !window.VernierAudio.isEnabled();
      window.VernierAudio.setEnabled(next);
      audioBtn.setAttribute("aria-pressed", String(next));
      audioBtn.textContent = next ? "Tick: On" : "Tick: Off";
      if (next) window.VernierAudio.playTick(880, 0.035, 0.02);
    });
  }

  /* ── 2. Lenis Smooth Scroll (Named Ticker Callback) ─────────────────── */
  let lenis = null;
  function onLenisTick(time) {
    if (lenis) lenis.raf(time * 1000);
  }

  if (hasLenis && !prefersReduced) {
    lenis = new window.Lenis({
      duration: 1.15,
      easing: function (t) {
        return Math.min(1, 1.001 - Math.pow(2, -10 * t));
      },
      smoothTouch: false
    });

    if (hasGSAP && hasST) {
      lenis.on("scroll", window.ScrollTrigger.update);
      window.gsap.ticker.add(onLenisTick);
      window.gsap.ticker.lagSmoothing(0);
    } else {
      let rafId = 0;
      const loop = function (t) {
        lenis.raf(t);
        rafId = requestAnimationFrame(loop);
      };
      rafId = requestAnimationFrame(loop);
      window.addEventListener("pagehide", function () {
        cancelAnimationFrame(rafId);
      });
    }
  }

  window.addEventListener("pagehide", function () {
    if (hasGSAP && hasST) {
      window.gsap.ticker.remove(onLenisTick);
    }
    if (lenis && typeof lenis.destroy === "function") {
      lenis.destroy();
    }
  });

  function scrollToTarget(selector) {
    const el = document.querySelector(selector);
    if (!el) return;
    if (lenis) {
      lenis.scrollTo(el, { duration: 1.25 });
    } else {
      el.scrollIntoView({ behavior: prefersReduced ? "auto" : "smooth" });
    }
  }

  document.querySelectorAll('a[href^="#"]').forEach(function (link) {
    link.addEventListener("click", function (e) {
      const href = link.getAttribute("href");
      if (!href || href === "#") return;
      if (document.querySelector(href)) {
        e.preventDefault();
        if (window.VernierAudio) window.VernierAudio.playTick(760, 0.028, 0.014);
        scrollToTarget(href);
      }
    });
  });

  /* ── 3. SIGNATURE MOVE: 35-Layer Vernier Rail (L00–L34) ─────────────── */
  const railTrack = document.getElementById("vernierTrack");
  const railCursor = document.getElementById("vernierCursor");

  const landmarks = {
    0: { label: "L00", target: "#abstract", boundary: false },
    3: { label: "L03 PLE", target: "#gatekeeper", boundary: true },
    12: { label: "L12 +1.15", target: "#disc-01", boundary: false },
    13: { label: "L13 KV", target: "#disc-01", boundary: true },
    14: { label: "L14|15", target: "#findings", boundary: true },
    25: { label: "L25 RDR", target: "#disc-02", boundary: true },
    30: { label: "L30 PLT", target: "#disc-06", boundary: false },
    34: { label: "L34 OUT", target: "#colophon", boundary: false }
  };

  if (railTrack) {
    for (let l = 0; l <= 34; l++) {
      const lm = landmarks[l];
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "vernier-tick" +
        (lm ? " is-landmark" : "") +
        (lm && lm.boundary ? " is-boundary" : "");
      btn.setAttribute("aria-label", lm ? "Jump to " + lm.label : "Layer " + l);
      btn.dataset.layer = String(l);

      if (lm) {
        const lbl = document.createElement("span");
        lbl.className = "vernier-tick__label";
        lbl.textContent = lm.label;
        btn.appendChild(lbl);
      }

      btn.addEventListener("click", function () {
        if (window.VernierAudio) window.VernierAudio.playTick(920, 0.03, 0.015);
        if (lm && lm.target) {
          scrollToTarget(lm.target);
        } else {
          const frac = l / 34;
          const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
          if (lenis) {
            lenis.scrollTo(frac * maxScroll, { duration: 1.0 });
          } else {
            window.scrollTo({ top: frac * maxScroll, behavior: prefersReduced ? "auto" : "smooth" });
          }
        }
      });

      railTrack.appendChild(btn);
    }
  }

  /* Progress bar + vernier cursor sync */
  const progressBar = document.getElementById("scrollProgressBar");
  let cursorTarget = 0;
  let cursorCurrent = 0;
  let cursorRaf = 0;

  function updateProgress() {
    const doc = document.documentElement;
    const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
    cursorTarget = Math.max(0, Math.min(1, window.scrollY / maxScroll));

    if (progressBar) {
      progressBar.style.transform = "scaleX(" + cursorTarget.toFixed(4) + ")";
    }

    if (prefersReduced && railCursor) {
      railCursor.style.top = (cursorTarget * 100).toFixed(2) + "%";
      const layerNum = String(Math.round(cursorTarget * 34)).padStart(2, "0");
      railCursor.setAttribute("data-layer", "L" + layerNum);
    }
  }

  function animateRailCursor() {
    cursorCurrent += (cursorTarget - cursorCurrent) * 0.12;
    if (railCursor) {
      railCursor.style.top = (cursorCurrent * 100).toFixed(2) + "%";
      const layerNum = String(Math.round(cursorCurrent * 34)).padStart(2, "0");
      railCursor.setAttribute("data-layer", "L" + layerNum);
    }
    cursorRaf = requestAnimationFrame(animateRailCursor);
  }

  window.addEventListener("scroll", updateProgress, { passive: true });
  window.addEventListener("resize", updateProgress, { passive: true });
  updateProgress();
  if (!prefersReduced) {
    cursorRaf = requestAnimationFrame(animateRailCursor);
    window.addEventListener("pagehide", function () {
      cancelAnimationFrame(cursorRaf);
    });
  }

  /* ── 4. Text Scramble Micro Index Labels ────────────────────────────── */
  const GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/:-";
  function scrambleElement(el) {
    if (prefersReduced || el.dataset.scrambling === "1") return;
    const orig = el.dataset.origText || el.textContent;
    el.dataset.origText = orig;
    el.dataset.scrambling = "1";
    const start = performance.now();
    const dur = 450;

    function frame(now) {
      const p = Math.min(1, (now - start) / dur);
      const reveal = Math.floor(p * orig.length);
      let out = "";
      for (let i = 0; i < orig.length; i++) {
        const ch = orig[i];
        if (i < reveal || ch === " " || ch === "·") {
          out += ch;
        } else {
          out += GLYPHS[Math.floor(Math.random() * GLYPHS.length)];
        }
      }
      el.textContent = out;
      if (p < 1) {
        requestAnimationFrame(frame);
      } else {
        el.textContent = orig;
        el.dataset.scrambling = "0";
      }
    }
    requestAnimationFrame(frame);
  }

  document.querySelectorAll("[data-scramble]").forEach(function (el) {
    el.addEventListener("mouseenter", function () {
      scrambleElement(el);
    });
  });

  /* ── 5. Magnetic Buttons (Desktop Fine Pointer Only) ────────────────── */
  const finePointer =
    window.matchMedia && window.matchMedia("(pointer: fine)").matches;
  if (finePointer && !prefersReduced) {
    document.querySelectorAll("[data-magnetic]").forEach(function (el) {
      const maxPull = 10;
      el.addEventListener("mousemove", function (e) {
        const rect = el.getBoundingClientRect();
        const dx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
        const dy = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
        el.style.transform =
          "translate3d(" +
          (dx * maxPull).toFixed(2) +
          "px, " +
          (dy * maxPull).toFixed(2) +
          "px, 0)";
      });
      el.addEventListener("mouseleave", function () {
        el.style.transform = "translate3d(0px, 0px, 0px)";
      });
    });
  }

  /* ── 6. Interactive <bos> Clean/Corrupt Toggle + Wipe Slider ────────── */
  const bosButtons = document.querySelectorAll("[data-bos-mode]");
  const bosPanels = document.querySelectorAll(".bos-panel");
  const bosOverlay = document.getElementById("bosOverlay");
  const bosDivider = document.getElementById("bosDivider");
  const bosSlider = document.getElementById("bosSlider");
  const bosLabel = document.getElementById("bosWipePct");

  function setBosWipe(pct) {
    const v = Math.max(0, Math.min(100, Number(pct)));
    if (bosOverlay) bosOverlay.style.clipPath = "inset(0 " + (100 - v) + "% 0 0)";
    if (bosDivider) bosDivider.style.left = v + "%";
    if (bosSlider) bosSlider.value = String(Math.round(v));
    if (bosLabel) bosLabel.textContent = Math.round(v) + "%";
  }

  bosButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      const mode = btn.getAttribute("data-bos-mode");
      bosButtons.forEach(function (b) {
        b.classList.toggle("is-active", b === btn);
      });
      bosPanels.forEach(function (p) {
        p.hidden = p.getAttribute("data-bos-panel") !== mode;
      });
      setBosWipe(mode === "corrupt" ? 100 : 0);
      if (window.VernierAudio) window.VernierAudio.playTick(mode === "corrupt" ? 640 : 880, 0.03, 0.015);
    });
  });

  if (bosSlider) {
    bosSlider.addEventListener("input", function () {
      setBosWipe(bosSlider.value);
    });
  }
  setBosWipe(0);

  /* ── 7. Interactive Patching Single vs. 14-Pair Aggregate Toggle ────── */
  const patchButtons = document.querySelectorAll("[data-patch-mode]");
  const patchPanels = document.querySelectorAll(".patch-panel");

  patchButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      const mode = btn.getAttribute("data-patch-mode");
      patchButtons.forEach(function (b) {
        b.classList.toggle("is-active", b === btn);
      });
      patchPanels.forEach(function (p) {
        p.hidden = p.getAttribute("data-patch-panel") !== mode;
      });
      if (window.VernierAudio) window.VernierAudio.playTick(820, 0.03, 0.015);
    });
  });

  /* ── 8. Interactive Circuit SVG Synced to 6 Dissection Cards ────────── */
  const circuitMeta = {
    "01": {
      nodes: ["L12", "L13", "L14"],
      arcs: ["arc-kv"],
      text: "L13 freezes ~97% of subject identity in the shared sliding KV bank. Patching res_id[13] misses it (~0.04); res_id[14] hits exact 0.0000."
    },
    "02": {
      nodes: ["L13", "L24", "L25"],
      arcs: ["arc-slide"],
      text: "L24 (full, head_dim=512) -> L25 (sliding, head_dim=256). L25 reads L13's sliding KV bank, jumping pos=-1 recovery from ~0.21 to +0.903."
    },
    "03": {
      nodes: ["L03", "L12"],
      arcs: ["arc-ple"],
      text: "L3 is the PLE onset (7 early vs. 7 late pairs); all 7 late pairs break free at L11 (0.85-0.95). Tokyo/Ankara/Madrid lift at L2 (31%-55%)."
    },
    "04": {
      nodes: ["L12", "L13", "L34"],
      arcs: ["arc-slide", "arc-kv"],
      text: "N=1 outlier: Paris/Warsaw hits +1.158 at L12; 9/14 pairs stay below 1.00 (0.917-0.999) and only 4 slightly exceed (1.004-1.057)."
    },
    "05": {
      nodes: ["L03", "L12", "L13"],
      arcs: ["arc-ple"],
      text: "Asymmetry flips by pair: Vienna, Ottawa, and Berlin reverse Paris/Warsaw's L10 gap — tracking whichever country's PLE/residual is stronger."
    },
    "06": {
      nodes: ["L25", "L34"],
      arcs: ["arc-tail"],
      text: "L34's 1.000/1.000 is an identity trap. L25 jumps out of the floor, and on 12/14 pairs L28 or L30 edges slightly above L25 (0.78-0.97)."
    }
  };

  const circuitReadout = document.getElementById("circuitReadout");
  const discCards = document.querySelectorAll(".dissection-card");
  const svgNodes = document.querySelectorAll(".circuit-node");
  const svgArcs = document.querySelectorAll(".circuit-arc");

  function highlightCircuit(id) {
    const info = circuitMeta[id];
    if (!info) return;

    discCards.forEach(function (c) {
      c.classList.toggle("is-active", c.getAttribute("data-disc") === id);
    });
    svgNodes.forEach(function (n) {
      const nid = n.getAttribute("data-node");
      n.classList.toggle("is-active", info.nodes.indexOf(nid) !== -1);
      n.style.opacity = info.nodes.indexOf(nid) !== -1 ? "1" : "0.38";
    });
    svgArcs.forEach(function (a) {
      const aid = a.getAttribute("data-arc");
      const active = info.arcs.indexOf(aid) !== -1;
      a.style.opacity = active ? "1" : "0.18";
      a.setAttribute("stroke-width", active ? "2.6" : "1.2");
    });
    if (circuitReadout) circuitReadout.textContent = "[" + id + "] " + info.text;
  }

  discCards.forEach(function (card) {
    const id = card.getAttribute("data-disc");
    card.addEventListener("mouseenter", function () {
      highlightCircuit(id);
      if (window.VernierAudio) window.VernierAudio.playTick(880, 0.025, 0.012);
    });
  });

  svgNodes.forEach(function (node) {
    node.addEventListener("click", function () {
      const target = node.getAttribute("data-jump");
      if (target) {
        if (window.VernierAudio) window.VernierAudio.playTick(960, 0.03, 0.015);
        scrollToTarget(target);
      }
    });
  });

  highlightCircuit("01");

  /* ── 9. Archival Plate Lightbox Modal ───────────────────────────────── */
  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightboxImg");
  const lightboxTitle = document.getElementById("lightboxTitle");
  const lightboxClose = document.getElementById("lightboxClose");

  function openLightbox(src, title) {
    if (!lightbox || !lightboxImg) return;
    lightboxImg.src = src;
    lightboxImg.alt = title || "Enlarged plate";
    if (lightboxTitle) lightboxTitle.textContent = title || "PLATE INSPECTION";
    lightbox.classList.add("is-open");
    lightbox.setAttribute("aria-hidden", "false");
    if (window.VernierAudio) window.VernierAudio.playTick(680, 0.04, 0.018);
  }

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove("is-open");
    lightbox.setAttribute("aria-hidden", "true");
  }

  document.querySelectorAll("[data-zoom-src]").forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      openLightbox(
        trigger.getAttribute("data-zoom-src"),
        trigger.getAttribute("data-zoom-title")
      );
    });
  });

  if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
  if (lightbox) {
    lightbox.addEventListener("click", function (e) {
      if (e.target === lightbox) closeLightbox();
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeLightbox();
  });

  /* ── 10. GSAP + ScrollTrigger Choreography (matchMedia Guarded) ─────── */
  if (hasGSAP && hasST && !prefersReduced) {
    const mm = window.gsap.matchMedia();

    /* Hero line-mask entrance */
    window.gsap.fromTo(
      ".hero__headline .line-mask > span",
      { yPercent: 110 },
      {
        yPercent: 0,
        duration: 1.1,
        ease: "expo.out",
        stagger: 0.09,
        clearProps: "transform"
      }
    );

    window.gsap.fromTo(
      ".hero__abstract",
      { y: 28, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.9,
        delay: 0.25,
        ease: "power4.out",
        clearProps: "transform,opacity"
      }
    );

    window.gsap.fromTo(
      ".hero__meta-strip",
      { clipPath: "inset(0 100% 0 0)" },
      {
        clipPath: "inset(0 0% 0 0)",
        duration: 0.85,
        delay: 0.35,
        ease: "expo.out",
        clearProps: "clipPath"
      }
    );

    /* Hero schematic parallax & vermilion exit rule */
    window.gsap.fromTo(
      "#heroSchematic",
      { yPercent: 0, opacity: 1 },
      {
        yPercent: 14,
        opacity: 0.35,
        ease: "none",
        scrollTrigger: {
          trigger: "#abstract",
          start: "top top",
          end: "bottom top",
          scrub: 1
        }
      }
    );

    window.gsap.fromTo(
      "#heroExitLine",
      { scaleX: 0 },
      {
        scaleX: 1,
        ease: "none",
        scrollTrigger: {
          trigger: "#abstract",
          start: "center center",
          end: "bottom top",
          scrub: 0.8
        }
      }
    );

    /* Protocol cards reveal & progress fill */
    window.gsap.utils.toArray(".protocol-card").forEach(function (card, idx) {
      const sign = idx % 2 === 0 ? 0.35 : -0.35;
      window.gsap.fromTo(
        card,
        { y: 36, opacity: 0, rotateZ: sign },
        {
          y: 0,
          opacity: 1,
          rotateZ: 0,
          duration: 0.85,
          ease: "power4.out",
          clearProps: "transform,opacity",
          scrollTrigger: {
            trigger: card,
            start: "top 84%",
            once: true
          }
        }
      );
    });

    window.gsap.fromTo(
      "#protocolProgressFill",
      { scaleX: 0.1 },
      {
        scaleX: 1,
        ease: "none",
        scrollTrigger: {
          trigger: "#methodology",
          start: "top 30%",
          end: "bottom 75%",
          scrub: 0.6
        }
      }
    );

    /* Plate reveals */
    window.gsap.utils.toArray(".plate-reveal").forEach(function (plate) {
      window.gsap.fromTo(
        plate,
        { clipPath: "inset(0 0 100% 0)", scale: 1.08 },
        {
          clipPath: "inset(0 0 0% 0)",
          scale: 1,
          duration: 0.95,
          ease: "power4.out",
          clearProps: "transform,clipPath",
          scrollTrigger: {
            trigger: plate,
            start: "top 82%",
            once: true
          }
        }
      );
    });

    /* L3 gatekeeper upward wipe */
    window.gsap.fromTo(
      "#gatekeeper",
      { clipPath: "inset(12% 0 0 0)", opacity: 0.25 },
      {
        clipPath: "inset(0% 0 0 0)",
        opacity: 1,
        duration: 0.7,
        ease: "power4.out",
        clearProps: "clipPath,opacity",
        scrollTrigger: {
          trigger: "#gatekeeper",
          start: "top 82%",
          once: true
        }
      }
    );

    /* Dissection cards reveal + circuit highlight sync */
    discCards.forEach(function (card) {
      const id = card.getAttribute("data-disc");
      window.gsap.fromTo(
        card,
        { y: 26, opacity: 0 },
        {
          y: 0,
          opacity: 1,
          duration: 0.75,
          ease: "power4.out",
          clearProps: "transform,opacity",
          scrollTrigger: {
            trigger: card,
            start: "top 82%",
            once: true
          }
        }
      );

      window.ScrollTrigger.create({
        trigger: card,
        start: "top 58%",
        end: "bottom 42%",
        onEnter: function () { highlightCircuit(id); },
        onEnterBack: function () { highlightCircuit(id); }
      });
    });

    /* Colophon watermark parallax */
    window.gsap.fromTo(
      "#colophonWatermark",
      { yPercent: -10, opacity: 0.04 },
      {
        yPercent: 8,
        opacity: 0.09,
        ease: "none",
        scrollTrigger: {
          trigger: "#colophon",
          start: "top bottom",
          end: "bottom bottom",
          scrub: 1
        }
      }
    );

    /* Desktop-only active section highlights */
    mm.add("(min-width: 768px)", function () {
      const navLinks = document.querySelectorAll(".hud-nav__links a");
      ["#abstract", "#methodology", "#findings", "#discussion", "#colophon"].forEach(function (sel) {
        window.ScrollTrigger.create({
          trigger: sel,
          start: "top 45%",
          end: "bottom 45%",
          onToggle: function (self) {
            if (!self.isActive) return;
            navLinks.forEach(function (a) {
              a.classList.toggle("is-active", a.getAttribute("href") === sel);
            });
          }
        });
      });

      const protoLinks = document.querySelectorAll(".protocol-nav a");
      ["#proto-01", "#proto-02", "#proto-03"].forEach(function (sel) {
        window.ScrollTrigger.create({
          trigger: sel,
          start: "top 50%",
          end: "bottom 40%",
          onToggle: function (self) {
            if (!self.isActive) return;
            protoLinks.forEach(function (a) {
              a.classList.toggle("is-active", a.getAttribute("href") === sel);
            });
          }
        });
      });
    });
  }

  /* ── 11. KaTeX Auto-Render (graceful fallback if offline) ───────────── */
  window.addEventListener("load", function () {
    if (typeof window.renderMathInElement === "function") {
      window.renderMathInElement(document.body, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false }
        ],
        throwOnError: false
      });
    }
  });
})();
