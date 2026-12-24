// Connects the panel, map, chat, comparison and visualiser. The state lives here.
import { buildingCard, routeCard, showQR } from './cards.js';
import { Chat } from './chat.js';
import { comparison } from './compare.js';
import { LANGUAGES, language, t, translatePage } from './i18n.js';
import { CampusMap } from './map.js';
import { readLink, TripForm, tripQuery } from './trip.js';
import { fillIcons, getJSON, h, icon, segmented } from './ui.js';
import { Visualiser } from './visualiser.js';
import { setUpVoice } from './voice.js';

const $ = id => document.getElementById(id);
const mobile = matchMedia('(max-width: 820px)');

const ALGORITHMS = ['A*', 'UCS', 'BFS', 'DFS'];

// `stops` is the start, any stops on the way, and the destination, in walking order.
// `trip` is the last answer from the server. `shown` is 0 for its route, or the number of
// the other way on screen.
// WHY a Set for closed paths: the same path can never be in it twice, and "is it closed?"
// is one quick check for every line on the map.
const state = {
    stops: ['', ''], algorithm: 'A*', prefer: 'shortest', blocked: new Set(),
    trip: null, shown: 0, compareMode: 'trip', request: 0,
};
let campus = null; // what /locations returned
let map = null;    // stays null when the map library could not load

// --- Bottom sheet (mobile) ---------------------------------------------------

const SHEET = { peek: 122, half: 0.56, full: 0.92 };
const sheetHeight = name => (name === 'peek' ? SHEET.peek : Math.round(innerHeight * SHEET[name]));
let sheet = 'half';

function setSheet(name) {
    sheet = name;
    $('panel').style.setProperty('--sheet', `${sheetHeight(name)}px`);
    $('sheet-handle').setAttribute('aria-expanded', String(name !== 'peek'));
}

function setUpSheet() {
    const handle = $('sheet-handle');
    let drag = null;
    handle.addEventListener('pointerdown', event => {
        drag = { y: event.clientY, height: $('panel').offsetHeight, moved: false };
        handle.setPointerCapture(event.pointerId);
    });
    handle.addEventListener('pointermove', event => {
        if (!drag) return;
        const change = drag.y - event.clientY;
        if (Math.abs(change) > 6) drag.moved = true;
        if (!drag.moved) return;
        $('panel').classList.add('dragging');
        const height = Math.min(Math.max(drag.height + change, SHEET.peek), innerHeight * SHEET.full);
        $('panel').style.setProperty('--sheet', `${height}px`);
    });
    const end = () => {
        const height = $('panel').offsetHeight; // read before the animation is switched back on
        $('panel').classList.remove('dragging');
        if (drag?.moved) {
            setSheet(['peek', 'half', 'full'].reduce((a, b) =>
                (Math.abs(sheetHeight(a) - height) < Math.abs(sheetHeight(b) - height) ? a : b)));
            handle.dataset.dragged = 'yes'; // the click that follows a drag must not toggle
        }
        drag = null;
    };
    handle.addEventListener('pointerup', end);
    handle.addEventListener('pointercancel', end);
    handle.addEventListener('click', () => {
        if (handle.dataset.dragged) { delete handle.dataset.dragged; return; }
        setSheet({ peek: 'half', half: 'full', full: 'peek' }[sheet]);
    });
    addEventListener('resize', () => setSheet(sheet));
    setSheet('half');
}

/** Space the map must keep free, so a route is never hidden behind the sheet. */
function mapPadding() {
    let bottom = 40;
    if (visualiser?.isOpen) bottom = $('visualiser').offsetHeight + 40;
    else if (mobile.matches) bottom = Math.min(sheetHeight(sheet), innerHeight * 0.6) + 30;
    else if (!$('path-banner').hidden) bottom = $('path-banner').offsetHeight + 50;
    const top = mobile.matches && !$('path-banner').hidden ? 110 : 50; // on phones the banner is at the top
    // The right side also leaves room for building names.
    return { paddingTopLeft: [mobile.matches ? 40 : 70, top], paddingBottomRight: [mobile.matches ? 70 : 120, bottom] };
}

// --- Tabs and theme ------------------------------------------------------------

