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

  const filmDialog = document.querySelector("#film-dialog");
  if (filmDialog) {
    const players = [...filmDialog.querySelectorAll("video")];
    const status = filmDialog.querySelector("#film-status");
    let filmOpener, currentFilm, filmRequest = 0;
    function prepare(player) {
      if (player.preload === "none") player.preload = "metadata";
    }
    function warmFilms() {
      if (navigator.connection?.saveData || /^(slow-2g|2g)$/.test(navigator.connection?.effectiveType || "")) return;
      if (!document.hidden) players.forEach(prepare);
    }
    function scheduleFilms() { setTimeout(warmFilms, 1500); }
    if (document.readyState === "complete") scheduleFilms();
    else window.addEventListener("load",scheduleFilms,{once:true});
    document.addEventListener("visibilitychange",warmFilms);
    document.querySelectorAll("[data-film]").forEach(button => {
      const player = players.find(p => p.dataset.filmPlayer === button.dataset.film);
      if (!player) return;
      const warm = () => prepare(player);
      button.addEventListener("pointerenter",warm,{passive:true});
      button.addEventListener("pointerdown",warm,{passive:true});
      button.addEventListener("focus",warm);
      button.addEventListener("click",() => {
        const request = ++filmRequest;
        filmOpener = button;
        currentFilm = player;
        players.forEach(p => { p.pause(); p.hidden = p !== player; });
        status.textContent = "";
        filmDialog.querySelector("#film-title").textContent = player.dataset.title;
        prepare(player);
        filmDialog.showModal();
        // Start directly within the visitor’s click, preserving browser user activation.
        player.currentTime = 0;
        player.play().catch(err => {
          if (request !== filmRequest || !filmDialog.open || currentFilm !== player) return;
          status.textContent = err.name === "NotAllowedError"
            ? "Tryk på afspil, hvis din browser blokerer automatisk start."
            : "Filmen kunne ikke starte. Prøv afspilningsknappen.";
        });
      });
      player.addEventListener("error",() => {
        if (filmDialog.open && currentFilm === player) status.textContent = "Filmen kunne ikke indlæses. Prøv igen.";
      });
    });
    function pauseFilms() { ++filmRequest; players.forEach(p => p.pause()); }
    filmDialog.querySelector(".close").addEventListener("click",() => { pauseFilms(); filmDialog.close(); });
    filmDialog.addEventListener("cancel",pauseFilms);
    filmDialog.addEventListener("close",() => {
      players.forEach(p => { p.pause(); p.hidden = true; });
      filmOpener?.focus();
    });
  }

  const gallery = document.querySelector("#gallery");
  if (gallery) {
    const stage = gallery.querySelector(".gallery-stage");
    const count = gallery.querySelector("#gallery-count");
    const error = gallery.querySelector("#gallery-error");
    const controls = [...gallery.querySelectorAll("[data-gallery-prev], [data-gallery-next]")];
    const titles = {property:"Ejendomsservice",green:"Grøn pleje",paving:"Anlæg & brolægning",all:"GEA – hele galleriet"};
    const data = JSON.parse(document.querySelector("#gallery-data").textContent);
    const groups = [...new Set([...document.querySelectorAll("[data-gallery]")].map(b => b.dataset.gallery))];
    const priority = [...new Set(groups.flatMap(key => (data[key] || []).slice(0,2)))];
    const order = [...new Set([...priority,...groups.flatMap(key => data[key] || [])])];
    const loaded = new Set(), readyImages = new Map(), pending = new Map();
    let galleryOpener, photos = [], index = 0, imageRequest = 0, startX, startY;
    function remember(url,image) {
      readyImages.delete(url);
      readyImages.set(url,image);
      while (readyImages.size > 9) {
        const victim = [...readyImages.keys()].find(key => !priority.includes(key) && key !== photos[index]);
        if (!victim) break;
        readyImages.delete(victim);
      }
    }
    function preload(url, high = false, retain = false) {
      if (readyImages.has(url)) return Promise.resolve(readyImages.get(url));
      if (pending.has(url)) {
        const task = pending.get(url);
        if (high) task.image.fetchPriority = "high";
        return task.promise.then(async image => {
          if (retain && image) {
            try { await image.decode(); } catch {}
            remember(url,image);
          }
          return image;
        });
      }
      if (loaded.has(url) && !retain && !high) return Promise.resolve(null);
      const image = new Image();
      image.decoding = "async";
      image.fetchPriority = high ? "high" : "low";
      const promise = new Promise(resolve => {
        image.onload = async () => {
          loaded.add(url);
          if (retain || high) {
            try { await image.decode(); } catch {}
            remember(url,image);
          }
          pending.delete(url);
          resolve(image);
        };
        image.onerror = () => { pending.delete(url); resolve(null); };
      });
      pending.set(url,{image,promise});
      image.src = url;
      return promise;
    }
    // Warm the first frames, then remaining images, two at a time.
    // Keep decoded images bounded; respect data-saving and slow connections.
    const connection = navigator.connection;
    let cursor = 0, active = 0;
    const limited = () => connection?.saveData || /^(slow-2g|2g)$/.test(connection?.effectiveType || "");
    function pump() {
      if (document.hidden) return;
      const limit = limited() ? priority.length : order.length;
      while (active < 2 && cursor < limit) {
        const url = order[cursor++];
        active++;
        preload(url,false,priority.includes(url)).finally(() => { active--; pump(); });
      }
    }
    function beginPreloading() { setTimeout(pump, 300); }
    if (document.readyState === "complete") beginPreloading();
    else window.addEventListener("load",beginPreloading,{once:true});
    document.addEventListener("visibilitychange",() => { if (!document.hidden && document.readyState === "complete") pump(); });
    function warmNeighbors() {
      for (const offset of [1,-1]) {
        const url = photos[(index + offset + photos.length) % photos.length];
        if (url) preload(url,false,true);
      }
    }
    function display(image, request, url) {
      if (!gallery.open || request !== imageRequest) return;
      if (!image) {
        stage.removeAttribute("aria-busy");
        error.textContent = "Billedet kunne ikke indlæses. Prøv næste billede.";
        return;
      }
      image.alt = titles[galleryOpener.dataset.gallery] + " – billede " + (index + 1);
      stage.replaceChildren(image);
      stage.dataset.currentImage = url;
      stage.removeAttribute("aria-busy");
      count.textContent = (index + 1) + " / " + photos.length;
    }
    // Show a lightweight thumbnail immediately while the full image decodes.
    function thumbnailUrl(url) {
      if (url.includes("gallery-image.php?")) return url + "&s=thumb";
      return url.replace(/(gallery-[a-f0-9]{24})\.webp$/, "$1-thumb.webp");
    }
    function showThumbnail(url, request) {
      const thumb = new Image();
      thumb.decoding = "async";
      thumb.alt = titles[galleryOpener.dataset.gallery] + " – forhåndsvisning";
      thumb.onload = () => {
        if (!gallery.open || request !== imageRequest || readyImages.has(url)) return;
        stage.replaceChildren(thumb);
      };
      thumb.src = thumbnailUrl(url);
    }
    function showPhoto(next) {
      if (!photos.length) return;
      index = (next + photos.length) % photos.length;
      const request = ++imageRequest, url = photos[index];
      error.textContent = "";
      const ready = readyImages.get(url);
      if (ready) display(ready,request,url);
      else {
        stage.setAttribute("aria-busy","true");
        showThumbnail(url,request);
        preload(url,true,true).then(image => display(image,request,url));
      }
      warmNeighbors();
    }
    document.querySelectorAll("[data-gallery]").forEach(button => {
      const prepare = () => {
        const first = data[button.dataset.gallery]?.[Number(button.dataset.galleryIndex || 0)];
        if (first) preload(first,true,true);
      };
      button.addEventListener("pointerenter",prepare,{passive:true});
      button.addEventListener("pointerdown",prepare,{passive:true});
      button.addEventListener("focus",prepare);
      button.addEventListener("click", () => {
        galleryOpener = button;
        photos = data[button.dataset.gallery] || [];
        ++imageRequest;
        stage.replaceChildren();
        delete stage.dataset.currentImage;
        error.textContent = "";
        count.textContent = photos.length ? "1 / " + photos.length : "0 / 0";
        gallery.querySelector("#gallery-title").textContent = titles[button.dataset.gallery];
        controls.forEach(control => { control.disabled = photos.length < 2; });
        if (!photos.length) {
          stage.removeAttribute("aria-busy");
          error.textContent = "Der er endnu ingen billeder i dette galleri.";
          gallery.showModal();
          return;
        }
        // Show the existing cover if the visitor opens before the preload finishes.
        const cover = button.querySelector(".gallery-cover img") ||
          document.querySelector('[data-gallery="property"] .gallery-cover img');
        if (!readyImages.has(photos[0]) && cover?.complete && cover.naturalWidth) {
          const preview = new Image();
          preview.alt = titles[button.dataset.gallery];
          preview.src = cover.currentSrc || cover.src;
          stage.replaceChildren(preview);
        }
        gallery.showModal();
        showPhoto(Number(button.dataset.galleryIndex || 0));
      });
    });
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
      delete stage.dataset.currentImage;
      stage.removeAttribute("aria-busy");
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
