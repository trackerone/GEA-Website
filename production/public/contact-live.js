(() => {
  const form = document.querySelector("#contact-form");
  if (!form) return;
  const status = document.querySelector("#form-status");
  const button = form.querySelector('button[type="submit"]');
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (button.disabled) return;
    button.disabled = true;
    status.textContent = "Sender…";
    try {
      const response = await fetch(form.action,{method:"POST",body:new FormData(form),credentials:"same-origin",headers:{Accept:"application/json"}});
      const result = await response.json();
      status.textContent = result.message || "Beskeden kunne ikke sendes. Ring til GEA.";
      if (response.ok && result.ok === true) form.reset();
    } catch {
      status.textContent = "Forbindelsen blev afbrudt. Ring eller skriv direkte til GEA, hvis du er i tvivl om beskeden er sendt.";
    } finally { button.disabled = false; }
  });
})();
