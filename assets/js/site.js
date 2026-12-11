// Shared page script (kept out of the HTML so the Content-Security-Policy can forbid inline scripts).
// Contact form: show the thank-you note after formsubmit.co sends the visitor back with ?sent=1.
(() => {
  const sent = document.querySelector(".sent");
  if (sent && location.search.includes("sent=1")) sent.hidden = false;
})();

// Gallery arrows scroll by one screenshot; the edges fade only where there's more to see,
// and the arrows hide when everything fits.
(() => {
  const section = document.querySelector(".gallery-section"), strip = section && section.querySelector(".gallery");
  if (!strip) return;
  const update = () => {
    const max = strip.scrollWidth - strip.clientWidth;
    section.classList.toggle("scrollable", max > 4);
    section.classList.toggle("at-start", strip.scrollLeft < 4);
    section.classList.toggle("at-end", strip.scrollLeft > max - 4);
  };
  const step = dir => {
    const item = strip.firstElementChild;
    const gap = parseFloat(getComputedStyle(strip).columnGap) || 22;
    strip.scrollBy({ left: dir * (item ? item.offsetWidth + gap : 300), behavior: "smooth" });
  };
  section.querySelector(".prev").onclick = () => step(-1);
  section.querySelector(".next").onclick = () => step(1);
  strip.addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  addEventListener("load", update);
  update();
})();

// The hero iPhones drift apart a little while the page scrolls (CSS reads --shift, 0 to 1).
(() => {
  const stage = document.querySelector(".showcase, .phone.devices");
  if (!stage || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  let queued = false;
  const update = () => {
    queued = false;
    stage.style.setProperty("--shift", Math.min(1, Math.max(0, scrollY / 700)).toFixed(3));
  };
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();

// App pages: show the download bar once the hero's App Store badge has scrolled out of view,
// and keep it there (hiding it again at the download section further down read as flicker).
(() => {
  const bar = document.querySelector(".app-bar"), badge = document.querySelector(".app-hero .store-badge");
  if (!bar || !badge || !("IntersectionObserver" in window)) return;
  new IntersectionObserver(([en]) => {
    const show = !en.isIntersecting && en.boundingClientRect.top < 0;
    bar.classList.toggle("show", show);
    bar.toggleAttribute("aria-hidden", !show);
    bar.tabIndex = show ? 0 : -1;
  }).observe(badge);
})();
