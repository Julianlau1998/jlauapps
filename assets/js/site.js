// Shared page script (kept out of the HTML so the Content-Security-Policy can forbid inline scripts).
// Contact form (sent through the Cloudflare Worker jlauapps-contact). With script it's sent in place;
// without, the worker sends the visitor back with ?sent=1 or ?error=1.
(() => {
  const form = document.querySelector(".contact-form");
  if (!form) return;
  const sent = document.querySelector(".sent"), failed = document.querySelector(".send-error");
  if (location.search.includes("sent=1")) sent.hidden = false;
  if (location.search.includes("error=1")) failed.hidden = false;
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    sent.hidden = failed.hidden = true;
    try {
      const res = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
      if (!(await res.json()).ok) throw new Error();
      form.reset();
      sent.hidden = false;
    } catch {
      failed.hidden = false;
    } finally {
      button.disabled = false;
    }
  });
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

// Guides index: a search box that filters the guide cards as you type (shown only with script).
(() => {
  const box = document.querySelector(".guide-search");
  if (!box) return;
  box.hidden = false;
  const input = box.querySelector("input"), none = document.querySelector(".guide-none");
  const blocks = [...document.querySelectorAll(".guides-index .guides-block")];
  const norm = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  input.addEventListener("input", () => {
    const words = norm(input.value).split(/\s+/).filter(Boolean);
    let shown = 0;
    blocks.forEach(block => {
      let inBlock = 0;
      block.querySelectorAll(".guide-card").forEach(card => {
        const hit = words.every(w => norm(card.textContent).includes(w));
        card.hidden = !hit; inBlock += hit;
      });
      block.hidden = !inBlock; shown += inBlock;
    });
    document.querySelector(".guide-chips").hidden = words.length > 0;
    none.hidden = shown > 0;
  });
})();

// Cards and feature rows fade in as they scroll into view. Only what starts below the fold, and
// not at all for visitors who asked for less motion (or browsers without IntersectionObserver).
(() => {
  if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const items = [...document.querySelectorAll(".app-card, .feature-row, .guide-card, .featured-app, .group-head, .guide-feature, .pro-card, .faq details")]
    .filter(el => el.getBoundingClientRect().top > innerHeight);
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (!en.isIntersecting) return;
    en.target.classList.add("in");
    io.unobserve(en.target);
  }), { rootMargin: "0px 0px -8% 0px" });
  items.forEach((el, i) => {
    el.classList.add("reveal");
    el.style.setProperty("--d", `${(i % 3) * 70}ms`);  // neighbours in a row come one after another
    io.observe(el);
  });
})();

// Apps that are on Google Play too: on Android phones, single store links and the download bars lead there
// (app pages show both badges anyway).
(() => {
  if (!/Android/i.test(navigator.userAgent)) return;
  for (const a of document.querySelectorAll("a[data-play]")) {
    a.href = a.dataset.play;
    const img = a.querySelector("img"), note = a.querySelector("small");
    if (a.dataset.playSrc && img) { img.src = a.dataset.playSrc; img.alt = a.dataset.playAlt; img.width = 182; }
    if (note) note.textContent = a.dataset.playNote;
  }
})();
