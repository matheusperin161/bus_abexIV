// ui_components.js
// Universal JS for Modals, Sidebar, Notifications Toggle, Admin Check, and Balance Updates

// Inject animation keyframes if not present
(function injectStyles() {
    if (document.getElementById('ui-components-styles')) return;
    const style = document.createElement('style');
    style.id = 'ui-components-styles';
    style.textContent = `
        @keyframes slideInRightToast {
            from { opacity: 0; transform: translateX(100px); }
            to   { opacity: 1; transform: translateX(0); }
        }
        @keyframes fadeOutToast {
            from { opacity: 1; transform: translateX(0); }
            to   { opacity: 0; transform: translateX(100px); }
        }
    `;
    document.head.appendChild(style);
})();

/**
 * Global logout — called by any sidebar "Sair" link across all pages
 */
async function logout() {
    try {
        await fetch('/api/logout', { method: 'POST', credentials: 'include' });
    } catch (e) {
        console.warn('Logout request failed, redirecting anyway.', e);
    } finally {
        sessionStorage.removeItem('buzz_user_profile');  // clear profile cache
        window.location.href = '/login.html';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // 1. Sidebar Toggle Logic
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const menuToggle = document.getElementById('menuToggle');

    if (menuToggle && sidebar && overlay) {
        menuToggle.addEventListener('click', () => {
            sidebar.classList.add('open');
            overlay.classList.add('active');
        });

        overlay.addEventListener('click', () => {
            sidebar.classList.remove('open');
            overlay.classList.remove('active');
        });
    }

    // 2. Notification Dropdown Logic
    const notifBtn = document.getElementById('notificationButton');
    const notifDropdown = document.getElementById('notificationDropdown');

    if (notifBtn && notifDropdown) {
        notifBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            notifDropdown.classList.toggle('hidden');
        });
        document.addEventListener('click', (e) => {
            if (!notifBtn.contains(e.target) && !notifDropdown.contains(e.target)) {
                notifDropdown.classList.add('hidden');
            }
        });
    }

    // 3. Recharge History Modal Logic
    const historyBtn = document.getElementById('sidebarRechargeHistory');
    const modal = document.getElementById('rechargeHistoryModal');
    const closeBtn = document.getElementById('closeRechargeHistory');

    if (historyBtn && modal && closeBtn) {
        historyBtn.addEventListener('click', (e) => {
            e.preventDefault();
            modal.classList.add('active');
            loadRechargeHistory();
        });
        closeBtn.addEventListener('click', () => {
            modal.classList.remove('active');
        });
        modal.addEventListener('click', (e) => {
            if (e.target === modal) modal.classList.remove('active');
        });
    }

    // 4. Global: Load user session to control sidebar visibility
    loadUserSession();

    // 5. Global: Update balance display on any page that has #cardBalance
    loadGlobalBalance();

    // 6. Show recharge history link if user has done recharges
    checkRechargeHistoryVisibility();

    // 7. Listen for recharge events from other tabs
    window.addEventListener('storage', (e) => {
        if (e.key === 'recharge_completed' || e.key === 'mock_recharge_history') {
            loadGlobalBalance();
            checkRechargeHistoryVisibility();
        }
    });

    // 8. Show recharge notification if redirected from successful recharge
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('recharge') === 'success') {
        showGlobalNotification('Recarga realizada com sucesso!', 'success');
        window.history.replaceState({}, document.title, window.location.pathname);
        setTimeout(loadGlobalBalance, 500);
    }
});

/**
 * Load user session data — uses sessionStorage cache (60s TTL) to avoid
 * repeated /api/profile calls on every page navigation.
 */
async function loadUserSession() {
    const CACHE_KEY = 'buzz_user_profile';
    const CACHE_TTL = 60_000; // 60 seconds

    // Try cache first
    try {
        const cached = sessionStorage.getItem(CACHE_KEY);
        if (cached) {
            const { data, timestamp } = JSON.parse(cached);
            if (Date.now() - timestamp < CACHE_TTL) {
                applyUserSession(data);
                return;
            }
        }
    } catch (_) { /* ignore parse errors */ }

    // Fetch fresh data
    try {
        const response = await fetch('/api/profile', { method: 'GET', credentials: 'include' });
        if (!response.ok) return;

        const user = await response.json();

        // Store in cache
        sessionStorage.setItem(CACHE_KEY, JSON.stringify({ data: user, timestamp: Date.now() }));

        applyUserSession(user);
    } catch (e) {
        console.error('ui_components: loadUserSession error', e);
    }
}

/**
 * Apply session data to the DOM (admin links, username, etc.)
 */
