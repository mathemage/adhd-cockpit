if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/static/sw.js', {scope: '/'})
      .then(reg => console.log('SW registered', reg.scope))
      .catch(err => console.error('SW registration failed', err));
  });
}

window.addEventListener('online', () => showToast('Back online', 'success'));
window.addEventListener('offline', () => showToast('You are offline. Data sync paused.', 'warning'));

function showToast(message, type) {
  const toast = document.createElement('div');
  toast.className = `toast-notification toast-${type}`;
  toast.textContent = message;
  toast.style.cssText = 'position:fixed;bottom:80px;left:50%;transform:translateX(-50%);background:#333;color:#fff;padding:10px 20px;border-radius:8px;z-index:9999;';
  if (type === 'warning') toast.style.background = '#ff9800';
  if (type === 'success') toast.style.background = '#4caf50';
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}
