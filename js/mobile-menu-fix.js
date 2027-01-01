/* Mobile navigation for the Webflow export (data-collapse="medium"). */
(function () {
  'use strict';
  var breakpoint = 991;
  var menu = document.querySelector('.nav_menu');
  var button = document.querySelector('.w-nav-button');
  if (!menu || !button || button.dataset.kpiMenuBound) return;
  button.dataset.kpiMenuBound = 'true';
  var inner = menu.querySelector('.nav_inner') || menu;
  var open = false;
  function mobile() { return window.innerWidth <= breakpoint; }
  function render() {
    if (!mobile()) {
      open = false;
      menu.style.removeProperty('height');
      menu.style.removeProperty('transition');
      menu.removeAttribute('data-open');
    } else {
      menu.style.transition = 'height .32s ease';
      menu.style.setProperty('height', open ? inner.scrollHeight + 'px' : '0px');
      menu.setAttribute('data-open', String(open));
    }
    button.classList.toggle('w--open', open);
    button.setAttribute('aria-expanded', String(open));
  }
  function setOpen(value) { open = value; render(); }
  button.setAttribute('role', 'button');
  button.setAttribute('aria-label', 'Menu');
  button.setAttribute('aria-controls', menu.id);
  button.setAttribute('tabindex', '0');
  button.addEventListener('click', function (event) {
    if (!mobile()) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    setOpen(!open);
  }, true);
  button.addEventListener('keydown', function (event) {
    if (!mobile() || (event.key !== 'Enter' && event.key !== ' ')) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    setOpen(!open);
  }, true);
  menu.addEventListener('click', function (event) {
    if (mobile() && event.target.closest('a')) setOpen(false);
  }, true);
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && open) {
      setOpen(false);
      button.focus();
    }
  });
  window.addEventListener('resize', render);
  render();
})();
