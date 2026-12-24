// The comparison view: a table, two bar charts and one sentence saying what they show.
import { tripTitle } from './cards.js';
import { t } from './i18n.js';
import { h, minutes } from './ui.js';

const list = names => (names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + t('and') + names.at(-1));

/** Written from the numbers, so it is always true for the trip on screen. */
function finding(results, prefer) {
    const cost = r => (prefer === 'fastest' ? r.walking_time : r.distance);
    const lowest = Math.min(...results.map(cost));
    const fewest = Math.min(...results.map(r => r.nodes_explored));
    const best = results.filter(r => cost(r) === lowest);
    const worse = results.filter(r => cost(r) > lowest);
    const quick = results.filter(r => r.nodes_explored === fewest).map(r => r.algorithm);
    const difference = r => t(prefer === 'fastest' ? 'was_slower' : 'was_longer', { name: r.algorithm, n: Number((cost(r) - lowest).toFixed(1)) });
    return [worse.length ? t('some_best', { names: list(best.map(r => r.algorithm)) }) : t('all_best'),
        ...worse.map(difference), t('fewest', { names: list(quick), n: fewest })].join(' ');
}

function bars(title, results, value, show) {
    const most = Math.max(...results.map(value));
    const least = Math.min(...results.map(value));
    // Hidden from screen readers because the table above holds the same numbers.
    return h('div', { class: 'bars', 'aria-hidden': 'true' }, h('h3', {}, title), results.map(row =>
        h('div', { class: `bar ${value(row) === least ? 'best' : ''}` },
            h('span', {}, row.algorithm),
            h('i', { style: `width:${100 * value(row) / most}%` }),
            h('b', {}, show(value(row))))));
}

export function comparison({ stops, prefer, results }) {
    const shortest = Math.min(...results.map(r => r.distance));
    const fewest = Math.min(...results.map(r => r.nodes_explored));
    const cell = (text, best) => h('td', { class: best ? 'best' : null }, text);
    return h('article', { class: 'trip-compare' },
        h('h2', {}, tripTitle(stops)),
        h('p', { class: 'finding' }, finding(results, prefer)),
        h('table', { class: 'compare-table' },
            h('caption', { class: 'visually-hidden' }, tripTitle(stops)),
            h('thead', {}, h('tr', {}, ['algorithm_short', 'distance', 'time', 'explored_short'].map(name => h('th', { scope: 'col' }, t(name))))),
            h('tbody', {}, results.map(row => h('tr', {},
                h('th', { scope: 'row' }, row.algorithm),
                cell(t('metres', { n: row.distance }), row.distance === shortest),
                cell(minutes(row.walking_time)),
                cell(row.nodes_explored, row.nodes_explored === fewest))))),
        bars(t('distance'), results, r => r.distance, n => t('metres', { n })),
        bars(t('explored'), results, r => r.nodes_explored, n => n));
}
