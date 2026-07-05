const APP = {
  getUsers() { return JSON.parse(localStorage.getItem('rh_users') || '[]'); },
  setUsers(u) { localStorage.setItem('rh_users', JSON.stringify(u)); },
  getCurrent() { return JSON.parse(localStorage.getItem('rh_current') || 'null'); },
  setCurrent(u) { localStorage.setItem('rh_current', JSON.stringify(u)); },
  clearCurrent() { localStorage.removeItem('rh_current'); },
  getEstimates() { return JSON.parse(localStorage.getItem('rh_estimates') || '[]'); },
  setEstimates(p) { localStorage.setItem('rh_estimates', JSON.stringify(p)); },
  isLoggedIn() { return this.getCurrent() !== null; },
  isAdmin() { const u = this.getCurrent(); return u && u.role === 'admin'; },
  requireAuth() { if (!this.isLoggedIn()) { window.location.href = 'login.html'; return false; } return true; },
  requireAdmin() { if (!this.requireAuth()) return false; if (!this.isAdmin()) { alert('Admin access required'); window.location.href = 'dashboard.html'; return false; } return true; },
  showAlert(msg, type) { const d = document.createElement('div'); d.className = 'alert alert-'+type; d.textContent = msg; const c = document.querySelector('.container'); if (c) { c.prepend(d); setTimeout(() => d.remove(), 5000); } },
  formatDate(d) { return new Date(d).toLocaleDateString('en-US', {year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'}); },
  generateId() { return Date.now().toString(36) + Math.random().toString(36).slice(2,6); },
  formatPrice(n) { return '$' + Number(n).toLocaleString('en-US'); }
};

document.addEventListener('DOMContentLoaded', () => {
  const user = APP.getCurrent();
  const navLinks = document.getElementById('navLinks');
  const userMenu = document.getElementById('userMenu');
  if (navLinks && userMenu) {
    if (user) {
      navLinks.innerHTML = `
        <a href="dashboard.html" class="${location.pathname.includes('dashboard')?'active':''}">&#x1F4CA; Dashboard</a>
        <a href="predict.html" class="${location.pathname.includes('predict')?'active':''}">&#x1F3E0; Estimate</a>
        <a href="history.html" class="${location.pathname.includes('history')?'active':''}">&#x1F4CB; History</a>
        ${user.role === 'admin' ? `<a href="admin.html" class="${location.pathname.includes('admin')?'active':''}">&#x1F6E1;&#xFE0F; Admin</a>` : ''}
      `;
      userMenu.innerHTML = `
        <span style="color:#8b949e;font-size:0.85rem;">&#x1F464; ${user.username}${user.role === 'admin' ? ' <span class="badge badge-warning">Admin</span>' : ''}</span>
        <a href="#" onclick="APP.clearCurrent();location.href='login.html';return false;" class="btn btn-sm btn-outline">Logout</a>
      `;
    } else {
      navLinks.innerHTML = '';
      userMenu.innerHTML = `<a href="login.html" class="btn btn-sm btn-outline">Login</a>`;
    }
  }
});
