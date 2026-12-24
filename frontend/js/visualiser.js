// Replays a search one step at a time. The server already recorded every step, so the
// replay shows exactly what the algorithm did; nothing is calculated again here.
import { t } from './i18n.js';
import { h, icon } from './ui.js';

export class Visualiser {
    /** onStep(step, isLast) colours the map; onClose() runs when it is closed. */
    constructor(element, { onStep, onClose }) {
        Object.assign(this, { element, onStep, onClose, timer: null, speed: 1 });
        this.build();
    }

    build() {
        const button = (name, label, action, extra = '') =>
            h('button', { class: `icon-button ${extra}`, type: 'button', 'aria-label': label, title: label, onclick: action }, icon(name));
        this.title = h('h2', { tabindex: '-1' });
        this.now = h('p', { class: 'vis-now', 'aria-live': 'polite' });
        this.playButton = button('play', t('play'), () => this.toggle(), 'solid');
        this.backButton = button('previous', t('previous'), () => { this.pause(); this.show(this.index - 1); });
        this.nextButton = button('next', t('next'), () => { this.pause(); this.show(this.index + 1); });
        this.slider = h('input', { type: 'range', min: 0, step: 1, 'aria-label': t('step'), oninput: () => { this.pause(); this.show(Number(this.slider.value)); } });
        const speed = h('select', { 'aria-label': t('speed'), onchange: event => { this.speed = Number(event.target.value); if (this.timer) this.play(); } },
            [[0.5, '0.5x'], [1, '1x'], [2, '2x'], [4, '4x']].map(([value, label]) => h('option', { value, selected: value === 1 }, label)));
        this.listTitle = h('h3', {});
        this.frontier = h('ol', { class: 'vis-items frontier-list', tabindex: '0' });
        this.visited = h('ol', { class: 'vis-items', tabindex: '0', 'aria-label': t('visited_list') });
        const legend = h('ul', { class: 'legend' },
            [['current', t('now')], ['frontier', t('frontier')], ['visited', t('visited')]].map(([name, label]) =>
                h('li', { class: name }, h('i', {}), label)));

        this.element.replaceChildren(
            h('div', { class: 'vis-head' }, this.title, button('close', t('vis_close'), () => this.close())),
            this.now,
            h('div', { class: 'vis-controls' }, this.backButton, this.playButton, this.nextButton, this.slider, speed),
            legend,
            h('div', { class: 'vis-list' }, this.listTitle, this.frontier),
            h('div', { class: 'vis-list' }, h('h3', {}, t('visited_list')), this.visited));
        this.element.addEventListener('keydown', event => { if (event.key === 'Escape') this.close(); });
    }

    get isOpen() { return !this.element.hidden; }

    /** `unit` is what g counts: metres, or seconds for the fastest route. */
    open(route, unit = 'm') {
        this.route = route;
        this.unit = unit;
        this.element.hidden = false;
        this.title.textContent = t('vis_title', { algorithm: route.algorithm });
        this.listTitle.textContent = t(`list_${route.algorithm}`);
        this.frontier.setAttribute('aria-label', t(`list_${route.algorithm}`));
        this.slider.max = route.steps.length - 1;
        this.show(0);
        this.title.focus({ preventScroll: true });
        this.play();
    }

    show(index) {
        const { steps, algorithm } = this.route;
        const last = steps.length - 1;
        this.index = Math.min(Math.max(index, 0), last);
        const step = steps[this.index];
        const done = this.index === last;

        const why = done ? t('vis_last') : this.index === 0 ? t('vis_first') : t(`why_${algorithm}`, { ...step, unit: this.unit });
        this.now.textContent = `${t('vis_step', { n: this.index + 1, all: steps.length, place: step.current })} ${why}`;
        this.slider.value = this.index;
        this.slider.setAttribute('aria-valuetext', `${this.index + 1} / ${steps.length}`);
        this.backButton.disabled = this.index === 0;
        this.nextButton.disabled = done;

        // The next place to be taken out is always shown first. A stack is stored bottom to top.
        const waiting = algorithm === 'DFS' ? [...step.frontier].reverse() : step.frontier;
        const values = item => item.f === undefined ? null
            : h('small', {}, algorithm === 'UCS' ? `g ${item.g} ${this.unit}` : `g ${item.g} + h ${item.h} = f ${item.f}`);
        this.frontier.replaceChildren(...(waiting.length
            ? waiting.map(item => h('li', {}, item.node, values(item)))
            : [h('li', { class: 'none' }, t('empty'))]));
        this.visited.replaceChildren(...step.visited.map((name, i) => h('li', {}, `${i + 1}. ${name}`)));
        this.visited.scrollLeft = this.visited.scrollWidth;
        this.onStep(step, done);
        if (done) this.pause();
    }

    play() {
        if (this.index === this.route.steps.length - 1) this.show(0);
        clearInterval(this.timer);
        this.timer = setInterval(() => this.show(this.index + 1), 1100 / this.speed);
        this.updatePlayButton();
    }

    pause() {
        clearInterval(this.timer);
        this.timer = null;
        this.updatePlayButton();
    }

    toggle() { this.timer ? this.pause() : this.play(); }

    updatePlayButton() {
        const label = t(this.timer ? 'pause' : 'play');
        this.playButton.replaceChildren(icon(this.timer ? 'pause' : 'play'));
        this.playButton.setAttribute('aria-label', label);
        this.playButton.title = label;
    }

    close() {
        if (!this.isOpen) return;
        this.pause();
        this.element.hidden = true;
        this.onClose();
    }
}
