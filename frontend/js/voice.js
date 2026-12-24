// Voice input. The browser's own speech recognition does the work, so there is nothing to
// install. Browsers without it (such as Firefox) do not show the microphone at all.
import { speechCode, t } from './i18n.js';
import { icon } from './ui.js';

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

/** onText(text) runs once, when the person has finished speaking. */
export function setUpVoice(button, note, input, onText) {
    if (!Recognition) return;
    let listening = null;

    const draw = message => {
        const label = t(listening ? 'stop_listening' : 'speak');
        button.replaceChildren(icon(listening ? 'stop' : 'mic'));
        button.classList.toggle('solid', Boolean(listening));
        button.setAttribute('aria-label', label);
        button.title = label;
        note.textContent = message || '';
        note.hidden = !message;
    };

    button.addEventListener('click', () => {
        if (listening) return listening.stop();
        const recogniser = new Recognition();
        recogniser.lang = speechCode;
        recogniser.interimResults = true; // show the words while the person is speaking
        let heard = '';
        let problem = '';
        recogniser.onresult = event => {
            const results = [...event.results];
            input.value = results.map(result => result[0].transcript).join('');
            if (results.at(-1).isFinal) heard = input.value.trim();
        };
        recogniser.onerror = ({ error }) => {
            if (error === 'aborted') return;
            problem = t(error === 'not-allowed' || error === 'no-speech' ? `voice_${error}` : 'voice_failed');
        };
        recogniser.onend = () => {
            listening = null;
            draw(problem);
            if (heard) {
                input.value = '';
                onText(heard);
            }
        };
        try {
            recogniser.start();
            listening = recogniser;
            draw(t('listening'));
        } catch {
            draw(t('voice_failed'));
        }
    });

    button.hidden = false;
    draw();
}
