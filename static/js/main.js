const menuButton = document.querySelector('.mobile-menu');
const nav = document.querySelector('.main-nav');
if (menuButton && nav) {
  menuButton.addEventListener('click', () => {
    const open = nav.classList.toggle('nav-open');
    menuButton.setAttribute('aria-expanded', String(open));
  });
}
document.querySelectorAll('input[type="file"]').forEach(input => {
  input.addEventListener('change', () => {
    const label = input.closest('.upload-box');
    const small = label && label.querySelector('small');
    if (small && input.files.length) small.textContent = `${input.files.length} file(s) selected`;
  });
});