// GitHub Pages cannot send frame-ancestors, so refuse to render inside a frame.
if (window.top !== window.self) {
  document.documentElement.hidden = true;
}
