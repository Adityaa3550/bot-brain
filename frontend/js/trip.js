// The trip form: stops, nearest search, route type and closed paths. The web address uses
// the same names as the server, so one function builds both requests and share links.
import { t } from './i18n.js';
import { h, icon, segmented } from './ui.js';

const MAX_STOPS = 6; // the server has the same limit
const $ = id => document.getElementById(id);
export const pathKey = path => `${path.from}|${path.to}`;
const pathName = key => key.replace('|', ' - ');

export function tripQuery({ stops, algorithm, prefer, blocked }) {
    const query = new URLSearchParams();
    if (stops[0]) query.set('start', stops[0]);
    stops.slice(1, -1).filter(Boolean).forEach(name => query.append('via', name));
    if (stops.at(-1)) query.set('goal', stops.at(-1));
    if (algorithm !== 'A*') query.set('algo', algorithm);
    if (prefer !== 'shortest') query.set('prefer', prefer);
    blocked.forEach(key => query.append('blocked', key));
    return query;
}

/** Read a shared link. Anything that is not on our campus is dropped. */
export function readLink(search, campus, algorithms) {
    const query = new URLSearchParams(search);
    const place = name => (campus.nodes.includes(name) ? name : '');
    const paths = campus.paths.map(pathKey);
    const prefer = query.get('prefer');
    return {
        at: place(query.get('at')),
        stops: [place(query.get('start')),
            ...query.getAll('via').map(place).filter(Boolean).slice(0, MAX_STOPS - 2),
            place(query.get('goal'))],
        algorithm: algorithms.includes(query.get('algo')) ? query.get('algo') : 'A*',
        prefer: prefer === 'fastest' || (prefer === 'step-free' && campus.has_steps) ? prefer : 'shortest',
        blocked: new Set(query.getAll('blocked').filter(key => paths.includes(key))),
    };
}

export class TripForm {
    /**
     * `state` is shared with app.js. onChange(what) runs after a change, where `what` is
     * "stops", "swap", "options" or "paths".
     */
    constructor(state, { onChange, onNearest, onMapMode }) {
        Object.assign(this, { state, onChange, onNearest, campus: null });
        $('add-stop').addEventListener('click', () => {
            state.stops.splice(-1, 0, '');
            this.draw();
            onChange('stops');
            $('trip-fields').querySelectorAll('select')[state.stops.length - 2].focus();
        });
        $('swap').addEventListener('click', () => {
            state.stops.reverse();
            this.draw();
            onChange('swap');
        });
        $('close-path').addEventListener('change', event => {
            if (event.target.value) this.togglePath(event.target.value);
        });
        $('on-map').addEventListener('click', onMapMode);
        this.draw();
    }

    load(campus) {
        this.campus = campus;
        $('needs').replaceChildren(...campus.needs.map(need =>
            h('button', { class: 'chip', type: 'button', onclick: () => this.onNearest(need) }, t(`need_${need}`))));
        segmented($('prefer'), 'prefer', ['shortest', 'fastest', 'step-free'].map(key => [key, t(key)]), this.state.prefer, value => {
            this.state.prefer = value;
            this.onChange('options');
        });
        $('prefer').querySelector('[value="step-free"]').disabled = !campus.has_steps;
        $('prefer-hint').textContent = [!campus.has_speeds && t('no_speeds'), !campus.has_steps && t('no_steps')]
            .filter(Boolean).join(' ');
        $('find').disabled = false;
        this.draw();
    }

    setStops(stops) {
        this.state.stops = [...stops];
        this.draw();
    }

    setPrefer(value) {
        this.state.prefer = value;
        const input = $('prefer').querySelector(`[value="${value}"]`);
        if (input) input.checked = true;
    }

    togglePath(key) {
        const { blocked } = this.state;
        if (!blocked.delete(key)) blocked.add(key);
        this.draw();
        this.onChange('paths');
    }

    stopRow(name, i) {
        const { stops } = this.state;
        const role = i === 0 ? 'start' : i === stops.length - 1 ? 'goal' : 'via';
        const change = event => {
            this.state.stops[i] = event.target.value;
            this.onChange('stops');
        };
        const remove = () => {
            this.state.stops.splice(i, 1);
            this.draw();
            this.onChange('stops');
            $('add-stop').focus();
        };
        return h('div', { class: 'trip-row' },
            h('label', {},
                h('span', { class: `trip-dot ${role}`, 'aria-hidden': 'true' }),
                h('span', { class: 'trip-label' }, t({ start: 'from', via: 'stop', goal: 'to' }[role])),
                h('select', { id: role === 'via' ? null : role, disabled: !this.campus, onchange: change },
                    h('option', { value: '' }, t(this.campus ? 'choose' : 'loading_places')),
                    (this.campus?.nodes || []).map(node => h('option', { value: node, selected: node === name }, node)))),
            role === 'via' && h('button', { class: 'icon-button', type: 'button', 'aria-label': t('remove_stop'), title: t('remove_stop'), onclick: remove }, icon('close')));
    }

    draw() {
        const { stops, blocked } = this.state;
        $('trip-fields').replaceChildren(...stops.map((name, i) => this.stopRow(name, i)));
        $('add-stop').disabled = !this.campus || stops.length >= MAX_STOPS;

        const open = (this.campus?.paths || []).map(pathKey).filter(key => !blocked.has(key));
        $('close-path').replaceChildren(h('option', { value: '' }, t('close_path')),
            ...open.map(key => h('option', { value: key }, pathName(key))));
        $('closed-list').replaceChildren(...[...blocked].map(key =>
            h('button', { class: 'chip closed', type: 'button', 'aria-label': t('reopen', { path: pathName(key) }), onclick: () => this.togglePath(key) },
                pathName(key), icon('close'))));
        $('closed-count').textContent = blocked.size ? t('closed_count', { n: blocked.size }) : '';
    }

    /** What is wrong with the trip, or an empty string. */
    problem() {
        const { stops } = this.state;
        const start = stops[0], goal = stops.at(-1);
        if (!start && !goal) return t('need_all');
        if (!start) return t('need_start');
        if (!goal) return t('need_goal');
        if (stops.includes('')) return t('need_stop');
        return stops.every(name => name === start) ? t('same') : '';
    }
}
