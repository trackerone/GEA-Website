(() => {
  "use strict";
  const dialog = document.querySelector("#contact");
  let opener = null;
  const form = document.querySelector("#contact-form");
  document.querySelectorAll("[data-contact]").forEach(button => button.addEventListener("click", () => {
    opener = button;
    document.querySelector("#form-status").textContent = "";
    if (button.dataset.service) form.elements.service.value = button.dataset.service;
    dialog.showModal();
  }));
  dialog.querySelector(".close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => opener?.focus());
  form.addEventListener("submit", event => {
    event.preventDefault();
    document.querySelector("#form-status").textContent = "Formularen er valideret. Dette er en test – intet er sendt eller gemt.";
  });

  const gallery = document.querySelector("#gallery");
  if (gallery) {
    const stage = gallery.querySelector(".gallery-stage");
    const count = gallery.querySelector("#gallery-count");
    const error = gallery.querySelector("#gallery-error");
    const titles = {property:"Ejendomsservice",green:"Grøn pleje",paving:"Anlæg & brolægning",all:"GEA – hele galleriet"};
    let galleryOpener, photos = [], index = 0, dataPromise, imageRequest = 0, startX, startY;
    function showPhoto(next) {
      if (!photos.length) return;
      index = (next + photos.length) % photos.length;
      const request = ++imageRequest;
      const photo = new Image();
      photo.alt = titles[galleryOpener.dataset.gallery] + " – billede " + (index + 1);
      photo.decoding = "async";
      error.textContent = "";
      count.textContent = (index + 1) + " / " + photos.length;
      photo.addEventListener("error", () => {
        if (request === imageRequest) error.textContent = "Billedet kunne ikke indlæses. Prøv næste billede.";
      });
      stage.replaceChildren(photo);
      photo.src = photos[index];
    }
    document.querySelectorAll("[data-gallery]").forEach(button => button.addEventListener("click", async () => {
      galleryOpener = button;
      photos = [];
      stage.replaceChildren();
      error.textContent = "";
      count.textContent = "Indlæser…";
      gallery.querySelector("#gallery-title").textContent = titles[button.dataset.gallery];
      gallery.showModal();
      try {
        dataPromise ||= fetch("gallery.json").then(response => {
          if (!response.ok) throw new Error("Gallery unavailable");
          return response.json();
        });
        const data = await dataPromise;
        if (!gallery.open || galleryOpener !== button) return;
        photos = data[button.dataset.gallery] || [];
        if (!photos.length) throw new Error("Empty gallery");
        showPhoto(0);
      } catch {
        dataPromise = null;
        if (gallery.open && galleryOpener === button) {
          count.textContent = "";
          error.textContent = "Galleriet kunne ikke indlæses. Luk og prøv igen.";
        }
      }
    }));
    gallery.querySelector(".close").addEventListener("click", () => gallery.close());
    gallery.querySelector("[data-gallery-prev]").addEventListener("click", () => showPhoto(index - 1));
    gallery.querySelector("[data-gallery-next]").addEventListener("click", () => showPhoto(index + 1));
    gallery.addEventListener("keydown", event => {
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        showPhoto(index + (event.key === "ArrowRight" ? 1 : -1));
      }
    });
    stage.addEventListener("touchstart", event => {
      startX = event.changedTouches[0].screenX;
      startY = event.changedTouches[0].screenY;
    }, {passive:true});
    stage.addEventListener("touchend", event => {
      const dx = event.changedTouches[0].screenX - startX;
      const dy = event.changedTouches[0].screenY - startY;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) showPhoto(index + (dx < 0 ? 1 : -1));
    }, {passive:true});
    gallery.addEventListener("close", () => {
      ++imageRequest;
      stage.replaceChildren();
      galleryOpener?.focus();
    });
  }
  const track = document.querySelector("#slides");
  if (!track) return;
  const hero = track.closest(".hero");
  const dots = [...document.querySelectorAll("[data-slide]")];
  const pause = document.querySelector("[data-pause]");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let current = 0, timer, paused = reduced.matches, hovering = false, focused = false;
  function show(i) {
    current = (i + dots.length) % dots.length;
    track.style.transform = "translateX(-" + current * 100 + "%)";
    dots.forEach((dot, index) => dot.setAttribute("aria-pressed", String(index === current)));
  }
  function schedule() {
    clearInterval(timer);
    if (!paused && !hovering && !focused && !document.hidden && !reduced.matches)
      timer = setInterval(() => show(current + 1), 7000);
  }
  function setPause(value) {
    paused = value;
    pause.setAttribute("aria-pressed", String(paused));
    pause.setAttribute("aria-label", paused ? "Start automatisk billedskift" : "Sæt billedskift på pause");
    pause.textContent = paused ? "▶" : "Ⅱ";
    schedule();
  }
  function manual(i) { show(i); setPause(true); }
  document.querySelector("[data-prev]").addEventListener("click", () => manual(current - 1));
  document.querySelector("[data-next]").addEventListener("click", () => manual(current + 1));
  dots.forEach((dot, i) => dot.addEventListener("click", () => manual(i)));
  pause.addEventListener("click", () => setPause(!paused));
  hero.addEventListener("mouseenter", () => { hovering = true; schedule(); });
  hero.addEventListener("mouseleave", () => { hovering = false; schedule(); });
  hero.addEventListener("focusin", () => { focused = true; schedule(); });
  hero.addEventListener("focusout", event => { if (!hero.contains(event.relatedTarget)) { focused = false; schedule(); } });
  document.addEventListener("visibilitychange", schedule);
  reduced.addEventListener("change", () => setPause(reduced.matches));
  let startX, startY;
  hero.addEventListener("touchstart", event => { startX = event.changedTouches[0].screenX; startY = event.changedTouches[0].screenY; }, {passive:true});
  hero.addEventListener("touchend", event => {
    const dx = event.changedTouches[0].screenX - startX;
    const dy = event.changedTouches[0].screenY - startY;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) manual(current + (dx < 0 ? 1 : -1));
  }, {passive:true});
  show(0); setPause(paused);
})();
