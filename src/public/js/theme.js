/**
 * BuzzApp — Sistema de Tema Centralizado
 * Inclua este script em todas as páginas HTML.
 */
(function () {
  'use strict';

  // Aplicar tema IMEDIATAMENTE (antes do DOM carregar) para evitar flash
  const saved = localStorage.getItem('theme');
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const isDark = saved === 'dark' || (saved === null && prefersDark);

  if (isDark) {
    document.documentElement.classList.add('dark');
    document.documentElement.classList.remove('light');
  } else {
    document.documentElement.classList.remove('dark');
    document.documentElement.classList.add('light');
  }

  // Quando o DOM estiver pronto, configurar o botão de toggle
  document.addEventListener('DOMContentLoaded', function () {
    const toggleBtn = document.getElementById('theme-toggle');
    if (!toggleBtn) return;

    let currentDark = document.documentElement.classList.contains('dark');
    updateToggleIcon(toggleBtn, currentDark);

    toggleBtn.addEventListener('click', function () {
      currentDark = !currentDark;
      applyTheme(currentDark);
      localStorage.setItem('theme', currentDark ? 'dark' : 'light');
      updateToggleIcon(toggleBtn, currentDark);
    });
  });

  function applyTheme(dark) {
    const html = document.documentElement;
    if (dark) {
      html.classList.add('dark');
      html.classList.remove('light');
    } else {
      html.classList.remove('dark');
      html.classList.add('light');
    }
    // Re-render feather icons se disponível
    if (typeof feather !== 'undefined') {
      feather.replace();
    }
  }

  function updateToggleIcon(btn, dark) {
    btn.innerHTML = dark
      ? '<i data-feather="sun" class="w-6 h-6"></i>'
      : '<i data-feather="moon" class="w-6 h-6"></i>';
    if (typeof feather !== 'undefined') {
      feather.replace();
    }
  }
})();