const TABS = ['route', 'chat', 'compare'];

function showTab(name, focus = false) {
    for (const tab of TABS) {
        const selected = tab === name;
        $(`tab-${tab}`).setAttribute('aria-selected', String(selected));
        $(`tab-${tab}`).tabIndex = selected ? 0 : -1;
        $(`view-${tab}`).hidden = !selected;
    }
    if (focus) $(`tab-${name}`).focus();
    if (mobile.matches && sheet === 'peek') setSheet('half');
    if (name === 'compare') loadComparison();
    if (name === 'chat') $('messages').scrollTop = $('messages').scrollHeight;
}

function setUpTabs() {
    TABS.forEach((name, i) => {
        $(`tab-${name}`).addEventListener('click', () => showTab(name));
        $(`tab-${name}`).addEventListener('keydown', event => {
            const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
            if (move) showTab(TABS[(i + move + TABS.length) % TABS.length], true);
        });
    });
}

function setUpTheme() {
    const button = $('theme-toggle');
    const draw = () => {
        const dark = document.documentElement.dataset.theme === 'dark';
        const label = t(dark ? 'to_light' : 'to_dark');
        button.replaceChildren(icon(dark ? 'sun' : 'moon'));
        button.setAttribute('aria-label', label);
        button.title = label;
    };
    button.addEventListener('click', () => {
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        localStorage.setItem('theme', next);
        draw();
    });
    draw();
}

/** Changing the language reloads the page. The trip travels in the address, so it is kept. */
function setUpLanguage() {
    $('language').replaceChildren(...LANGUAGES.map(([code, name]) => h('option', { value: code, selected: code === language }, name)));
    $('language').addEventListener('change', event => {
        localStorage.setItem('language', event.target.value);
        history.replaceState(null, '', `?${tripQuery(state)}`);
        location.reload();
    });
}

// --- Route -----------------------------------------------------------------------

function showError(message) {
    $('route-error').textContent = message || '';
    $('route-error').hidden = !message;
}

function toast(message) {
    $('toast').textContent = message;
    $('toast').hidden = false;
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => { $('toast').hidden = true; }, 6000);
}

const form = new TripForm(state, {
    onChange(what) {
        map?.setStops(state.stops);
        map?.setClosed(state.blocked);
        showError();
        // A new option or a newly closed path updates the route on screen straight away.
        if (what !== 'stops' && !form.problem() && (state.trip || what === 'paths')) findRoute(null, what !== 'paths');
        else clearRoute();
    },
    onNearest(need) {
        const [start] = state.stops;
        if (!start) return showError(t('need_start'));
        const query = tripQuery({ ...state, stops: [start, ''] });
        query.set('need', need);
        findRoute(`nearest?${query}`);
    },
    onMapMode: () => choosePaths(true),
});

function setStops(stops) {
    form.setStops(stops);
    map?.setStops(state.stops);
}

function setAlgorithm(name) {
    state.algorithm = name;
    document.querySelector(`#algorithm input[value="${name}"]`).checked = true;
    $('algorithm-hint').textContent = t(`hint_${name}`);
}

/** The old route no longer matches the form, so take it off the page. */
function clearRoute() {
    state.request++; // ignore any answer still on its way
    state.trip = null;
    visualiser.close();
    map?.clearRoute();
    $('route-result').replaceChildren(h('div', { class: 'empty' }, icon('route'), h('p', {}, t('empty_route'))));
}

/**
 * Ask the server for the trip in the form, or for another address such as the nearest search.
 * `scroll` is off while paths are being closed, so the list does not jump away.
 */
async function findRoute(url, scroll = true) {
    if (!url && form.problem()) return showError(form.problem());
    showError();
    const request = ++state.request;
    $('find').disabled = true;
    $('find').textContent = t('finding');
    $('route-result').replaceChildren(...['big', '', '', ''].map(size => h('div', { class: `skeleton ${size}` })));
    try {
        const trip = await getJSON(url || `find_path?${tripQuery(state)}`);
        if (request !== state.request) return; // a newer choice was made meanwhile
        const [start, ...rest] = trip.stops;
        const goal = rest.pop();
        chat.context = { intent: 'route', start, goal, via: rest, algorithm: trip.algorithm };
        setStops(trip.stops);
        showTrip(trip, 0, scroll);
    } catch (error) {
        if (request !== state.request) return;
        clearRoute();
        $('route-result').replaceChildren(h('p', { class: 'notice error', role: 'alert' }, error.message),
            h('div', { class: 'actions' }, h('button', { class: 'button', type: 'button', onclick: () => findRoute(url) }, t('retry'))));
        if (scroll) showResult();
    } finally {
        if (request === state.request || !state.trip) {
            $('find').disabled = false;
            $('find').textContent = t('find');
        }
    }
}

