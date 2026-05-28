// Highlight active sidebar link
document.querySelectorAll('.sidebar a').forEach(a => {
  if (a.getAttribute('href') === window.location.pathname) a.classList.add('active');
});
// Auto-dismiss flash messages
setTimeout(() => document.querySelectorAll('.flash').forEach(f => f.style.display='none'), 4000);
