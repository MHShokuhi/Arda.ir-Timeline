(function () {
  'use strict';

  var backTop = document.querySelector('.js-cd-top');
  if (!backTop) return;

  // scroll (in pixels) after which the "back to top" link is shown / faded out
  var offset = 300,
    offsetOpacity = 1200,
    ticking = false;

  function checkBackToTop() {
    var windowTop = window.scrollY || document.documentElement.scrollTop;
    backTop.classList.toggle('cd-top--show', windowTop > offset);
    backTop.classList.toggle('cd-top--fade-out', windowTop > offsetOpacity);
    ticking = false;
  }

  window.addEventListener('scroll', function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(checkBackToTop);
    }
  }, { passive: true });

  checkBackToTop();

  // native smooth scroll (disabled for reduced-motion users), no custom easing
  backTop.addEventListener('click', function (event) {
    event.preventDefault();
    var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if ('scrollBehavior' in document.documentElement.style) {
      window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    } else {
      window.scrollTo(0, 0);
    }
    var heading = document.querySelector('h1');
    if (heading) heading.focus({ preventScroll: true });
  });
})();
