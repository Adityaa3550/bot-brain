// What the page shows about a building and about a route.
import { t } from './i18n.js';
import { getJSON, h, icon, minutes } from './ui.js';

// --- Opening status ---------------------------------------------------------------

/** Open or closed right now, in campus time (UTC+5:30) wherever the phone is. */
export function openingStatus({ hours, times }, now = new Date()) {
    if (hours === '24/7') return { state: 'open', label: t('open'), detail: t('all_day') };
    if (hours === 'Under Construction') return { state: 'closed', label: t('construction') };
    if (!times) return { state: 'unknown', label: t('events') };
    const campus = new Date(now.getTime() + 330 * 60000);
    const minute = campus.getUTCHours() * 60 + campus.getUTCMinutes();
    const [opens, closes] = times;
    const open = opens <= closes ? minute >= opens && minute < closes : minute >= opens || minute < closes;
    const [from, until] = hours.split(' - ');
    return open ? { state: 'open', label: t('open'), detail: t('closes', { time: until }) }
        : { state: 'closed', label: t('closed'), detail: t('opens', { time: from }) };
}

function badge(info) {
    const { state, label, detail } = openingStatus(info);
    return h('p', { class: 'status' }, h('span', { class: `badge ${state}` }, label), detail && h('span', {}, detail));
}

// --- Building card: opens when a building is clicked --------------------------------

/** `actions` is a list of [label, function, isMain]. */
export function buildingCard(name, info, paths, actions) {
    const near = paths.filter(path => path.from === name || (path.to === name && !path.one_way))
        .map(path => [path.from === name ? path.to : path.from, path.distance]);
    return h('div', { class: 'building' },
        h('h3', {}, name),
        h('p', { class: 'type' }, t(`type_${info.type}`)),
        badge(info),
        info.times && [h('h4', {}, t('timings')), h('p', {}, info.hours)],
        h('h4', {}, t('services')),
        h('ul', { class: 'tags' }, info.services.split(', ').map(service => h('li', {}, service))),
        h('h4', {}, t('next_to')),
        h('ul', { class: 'near' }, near.map(([place, metres]) =>
            h('li', {}, h('span', {}, place), h('span', {}, t('metres', { n: metres }))))),
        h('div', { class: 'actions' }, actions.map(([label, run, main]) =>
            h('button', { class: `button ${main ? 'primary' : ''}`, type: 'button', onclick: run }, label))));
}

// --- Route card -----------------------------------------------------------------------

export const tripTitle = stops => (stops.length === 2 ? t('title', { start: stops[0], goal: stops[1] }) : stops.join(' > '));

function closedNotice({ place, opens, alternative }, onReplace) {
    const away = alternative?.distance > 0;
    return h('div', { class: 'notice warning' },
        h('p', {}, opens ? t('is_closed', { place, opens }) : t('is_construction', { place }), ' ',
            away ? t('instead', alternative) : alternative ? '' : t('no_instead')),
        away && h('button', { class: 'button', type: 'button', onclick: () => onReplace(place, alternative.name) },
            t('go_to', { name: alternative.name })));
}

/** Every route except the one on screen, compared with it. */
function otherWays(trip, shown, onWay) {
    const ways = [trip, ...trip.alternatives];
    if (ways.length === 1) return h('p', { class: 'hint' }, t('no_ways'));
    return h('div', { class: 'ways' }, h('h3', {}, t('ways')), ways.map((way, i) => {
        if (i === shown) return null;
        const more = way.distance - ways[shown].distance;
        const middle = way.path.slice(1, -1);
        return h('button', { type: 'button', onclick: () => onWay(i) },
            h('strong', {}, `${minutes(way.walking_time)}, ${t('metres', { n: way.distance })}`),
            h('span', {}, t(more > 0 ? 'longer' : more < 0 ? 'shorter' : 'equal', { n: Math.abs(more) })),
            h('small', {}, middle.length ? t('via', { places: middle.join(', ') }) : t('direct')));
    }));
}

/** `shown` is 0 for the route the algorithm found, or the number of another way. */
export function routeCard(trip, shown, campus, { onWay, onWatch, onCompare, onShare, onReplace }) {
    const way = shown ? trip.alternatives[shown - 1] : trip;
    const goal = trip.stops.at(-1);
    const info = campus.building_info[goal];
    const single = trip.parts.length === 1;
    // Mark each stop once, in order, even when the walk passes the place twice.
    let next = 0;
    const isStop = way.path.map(name => name === trip.stops[next] && Boolean(++next));
    const explored = single ? t('of', { n: trip.nodes_explored, all: campus.nodes.length }) : trip.nodes_explored;

    return h('article', {},
        h('div', { class: 'summary-head' },
            h('p', { class: 'summary-title' }, tripTitle(trip.stops)),
            h('button', { class: 'icon-button', type: 'button', 'aria-label': t('share'), title: t('share'), onclick: onShare }, icon('share'))),
        h('p', { class: 'summary' }, h('strong', {}, minutes(way.walking_time)), h('span', {}, t('walk', { n: way.distance }))),
        trip.notices.map(notice => closedNotice(notice, onReplace)),
        !shown && h('dl', { class: 'facts' },
            h('div', {}, h('dt', {}, t('algorithm_short')), h('dd', {}, trip.algorithm)),
            h('div', {}, h('dt', {}, t('explored')), h('dd', {}, explored))),
        h('ol', { class: 'steps', 'aria-label': t('steps') }, way.path.map((name, i) =>
            h('li', { class: isStop[i] ? 'stop' : null }, h('span', {}, name),
                way.segments[i] && h('span', { class: 'leg' }, t('leg', { n: way.segments[i].distance }))))),
        single && otherWays(trip, shown, onWay),
        h('div', { class: 'place-card' }, h('h3', {}, goal), badge(info), h('p', {}, info.services)),
        h('div', { class: `actions ${single ? '' : 'stacked'}`, id: 'route-actions' },
            !shown && trip.parts.map(part => h('button', { class: 'button', type: 'button', onclick: () => onWatch(part) },
                icon('play'), single ? t('watch') : t('watch_part', { title: tripTitle([part.path[0], part.path.at(-1)]) }))),
            h('button', { class: 'button', type: 'button', onclick: onCompare }, icon('chart'), t('compare'))));
}

// --- QR code ----------------------------------------------------------------------------

export async function showQR(place, dialog) {
    const code = await getJSON(`qr?${new URLSearchParams({ place })}`);
    // Shown as an image, so nothing inside the picture could ever run as code.
    const picture = `data:image/svg+xml,${encodeURIComponent(code.svg)}`;
    const local = ['localhost', '127.0.0.1'].includes(new URL(code.link).hostname);
    dialog.replaceChildren(
        h('h2', {}, place),
        h('img', { src: picture, alt: `${t('qr')}: ${code.link}`, width: 240, height: 240 }),
        h('p', {}, t('qr_help', { place })),
        h('p', { class: 'link' }, code.link),
        ...(local ? [h('p', { class: 'notice warning' }, t('qr_local'))] : []),
        h('div', { class: 'actions' },
            h('a', { class: 'button', href: picture, download: `botbrain-${place.toLowerCase().replaceAll(' ', '-')}.svg` }, t('download')),
            h('button', { class: 'button primary', type: 'button', onclick: () => dialog.close() }, t('close'))));
    dialog.showModal();
}