function applyUserSession(user) {
    if (user.role === 'admin') {
        const driversEl = document.getElementById('sidebarDrivers');
        const fleetEl = document.getElementById('sidebarFleet');
        const adminCards = document.getElementById('adminCards');
        if (driversEl) driversEl.classList.remove('hidden');
        if (fleetEl) fleetEl.classList.remove('hidden');
        if (adminCards) adminCards.classList.remove('hidden');
    }
    const userNameEl = document.getElementById('headerUserName');
    if (userNameEl) userNameEl.textContent = user.username;
}

/**
 * Load and display user balance — works on any page with #cardBalance element
 */
async function loadGlobalBalance() {
    const balanceEl = document.getElementById('cardBalance') || document.getElementById('currentBalance');
    if (!balanceEl) return;

    try {
        const response = await fetch('/api/balance', { method: 'GET', credentials: 'include' });
        if (response.ok) {
            const data = await response.json();
            const formatted = `R$ ${parseFloat(data.balance).toFixed(2).replace('.', ',')}`;
            balanceEl.textContent = formatted;

            // Low balance warning
            if (parseFloat(data.balance) < 10) {
                showGlobalNotification('Saldo baixo! Considere fazer uma recarga.', 'warning');
            }
        }
    } catch (e) {
        console.error('ui_components: loadGlobalBalance error', e);
    }
}

/**
 * Show/hide the sidebar recharge history link
 */
function checkRechargeHistoryVisibility() {
    const historyBtn = document.getElementById('sidebarRechargeHistory');
    if (!historyBtn) return;
    const history = JSON.parse(localStorage.getItem('mock_recharge_history') || '[]');
    if (history.length > 0) {
        historyBtn.classList.remove('hidden');
    }
}

/**
 * Show a toast-style global notification
 */
function showGlobalNotification(message, type = 'success') {
    const colors = {
        success: 'background:#d1fae5;border-color:#10b981;color:#065f46;',
        warning: 'background:#fef3c7;border-color:#f59e0b;color:#92400e;',
        error: 'background:#fee2e2;border-color:#ef4444;color:#991b1b;',
    };
    const icons = { success: '✓', warning: '⚠', error: '✕' };
    const colorStyle = colors[type] || colors.success;
    const icon = icons[type] || '✓';

    const notifEl = document.createElement('div');
    notifEl.style.cssText = `
        position: fixed; top: 20px; right: 20px; z-index: 99999;
        border-left: 4px solid; border-radius: 12px; padding: 14px 18px;
        display: flex; align-items: center; gap: 12px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.18);
        max-width: 380px; font-family: Inter, sans-serif;
        animation: slideInRightToast 0.4s ease-out;
        ${colorStyle}
    `;
    notifEl.innerHTML = `
        <span style="font-size:20px;font-weight:bold;flex-shrink:0">${icon}</span>
        <span style="font-size:14px;font-weight:600;flex:1">${message}</span>
        <button onclick="this.parentElement.remove()" style="background:none;border:none;cursor:pointer;font-size:18px;opacity:0.6;padding:0;line-height:1">&times;</button>
    `;
    document.body.appendChild(notifEl);

    setTimeout(() => {
        notifEl.style.animation = 'fadeOutToast 0.4s ease-in forwards';
        setTimeout(() => notifEl.remove(), 400);
    }, 6000);
}

/**
 * Populate the Recharge History modal list
 */
function loadRechargeHistory() {
    const list = document.getElementById('rechargeHistoryList');
    if (!list) return;

    const history = JSON.parse(localStorage.getItem('mock_recharge_history') || '[]');

    if (history.length === 0) {
        list.innerHTML = `
            <div class="text-center py-8">
                <i data-feather="inbox" class="w-12 h-12 text-gray-400 mx-auto mb-3"></i>
                <p class="text-gray-500 dark:text-gray-400">Nenhuma recarga encontrada</p>
            </div>
        `;
        if (typeof feather !== 'undefined') feather.replace();
        return;
    }

    list.innerHTML = history.map(item => `
        <div class="recharge-item flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition">
            <div class="flex items-center gap-4">
                <div class="w-10 h-10 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center text-green-600 dark:text-green-400">
                    <i data-feather="dollar-sign" class="w-5 h-5"></i>
                </div>
                <div>
                    <p class="font-bold text-gray-900 dark:text-white">R$ ${parseFloat(item.amount).toFixed(2).replace('.', ',')}</p>
                    <p class="text-xs text-gray-500 dark:text-gray-400">${new Date(item.created_at).toLocaleString('pt-BR')}</p>
                </div>
            </div>
            <div class="text-right">
                <span class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-300">
                    Concluído
                </span>
                <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 mt-1 capitalize">${item.payment_method}</p>
            </div>
        </div>
    `).join('');

    if (typeof feather !== 'undefined') feather.replace();
}
