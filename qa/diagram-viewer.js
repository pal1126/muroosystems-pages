// Keep the original diagrams and their descriptions available without JavaScript.
if (typeof HTMLDialogElement !== "undefined") {
  const ja = document.documentElement.lang === 'ja';
  const text = (jp, en) => ja ? jp : en;
  const figures = document.querySelectorAll('main figure:is(.sl-wms-diagram,.trade-hero-diagram,.unyu-flow,.syukka-system-figure,.fremes-hero-visual)');
  for (const figure of figures) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'diagram-open';
    button.textContent = text('＋ 図を拡大', '＋ Enlarge diagram');
    button.setAttribute('aria-haspopup', 'dialog');
    button.addEventListener('click', () => {
      const original = [...figure.querySelectorAll('img')].find(img => img.clientWidth);
      if (!original) return;
      const dialog = document.createElement('dialog');
      dialog.className = 'diagram-viewer';
      dialog.setAttribute('aria-label', text('図の拡大表示', 'Diagram viewer'));
      const toolbar = document.createElement('div');
      const viewport = document.createElement('div');
      viewport.className = 'diagram-scroll';
      viewport.tabIndex = 0;
      const image = new Image();
      image.alt = original.alt;
      image.src = original.currentSrc || original.src;
      viewport.append(image);
      function action(label, handler) {
        const control = document.createElement('button');
        control.type = 'button';
        control.textContent = label;
        control.onclick = handler;
        toolbar.append(control);
        return control;
      }
      const zoom = action(text('全体を表示', 'Fit width'), () => {
        const fit = viewport.classList.toggle('fit');
        zoom.textContent = fit ? text('拡大', 'Enlarge') : text('全体を表示', 'Fit width');
      });
      action(text('閉じる ×', 'Close ×'), () => dialog.close());
      dialog.append(toolbar, viewport);
      document.body.append(dialog);
      dialog.onclose = () => { dialog.remove(); button.focus({preventScroll:true}); };
      dialog.showModal();
      viewport.focus();
    });
    const caption = figure.querySelector('figcaption');
    if (caption) caption.before(button);
    else figure.append(button);
  }
}
