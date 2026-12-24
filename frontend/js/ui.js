// Small shared helpers: building page elements, icons and formatting.
import { language, t } from './i18n.js';

/**
 * Create an element. Text children are added as text, never as HTML, so nothing a
 * person types can run as code.
 */
export function h(tag, props = {}, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(props)) {
        if (value === undefined || value === null || value === false) continue;
        if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
        else if (key === 'class') el.className = value;
        else el.setAttribute(key, value === true ? '' : value);
    }
    el.append(...children.flat().filter(child => child !== null && child !== undefined && child !== false));
    return el;
}

// One icon set: 24 x 24 line drawings with the same stroke.
const ICONS = {
    route: '<circle cx="6" cy="19" r="3"/><circle cx="18" cy="5" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/>',
    pin: '<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    chart: '<path d="M5 20V11M12 20V4M19 20v-6"/>',
    swap: '<path d="M7 20V4M3 8l4-4 4 4M17 4v16M21 16l-4 4-4-4"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    send: '<path d="M12 19V5M5 12l7-7 7 7"/>',
    play: '<path d="M7 4l13 8-13 8z"/>',
    pause: '<path d="M8 5v14M16 5v14"/>',
    previous: '<path d="M18 19l-9-7 9-7zM6 5v14"/>',
    next: '<path d="M6 5l9 7-9 7zM18 5v14"/>',
    close: '<path d="M6 6l12 12M18 6L6 18"/>',
    layers: '<path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5"/>',
    share: '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.600 13.500l6.800 4M15.400 6.500l-6.800 4"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    mic: '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4"/>',
    stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    barrier: '<path d="M3 8h18v6H3zM6 14v6M18 14v6M8 8l-3 6M14 8l-3 6M20 8l-3 6"/>',
    arrow: '<path d="M4 12h16M13 5l7 7-7 7"/>',
    gate: '<path d="M4 21V6l8-3 8 3v15M9 21v-8h6v8M2 21h20"/>',
    office: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
    book: '<path d="M4 19V5a2 2 0 0 1 2-2h14v18H6a2 2 0 0 1-2-2zm0 0a2 2 0 0 1 2-2h14"/>',
    school: '<path d="M2 9l10-5 10 5-10 5zM6 11.5V17c3 2.5 9 2.5 12 0v-5.5"/>',
    stage: '<rect x="3" y="4" width="18" height="12" rx="1"/><path d="M12 16v5M8 21h8"/>',
    food: '<path d="M6 3v6a2.5 2.5 0 0 0 5 0V3M8.5 11.500V21M18 21V3c-2.5 1.5-3.5 4-3.5 7v3H18"/>',
    medical: '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
    bed: '<path d="M3 19V5M3 16h18M21 19v-6a3 3 0 0 0-3-3h-7v6M7 12h.01"/>',
    ball: '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.600c4 3 4 9.8 0 12.800M18.4 5.600c-4 3-4 9.8 0 12.8"/>',
};

export function icon(name, extraClass = '') {
    const holder = document.createElement('template');
    // Safe: the markup comes only from the fixed list above.
    holder.innerHTML = `<svg class="icon ${extraClass}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;
    return holder.content.firstChild;
}

export function fillIcons(root = document) {
    root.querySelectorAll('[data-icon]').forEach(el => el.prepend(icon(el.dataset.icon)));
}

const BY_NAME = { 'Library': 'book', 'Auditorium': 'stage', 'Canteen': 'food', 'Medical Center': 'medical' };
const BY_TYPE = { Entry: 'gate', Admin: 'office', Academic: 'school', Residential: 'bed', Sports: 'ball' };
export const placeIcon = (name, type) => BY_NAME[name] || BY_TYPE[type] || 'pin';

export const minutes = time => t('minutes', { n: Math.max(1, Math.round(time)) });

/** A row of radio buttons that looks like one switch. Arrow keys work by default. */
export function segmented(container, name, choices, selected, onChange) {
    container.replaceChildren(...choices.map(([value, label]) => h('label', {},
        h('input', { type: 'radio', name, value, checked: value === selected, onchange: () => onChange(value) }),
        h('span', {}, label))));
}

/** Ask the server for JSON in the page's language. Every failure becomes one readable message. */
export async function getJSON(url, options) {
    let response;
    try {
        response = await fetch(`${url}${url.includes('?') ? '&' : '?'}lang=${language}`, options);
    } catch {
        throw new Error(t('offline'));
    }
    const data = await response.json().catch(() => null);
    if (!response.ok || !data) throw new Error(data?.error || t('server_error'));
    return data;
}
