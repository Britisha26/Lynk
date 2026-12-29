// Keep the reader's place when a like or follow reloads the page.
const key = 'lynk-scroll';
const saved = JSON.parse(sessionStorage.getItem(key) || 'null');
sessionStorage.removeItem(key);
if (saved && saved.path === location.pathname + location.search) scrollTo(0, saved.y);
document.querySelectorAll('form[data-keep-scroll]').forEach((form) => {
    form.addEventListener('submit', () => {
        sessionStorage.setItem(key, JSON.stringify({ path: location.pathname + location.search, y: scrollY }));
    });
});
