/* Jelajah Solo -- interaksi kecil */
document.addEventListener('DOMContentLoaded', function () {
  const nav = document.querySelector('.navbar-jelajah');

  const updateNav = function () {
    if (!nav) return;
    if (window.scrollY > 10) {
      nav.classList.add('navbar-scrolled');
    } else {
      nav.classList.remove('navbar-scrolled');
    }
  };

  window.addEventListener('scroll', updateNav, { passive: true });
  updateNav();
});
