// A toggle button expands the element named by its aria-controls.
for (const toggle of document.querySelectorAll<HTMLButtonElement>('.expand-toggle')) {
  toggle.addEventListener('click', () => {
    const expanded = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(expanded));
    document.getElementById(toggle.getAttribute('aria-controls') ?? '')?.classList.toggle('expanded', expanded);
  });
}
