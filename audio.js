/* Zero-dependency opt-in Web Audio API vernier tick synthesizer.
   Muted by default per monograph reading etiquette. */
(function (global) {
  let ctx = null;
  let enabled = false;

  function ensureContext() {
    if (!ctx) {
      const AC = global.AudioContext || global.webkitAudioContext;
      if (AC) ctx = new AC();
    }
    if (ctx && ctx.state === "suspended") {
      ctx.resume().catch(function () {});
    }
  }

  function setEnabled(flag) {
    enabled = Boolean(flag);
    if (enabled) ensureContext();
  }

  function isEnabled() {
    return enabled;
  }

  function playTick(freq, decay, gainPeak) {
    if (!enabled) return;
    ensureContext();
    if (!ctx) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq || 880, now);

    const d = decay || 0.03;
    const g = gainPeak || 0.015;
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(g, now + 0.004);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + d);

    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + d + 0.005);
  }

  global.VernierAudio = {
    setEnabled: setEnabled,
    isEnabled: isEnabled,
    playTick: playTick
  };
})(window);