const shownRoute = () => (state.shown ? state.trip.alternatives[state.shown - 1] : state.trip);

/** The form fills most of the panel, so bring the answer into view. */
function showResult() {
    $('view-route').scrollTop = $('route-result').offsetTop - $('view-route').offsetTop;
}

/** Draw a trip from the form or the chat. `shown` picks one of its other ways. */
function showTrip(trip, shown = 0, scroll = true) {
    visualiser.close();
    state.trip = trip;
    state.shown = shown;
    showError();
    if (mobile.matches && sheet !== 'half' && !map?.choosingPaths) setSheet('half');
    map?.showRoute(shownRoute().path, { fit: !map.choosingPaths }); // hold still while paths are chosen
    $('route-result').replaceChildren(routeCard(trip, shown, campus, {
        onWay: way => showTrip(trip, way),
        onWatch: openVisualiser,
        onCompare: () => showTab('compare', true),
        onShare: share,
        onReplace(closed, instead) {
            setStops(state.stops.map(name => (name === closed ? instead : name)));
            findRoute();
        },
    }));
    if (scroll) showResult();
}

async function share() {
    const link = `${location.origin}${location.pathname}?${tripQuery(state)}`;
    // Phones have their own share menu; on a computer the link is copied.
    if (mobile.matches && navigator.share) {
        try {
            return await navigator.share({ title: 'BotBrain', url: link });
        } catch (error) {
            if (error.name === 'AbortError') return; // the person closed the menu
        }
    }
    try {
        await navigator.clipboard.writeText(link);
        toast(t('copied'));
    } catch {
        toast(t('copy_failed', { link }));
    }
}

function setUpRouteForm() {
    segmented($('algorithm'), 'algorithm', ALGORITHMS.map(name => [name, name]), state.algorithm, name => {
        setAlgorithm(name);
        if (state.trip) findRoute();
    });
    setAlgorithm(state.algorithm);
    $('route-form').addEventListener('submit', event => { event.preventDefault(); findRoute(); });
    $('paths-done').addEventListener('click', () => choosePaths(false));
}

// --- Buildings and closed paths on the map ------------------------------------------

/** What a building's popup shows, with buttons for what can be done from here. */
function cardFor(name) {
    const pick = change => () => {
        map.closePopup();
        const stops = [...state.stops];
        change(stops);
        setStops(stops);
        clearRoute();
        showError();
        showTab('route');
        if (!form.problem()) findRoute();
    };
    const actions = [
        [t('start_here'), pick(stops => { stops[0] = name; })],
        [t('go_here'), pick(stops => { stops[stops.length - 1] = name; }), true],
        [t('qr'), () => showQR(name, $('qr-dialog')).catch(error => toast(error.message))],
    ];
    if (!form.problem() && !state.stops.includes(name) && !$('add-stop').disabled) {
        actions.push([t('add_stop'), pick(stops => stops.splice(-1, 0, name))]);
    }
    return buildingCard(name, campus.building_info[name], campus.paths, actions);
}

function choosePaths(on) {
    if (!map) return toast(t('map_offline'));
    visualiser.close();
    map.choosePaths(on);
    $('path-banner').hidden = !on;
    if (mobile.matches) setSheet(on ? 'peek' : 'half');
    (on ? $('paths-done') : $('on-map')).focus({ preventScroll: true });
    if (on) map.fit();
}

// --- Visualiser --------------------------------------------------------------------

