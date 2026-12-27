// Small site-wide extras: the end-of-round celebration.
/** A short burst of confetti. Does nothing for anyone who has asked their device to reduce motion. */
export function celebrate() {
  try { if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch {}
  import('canvas-confetti').then((m) => {
    const fire = m.default;
    fire({ particleCount: 70, spread: 65, origin: { y: 0.75 }, disableForReducedMotion: true });
  }).catch(() => {});
}
