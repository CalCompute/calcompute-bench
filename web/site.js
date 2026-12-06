// The frame's menus (scripts/frame.py): the header's three dropdowns, and the menu below 1025px.
(() => {
  const dds = [...document.querySelectorAll('.ch .dd')];
  const hover = matchMedia('(hover: hover)');
  const set = (dd, open) => {
    dd.classList.toggle('open', open);
    dd.querySelector('button').setAttribute('aria-expanded', String(open));
    if (!open) delete dd.dataset.hovered;
  };
  dds.forEach((dd) => {
    const button = dd.querySelector('button');
    button.addEventListener('click', (e) => {
      e.stopPropagation();
      // A click on a menu that hover just opened pins it open instead of closing it.
      const open = dd.dataset.hovered ? true : !dd.classList.contains('open');
      dds.forEach((x) => set(x, false));
      set(dd, open);
    });
    dd.addEventListener('pointerenter', (e) => {
      if (!hover.matches || e.pointerType === 'touch') return;
      dds.forEach((x) => set(x, x === dd));
      dd.dataset.hovered = '1';
    });
    dd.addEventListener('pointerleave', () => { if (dd.dataset.hovered) set(dd, false); });
    dd.addEventListener('focusout', (e) => { if (e.relatedTarget && !dd.contains(e.relatedTarget)) set(dd, false); });
  });
  document.addEventListener('click', () => dds.forEach((x) => set(x, false)));

  const menuButton = document.querySelector('.ch-menu-btn');
  const menu = document.getElementById('ch-menu');
  const setMenu = (open) => {
    menu.hidden = !open;
    menuButton.setAttribute('aria-expanded', String(open));
  };
  menuButton.addEventListener('click', () => setMenu(menu.hidden));
  menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    dds.forEach((x) => set(x, false));
    if (!menu.hidden) { setMenu(false); menuButton.focus(); }
  });
})();
