'use strict';

// Redireciona os links compartilhados antes de a ficha ganhar uma página própria.
function openPreviousFormLink() {
  if (location.hash === '#anamnese') {
    location.replace(new URL('ficha/', location.href));
  }
}
window.addEventListener('hashchange', openPreviousFormLink);
openPreviousFormLink();