const visualiser = new Visualiser($('visualiser'), {
    onStep(step, done) {
        map?.setSearch(step);
        if (done) map?.showRoute(visualiser.route.path, { fit: false }); else map?.clearRoute();
    },
    onClose() {
        document.body.classList.remove('visualising');
        map?.setSearch(null);
        if (state.trip) map?.showRoute(shownRoute().path);
        document.querySelector('#route-actions button')?.focus({ preventScroll: true });
    },
});

/** Play the search for one part of the trip: from one stop to the next. */
function openVisualiser(part) {
    document.body.classList.add('visualising');
    visualiser.open(part, state.trip.unit);
    map?.fit(); // the search can reach any building, so show them all
}

// --- Comparison ----------------------------------------------------------------------

async function loadComparison() {
    const box = $('compare-result');
    const { compareMode } = state;
    if (compareMode === 'trip' && form.problem()) {
        return box.replaceChildren(h('div', { class: 'empty' }, icon('chart'),
            h('p', {}, t('compare_empty'))));
    }
    box.replaceChildren(...['big', '', '', '', ''].map(size => h('div', { class: `skeleton ${size}` })));
    // The sample trips use the same route type and closed paths, without the stops.
    const url = () => `compare?${tripQuery(state.compareMode === 'trip' ? state : { ...state, stops: ['', ''] })}`;
    const asked = url();
    try {
        const tables = await getJSON(asked);
        if (asked !== url()) return; // the trip was changed meanwhile
        box.replaceChildren(...tables.map(comparison));
    } catch (error) {
        box.replaceChildren(h('p', { class: 'notice error', role: 'alert' }, error.message),
            h('div', { class: 'actions' }, h('button', { class: 'button', type: 'button', onclick: loadComparison }, t('retry'))));
    }
}

function setUpComparison() {
    segmented($('compare-mode'), 'compare-mode', [['trip', t('my_trip')], ['samples', t('samples')]], state.compareMode, mode => {
        state.compareMode = mode;
        loadComparison();
    });
}

// --- Chat -------------------------------------------------------------------------------

const chat = new Chat({
    messages: $('messages'), form: $('chat-form'), input: $('chat-input'),
    settings: () => ({ prefer: state.prefer, blocked: [...state.blocked] }),
    onAnswer(data) {
        if (!campus) return;
        if (data.route) {
            setStops(data.route.stops);
            setAlgorithm(data.route.algorithm);
            form.setPrefer(data.route.prefer);
            state.request++; // an older answer for the form must not replace this one
            showTrip(data.route, data.selected || 0);
        } else if (data.place) {
            map?.focus(data.place);
        }
    },
});

// --- Start -------------------------------------------------------------------------------

function mapMessage(text, retry) {
    $('map-message').hidden = !text;
    $('map-message').replaceChildren(text || '', retry ? h('button', { class: 'button', type: 'button', onclick: retry }, t('retry')) : '');
}

async function loadCampus() {
    mapMessage(t('map_loading'));
    try {
        campus = await getJSON('locations');
    } catch (error) {
        return mapMessage(error.message, loadCampus);
    }
    const link = readLink(location.search, campus, ALGORITHMS);
    Object.assign(state, { stops: link.stops, prefer: link.prefer, blocked: link.blocked });
    if (link.at) state.stops[0] = link.at; // from a QR code: "you are here"
    setAlgorithm(link.algorithm);
    form.load(campus);
    if (state.blocked.size) $('options-box').open = true;
    clearRoute();
    if (window.L) {
        map = new CampusMap($('map'), {
            card: cardFor, padding: mapPadding,
            onOpen: () => { if (mobile.matches) setSheet('peek'); },
            onTogglePath: key => form.togglePath(key),
        });
        map.load(campus);
        map.setStops(state.stops);
        map.setClosed(state.blocked);
        mapMessage('');
        new ResizeObserver(() => map.resize()).observe($('map'));
    } else {
        mapMessage(t('map_offline'), () => location.reload());
    }
    if (!form.problem()) findRoute();
    else if (link.at) map?.focus(link.at);
}

translatePage();
fillIcons();
setUpLanguage();
setUpTheme();
setUpTabs();
setUpSheet();
setUpRouteForm();
setUpComparison();
setUpVoice($('voice'), $('voice-note'), $('chat-input'), text => chat.send(text));
loadCampus();
