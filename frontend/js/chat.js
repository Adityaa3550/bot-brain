// The chat view. The server does the thinking; this file shows messages and buttons.
import { t } from './i18n.js';
import { getJSON, h } from './ui.js';

const STARTERS = [
    ['s_route', 'route from hostel to library'],
    ['s_food', 'I need food'],
    ['s_hours', 'Library hours'],
    ['s_compare', 'compare all the algorithms'],
].map(([key, message]) => ({ label: t(key), message }));

export class Chat {
    /**
     * onAnswer(data) lets the rest of the page react, for example by drawing a route.
     * settings() returns the route type and closed paths, so chat routes respect them too.
     */
    constructor({ messages, form, input, onAnswer, settings }) {
        Object.assign(this, { messages, input, onAnswer, settings, context: null, busy: false });
        form.addEventListener('submit', event => {
            event.preventDefault();
            const text = input.value.trim();
            if (!text || this.busy) return;
            input.value = '';
            this.send(text);
        });
        this.add(t('chat_hello'), 'bot', STARTERS);
    }

    add(text, who, options = []) {
        // Buttons belong to the newest question only.
        this.messages.querySelectorAll('.options').forEach(el => el.remove());
        this.messages.append(h('div', { class: `message ${who}` }, text));
        if (options.length) {
            this.messages.append(h('div', { class: 'options' }, options.map(option =>
                h('button', { class: 'chip', type: 'button', onclick: () => this.send(option.message, option.label) }, option.label))));
        }
        this.messages.scrollTop = this.messages.scrollHeight;
    }

    /** `shown` is what appears in the chat: a button shows its label, not its full message. */
    async send(message, shown = message) {
        if (this.busy) return;
        this.busy = true;
        this.add(shown, 'you');
        const typing = h('div', { class: 'message typing', role: 'status', 'aria-label': t('chat_wait') }, h('i', {}), h('i', {}), h('i', {}));
        this.messages.append(typing);
        this.messages.scrollTop = this.messages.scrollHeight;
        try {
            const data = await getJSON('chatbot', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message, context: this.context, ...this.settings() }),
            });
            typing.remove();
            this.context = data.context;
            this.add(data.reply, 'bot', data.options);
            this.onAnswer(data);
        } catch (error) {
            typing.remove();
            this.add(error.message, 'error', [{ label: t('retry'), message }]);
        } finally {
            this.busy = false;
        }
    }
}
