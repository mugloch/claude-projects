/*
  Click-to-enlarge for images.
  Any image wrapped in <a class="zoom" href="big-image.jpg"> opens in an overlay.
  The caption comes from the image's <figcaption>, if it has one.
  Inside the overlay: ← / → step through the images on the page, Esc or a click outside closes it.
  Without JavaScript the link simply opens the image on its own.
*/
(() => {
  const links = [...document.querySelectorAll('a.zoom')];
  if (!links.length || typeof HTMLDialogElement !== 'function') return;

  const dlg = document.createElement('dialog');
  dlg.className = 'lightbox';
  dlg.setAttribute('aria-label', 'Enlarged image');
  dlg.innerHTML = `
    <figure>
      <img alt="">
      <figcaption></figcaption>
    </figure>
    <div class="lightbox-bar">
      <button type="button" class="lb-prev" aria-label="Previous image">←</button>
      <span class="lb-count"></span>
      <button type="button" class="lb-next" aria-label="Next image">→</button>
      <button type="button" class="lb-close" aria-label="Close">Close ✕</button>
    </div>`;
  document.body.appendChild(dlg);

  const img = dlg.querySelector('img');
  const cap = dlg.querySelector('figcaption');
  const count = dlg.querySelector('.lb-count');
  let index = 0;

  function show(i) {
    index = (i + links.length) % links.length;
    const a = links[index];
    const thumb = a.querySelector('img');
    img.src = a.getAttribute('href');
    img.alt = thumb ? thumb.alt : '';
    const fc = a.closest('figure')?.querySelector('figcaption');
    cap.innerHTML = fc ? fc.innerHTML : '';
    cap.hidden = !fc;
    count.textContent = links.length > 1 ? `${index + 1} / ${links.length}` : '';
    dlg.querySelector('.lb-prev').hidden = dlg.querySelector('.lb-next').hidden = links.length < 2;
  }

  links.forEach((a, i) => a.addEventListener('click', e => {
    e.preventDefault();
    show(i);
    dlg.showModal();
  }));
  dlg.querySelector('.lb-prev').addEventListener('click', () => show(index - 1));
  dlg.querySelector('.lb-next').addEventListener('click', () => show(index + 1));
  dlg.querySelector('.lb-close').addEventListener('click', () => dlg.close());
  // a click on the dark area around the picture closes it
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });
  dlg.addEventListener('close', () => { img.removeAttribute('src'); links[index].focus(); });
})();
