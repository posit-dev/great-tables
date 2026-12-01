/**
 * Navbar Widget Collector for Great Docs
 *
 * Consolidates all right-side navbar widgets (dark-mode toggle, keyboard
 * shortcuts button, repository icon/widget, and search) into a single flex
 * container (#gd-navbar-widgets) placed inside .quarto-navbar-tools.
 *
 * This guarantees uniform spacing (via CSS gap) and a predictable order
 * regardless of which widgets are enabled or the order scripts execute.
 *
 * Must be loaded AFTER the individual widget scripts (dark-mode-toggle.js,
 * keyboard-nav.js, repository-widget.js) and is included unconditionally.
 */
(function () {
    'use strict';

    function ensureWrapper(containerFluid) {
        var wrapper = document.getElementById('gd-navbar-widgets');
        if (wrapper) return wrapper;

        wrapper = document.createElement('div');
        wrapper.id = 'gd-navbar-widgets';

        var tools = containerFluid.querySelector('.quarto-navbar-tools');
        if (tools) {
            tools.appendChild(wrapper);
        } else {
            containerFluid.appendChild(wrapper);
        }

        return wrapper;
    }

    function moveToWrapper(wrapper, el) {
        if (!el || wrapper.contains(el)) return;
        wrapper.appendChild(el);
    }

    // A navbar from `quarto.website` can hold other icon-only items, so the build
    // then names the repository icon's address in a meta tag, empty when the
    // navbar has no repository icon. Otherwise the only icon-only item is it.
    function repositoryIcon(containerFluid) {
        var items = containerFluid.querySelectorAll('#navbarCollapse .nav-item.compact');
        var marker = document.querySelector('meta[name="gd-repository-icon"]');
        if (!marker) return items[0] || null;
        if (!marker.content) return null;
        for (var i = 0; i < items.length; i++) {
            var link = items[i].querySelector('.nav-link');
            if (link && link.getAttribute('href') === marker.content) return items[i];
        }
        return null;
    }

    function collect() {
        var containerFluid = document.querySelector('.navbar .container-fluid');
        if (!containerFluid) return;

        var wrapper = ensureWrapper(containerFluid);

        // 1. Dark-mode toggle (unwrap from its <li>)
        var toggleContainer = document.getElementById('dark-mode-toggle-container');
        if (toggleContainer) {
            var li = toggleContainer.closest('li.nav-item');
            moveToWrapper(wrapper, toggleContainer);
            if (li && !li.hasChildNodes()) li.remove();
        }

        // 2. Keyboard shortcuts button (unwrap from its <li>)
        var kbContainer = document.getElementById('gd-keyboard-btn-container');
        if (kbContainer) {
            var kbLi = kbContainer.closest('li.nav-item');
            moveToWrapper(wrapper, kbContainer);
            if (kbLi && !kbLi.hasChildNodes()) kbLi.remove();
        }

        // 3. Repository icon — compact nav-item (unwrap the <a> from its <li>)
        var compactItem = repositoryIcon(containerFluid);
        if (compactItem) {
            var link = compactItem.querySelector('.nav-link');
            if (link) {
                link.classList.add('gd-navbar-icon');
                moveToWrapper(wrapper, link);
                compactItem.remove();
            }
        }

        // 4. Repository widget — #repository-widget (unwrap from its <li>)
        var repoWidget = document.getElementById('repository-widget');
        if (repoWidget) {
            var repoLi = repoWidget.closest('li.nav-item');
            moveToWrapper(wrapper, repoWidget);
            if (repoLi && !repoLi.hasChildNodes()) repoLi.remove();
        }

        // 4b. Version selector — #gd-version-selector
        var vsWidget = document.getElementById('gd-version-selector');
        if (vsWidget) {
            moveToWrapper(wrapper, vsWidget);
        }

        // 5. Search button
        var search = document.getElementById('quarto-search');
        if (search) moveToWrapper(wrapper, search);

        // Clean up the now-empty ul.ms-auto. An icon-only item has no text
        // but is not empty: a `quarto.website` navbar may put one there.
        var msAuto = containerFluid.querySelector(
            '#navbarCollapse .navbar-nav.ms-auto'
        );
        if (msAuto) {
            Array.prototype.forEach.call(
                msAuto.querySelectorAll('li.nav-item'),
                function (li) {
                    if (
                        !li.textContent.trim() &&
                        !li.querySelector('button, input, img, svg, i.bi')
                    ) {
                        li.remove();
                    }
                }
            );
            if (msAuto.children.length === 0) msAuto.remove();
        }
    }

    function init() {
        collect();

        // Re-collect when widgets are injected after DOMContentLoaded
        var scheduled = false;
        function scheduleCollect() {
            if (scheduled) return;
            scheduled = true;
            requestAnimationFrame(function () {
                scheduled = false;
                collect();
            });
        }

        var navbarCollapse = document.getElementById('navbarCollapse');
        if (navbarCollapse) {
            var observer = new MutationObserver(scheduleCollect);
            observer.observe(navbarCollapse, { childList: true, subtree: true });
        }

        // Also watch container-fluid for widgets appended outside navbarCollapse
        // (e.g. version selector)
        var containerFluid = document.querySelector('.navbar .container-fluid');
        if (containerFluid) {
            var cfObserver = new MutationObserver(scheduleCollect);
            cfObserver.observe(containerFluid, { childList: true });
        }

        window.addEventListener('load', scheduleCollect, { once: true });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();

/**
 * Mobile sidebar toggle → menu overlay redirect.
 *
 * On mobile (< 992px) the sidebar toggle button in the Title Bar
 * (.quarto-btn-toggle) opens the polished menu overlay (same as the
 * 'm'/'n' keyboard shortcut) instead of Bootstrap's collapse sidebar.
 * This gives a smooth fade-in/slide, rounded card, backdrop blur, and
 * auto-scroll to the current page — matching the desktop overlay UX.
 */
(function () {
  "use strict";

  var mql = window.matchMedia("(max-width: 991.98px)");

  function intercept(e) {
    if (!mql.matches) return;           // desktop — let Bootstrap handle it
    if (!window.__gdMenu) return;       // keyboard-nav.js not loaded yet

    // Stop Bootstrap collapse and Quarto headroom toggle
    e.preventDefault();
    e.stopPropagation();

    if (window.__gdMenu.isOpen()) {
      window.__gdMenu.hide();
    } else {
      window.__gdMenu.show();
    }
  }

  function attach() {
    // The secondary-nav has two clickable elements: the <button> and
    // the <a> that wraps the title text.  Intercept both.
    var targets = document.querySelectorAll(
      ".quarto-secondary-nav .quarto-btn-toggle, " +
      ".quarto-secondary-nav a[data-bs-toggle='collapse']"
    );
    targets.forEach(function (el) {
      el.addEventListener("click", intercept, /* capture */ true);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", attach);
  } else {
    attach();
  }
})();

/**
 * Responsive mobile brand-title sizing.
 *
 * On mobile (< 992px) a text display name shares one centered row. Rather
 * than truncate as soon as it is a little long, we step the font size down
 * through a few set sizes until the name fits the available width, and only
 * fall back to the CSS ellipsis (great-docs.scss) when even the smallest
 * step overflows. Short names keep the full default size; logo brands have
 * no .navbar-title and are left untouched. Desktop always uses the default.
 */
(function () {
  "use strict";

  var mql = window.matchMedia("(max-width: 991.98px)");
  // Largest → smallest; the floor (0.68) keeps the name readable before the
  // ellipsis takes over.
  var RATIOS = [1, 0.92, 0.84, 0.76, 0.68];

  function fit() {
    var title = document.querySelector(".navbar-title");
    if (!title) return;

    title.style.fontSize = ""; // reset to the CSS default
    if (!mql.matches) return; // desktop — keep the default size
    if (title.scrollWidth <= title.clientWidth) return; // fits at full size

    var base = parseFloat(getComputedStyle(title).fontSize);
    if (!base) return;

    // Step down until it fits; if none do, the smallest size stays and the
    // CSS `text-overflow: ellipsis` truncates as a last resort.
    for (var i = 1; i < RATIOS.length; i++) {
      title.style.fontSize = base * RATIOS[i] + "px";
      if (title.scrollWidth <= title.clientWidth) return;
    }
  }

  var raf;
  function schedule() {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(fit);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", fit);
  } else {
    fit();
  }
  window.addEventListener("load", fit, { once: true });
  window.addEventListener("resize", schedule);
  window.addEventListener("orientationchange", schedule);
  mql.addEventListener("change", schedule);

  // Re-fit once web fonts settle (metrics can change after swap).
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(fit);
  }
})();

/**
 * Add a release tooltip to a navbar with only a logo.
 *
 * Quarto cannot add attributes to the logo link, so the build passes the
 * tooltip HTML in a header meta tag. This script copies it onto the link,
 * where `tooltips.js` turns it into a Tippy tooltip.
 */
(function () {
  "use strict";

  var meta = document.querySelector('meta[name="gd-logo-tooltip"]');
  var logo = document.querySelector(".navbar-brand-logo");
  if (meta && logo && !logo.hasAttribute("data-tippy-content")) {
    logo.setAttribute("data-tippy-content", meta.content);
  }
})();
