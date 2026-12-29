// The header gear: hover or focus shows its column of tools; a click (or tap) keeps it open
// until a click elsewhere or Escape.
const settings = document.querySelector<HTMLElement>('.header-settings');
const gear = settings?.querySelector<HTMLButtonElement>('.settings-gear-button');
const setOpen = (open: boolean) => {
  settings?.classList.toggle('open', open);
  gear?.setAttribute('aria-expanded', String(open));
};
gear?.addEventListener('click', () => setOpen(!settings!.classList.contains('open')));
settings?.addEventListener('click', event => {
  const link = event.target instanceof Element ? event.target.closest<HTMLAnchorElement>('[data-language]') : null;
  if (!link) return;
  try { localStorage.setItem('eitr-language', link.dataset.language!); } catch {}
  const target = new URL(link.href);
  target.hash = location.hash;
  target.search = location.search;
  link.href = target.href;
});
document.addEventListener('click', event => {
  if (settings?.classList.contains('open') && !settings.contains(event.target as Node)) setOpen(false);
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape' || !settings?.matches('.open, :focus-within')) return;
  setOpen(false);
  (document.activeElement as HTMLElement | null)?.blur();
});
