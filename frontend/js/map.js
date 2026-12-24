// The campus map: places, paths, one-way arrows, closed paths, the route and search colours.
import { t } from './i18n.js';
import { pathKey } from './trip.js';
import { h, icon, placeIcon } from './ui.js';

const STREET = {
    url: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    options: {
        className: 'street-tiles', maxZoom: 20, maxNativeZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    },
};
const SATELLITE = {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    options: { maxZoom: 20, maxNativeZoom: 18, attribution: 'Imagery &copy; Esri, Maxar, Earthstar Geographics' },
};

const middleOf = ([a, b]) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];

export class CampusMap {
    /**
     * card(name) returns what a building's popup shows. onOpen() runs before one opens.
     * onTogglePath(key) runs when a path is clicked while choosing closed paths.
     */
    constructor(element, { card, onOpen, onTogglePath, padding }) {
        Object.assign(this, { card, onOpen, onTogglePath, padding });
        this.choosingPaths = false;
        // WHY objects keyed by name: a click, a search step and a route all give us a name, and
        // this finds the drawn thing for it without going through every item on the map.
        this.pathParts = {}; // "A|B" -> its line and cross
        this.markers = {};   // building name -> marker
        this.legs = {};      // "A|B" -> metres, in both directions
        this.stops = [];
        this.search = null;
        this.routeLayer = L.layerGroup();

        this.map = L.map(element, { zoomControl: false, attributionControl: false, zoomSnap: 0.25, minZoom: 14, maxZoom: 20 });
        L.control.attribution({ position: 'topleft', prefix: '<a href="https://leafletjs.com">Leaflet</a>' }).addTo(this.map);
        L.control.zoom({ position: 'topright' }).addTo(this.map);
        this.addSatelliteButton();
        this.setTiles(STREET);
        this.routeLayer.addTo(this.map);
        this.map.on('zoomstart', () => { this.zooming = true; });
        this.map.on('zoomend', () => {
            this.zooming = false;
            this.nextMove();
        });
        this.map.on('moveend', () => this.drawMarkers());
    }

    setTiles(source) {
        this.tiles?.remove();
        this.tiles = L.tileLayer(source.url, source.options).addTo(this.map);
        this.satellite = source === SATELLITE;
    }

    addSatelliteButton() {
        const control = L.control({ position: 'topright' });
        control.onAdd = () => {
            const button = h('a', { href: '#', role: 'button', title: t('satellite'), 'aria-label': t('satellite'), 'aria-pressed': 'false' }, icon('layers'));
            const toggle = event => {
                L.DomEvent.stop(event);
                this.setTiles(this.satellite ? STREET : SATELLITE);
                button.setAttribute('aria-pressed', String(this.satellite));
            };
            L.DomEvent.on(button, 'click', toggle);
            L.DomEvent.on(button, 'keydown', event => { if (event.key === ' ') toggle(event); });
            return h('div', { class: 'leaflet-bar' }, button);
        };
        control.addTo(this.map);
    }

    load({ nodes, coordinates, building_info: info, paths }) {
        this.coordinates = coordinates;
        this.info = info;
        this.map.fitBounds(Object.values(coordinates), this.padding());

        for (const path of paths) {
            const { from, to, distance, one_way: oneWay } = path;
            const ends = [coordinates[from], coordinates[to]];
            this.legs[`${from}|${to}`] = this.legs[`${to}|${from}`] = distance;
            const line = L.polyline(ends, { className: 'campus-path', weight: 4, opacity: 0.75, interactive: false }).addTo(this.map);
            // A wide invisible line on top makes a thin path easy to tap.
            const target = L.polyline(ends, { className: 'path-target', weight: 26, opacity: 0 }).addTo(this.map);
            target.on('click', () => { if (this.choosingPaths) this.onTogglePath(pathKey(path)); });
            this.pathParts[pathKey(path)] = { line, middle: middleOf(ends), cross: null };
            if (oneWay) this.addArrow(...ends);
        }
        for (const name of nodes) {
            const marker = L.marker(coordinates[name], { alt: name, icon: L.divIcon({ className: '' }) });
            marker.bindPopup(() => {
                // Worked out on opening, because the space covered by the sheet changes.
                if (!this.keepSheet) this.onOpen();
                const bottom = this.padding().paddingBottomRight[1];
                Object.assign(marker.getPopup().options, {
                    autoPanPaddingTopLeft: [16, 30], autoPanPaddingBottomRight: [16, bottom], minWidth: 270, maxWidth: 270,
                    maxHeight: Math.max(150, this.map.getSize().y - bottom - 90),
                });
                return this.card(name);
            });
            // Keyboard: move into the popup when it opens and back to the building when it closes.
            marker.on('popupopen', () => {
                if (document.activeElement === marker.getElement()) marker.getPopup().getElement().querySelector('button').focus({ preventScroll: true });
            });
            marker.on('popupclose', () => {
                if (marker.getPopup().getElement()?.contains(document.activeElement)) marker.getElement().focus();
            });
            marker.addTo(this.map);
            this.markers[name] = marker;
        }
        // Leaflet only handles Escape while the map itself has focus, not a button in a popup.
        this.map.getContainer().addEventListener('keydown', event => { if (event.key === 'Escape') this.map.closePopup(); });
        // Clicking near a building counts as clicking it.
        this.map.on('click', ({ latlng }) => {
            if (this.choosingPaths) return;
            const distance = name => this.map.distance(latlng, coordinates[name]);
            const nearest = nodes.reduce((a, b) => (distance(a) < distance(b) ? a : b));
            if (distance(nearest) < 40) this.markers[nearest].openPopup();
        });
        this.drawMarkers();
    }

    addArrow(from, to) {
        const a = this.map.project(from, 18);
        const b = this.map.project(to, 18);
        const angle = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
        const arrow = icon('arrow');
        arrow.style.transform = `rotate(${angle}deg)`;
        L.marker(middleOf([from, to]), { interactive: false, keyboard: false, icon: L.divIcon({ className: 'one-way', html: arrow, iconSize: [20, 20] }) }).addTo(this.map);
    }

    closePopup() {
        this.map.closePopup();
    }

    /** Draw closed paths as dashed red lines with a cross in the middle. */
    setClosed(keys) {
        for (const [key, part] of Object.entries(this.pathParts)) {
            const closed = keys.has(key);
            part.line.getElement()?.classList.toggle('closed', closed);
            if (closed && !part.cross) {
                part.cross = L.marker(part.middle, { interactive: false, keyboard: false, icon: L.divIcon({ className: 'closed-cross', html: icon('close'), iconSize: [22, 22] }) }).addTo(this.map);
            } else if (!closed && part.cross) {
                part.cross.remove();
                part.cross = null;
            }
        }
    }

    /** While this is on, clicking a path closes or reopens it. */
    choosePaths(on) {
        this.choosingPaths = on;
        this.closePopup();
        this.map.getContainer().classList.toggle('choosing-paths', on);
    }

    /** What a place looks like now: a search colour, the start, the goal, a stop, or plain. */
    stateOf(name) {
        const { search, stops } = this;
        if (search) {
            if (name === search.current) return 'current';
            if (search.visited.includes(name)) return 'visited';
            if (search.frontier.some(item => item.node === name)) return 'frontier';
        }
        if (name === stops.at(-1)) return 'goal';
        if (name === stops[0]) return 'start';
        return stops.includes(name) ? 'via' : '';
    }

    drawMarkers() {
        const size = this.map.getZoom() >= 17.5 ? 34 : 26;
        const names = Object.keys(this.markers);
        const labels = this.placeLabels(names, size);
        for (const name of names) {
            const state = this.stateOf(name);
            const key = `${size} ${state} ${labels[name]}`;
            const marker = this.markers[name];
            if (marker.look === key) continue; // unchanged: keep it, so keyboard focus is not lost
            marker.look = key;
            const hadFocus = document.activeElement === marker.getElement();
            marker.setIcon(L.divIcon({
                className: `place-marker ${state}`, iconSize: [size, size],
                html: h('div', { class: 'place' }, icon(placeIcon(name, this.info[name].type)),
                    h('span', { class: `place-label ${labels[name]}` }, name)),
            }));
            const element = marker.getElement();
            element.setAttribute('aria-label', state ? `${name}, ${t(`state_${state}`)}` : name);
            element.removeAttribute('title');
            if (hadFocus) element.focus();
        }
    }

    /** Put each name right or left of its marker, and hide it when neither side is free. */
    placeLabels(names, size) {
        const points = Object.fromEntries(names.map(n => [n, this.map.latLngToContainerPoint(this.coordinates[n])]));
        const taken = names.map(n => ({ x: points[n].x - size / 2, y: points[n].y - size / 2, w: size, h: size, owner: n }));
        const overlaps = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
        const important = n => (this.stops.includes(n) ? 0 : 1);
        const result = {};
        for (const name of [...names].sort((a, b) => important(a) - important(b))) {
            const w = name.length * 7 + 16;
            const box = side => ({ x: points[name].x + (side === 'right' ? size / 2 + 5 : -size / 2 - 5 - w), y: points[name].y - 10, w, h: 20 });
            const width = this.map.getSize().x;
            const inside = b => b.x >= 0 && b.x + b.w <= width;
            const free = side => inside(box(side)) && !taken.some(other => other.owner !== name && overlaps(box(side), other));
            const side = free('right') ? 'right' : free('left') ? 'left' : null;
            if (side) taken.push(box(side));
            result[name] = side || (important(name) ? 'right crowded' : 'right');
        }
        return result;
    }

    setStops(stops) {
        this.stops = stops;
        this.drawMarkers();
    }

    /**
     * Leaflet loses a move that is requested while an earlier one is still starting or
     * zooming. So moves wait for each other, and only the newest waiting one is kept.
     */
    moveTo(names, options) {
        this.nextView = [names, options];
        this.nextMove();
    }

    nextMove() {
        if (!this.nextView || this.zooming || this.moving) return;
        const [names, options] = this.nextView;
        this.nextView = null;
        this.moving = true;
        this.map.fitBounds(names.map(name => this.coordinates[name]), options);
        // Leaflet starts a zoom on the next frame. By the end of that frame we know if it is zooming.
        requestAnimationFrame(() => { this.moving = false; this.nextMove(); });
    }

    clearRoute() {
        this.routeLayer.clearLayers();
    }

    showRoute(path, { fit = true } = {}) {
        this.clearRoute();
        const line = path.map(name => this.coordinates[name]);
        L.polyline(line, { className: 'route-casing', weight: 11, interactive: false }).addTo(this.routeLayer);
        L.polyline(line, { className: 'route-line', weight: 6, interactive: false }).addTo(this.routeLayer);
        const labelled = new Set();
        for (let i = 1; i < path.length; i++) {
            const [a, b] = [line[i - 1], line[i]];
            const middle = middleOf([a, b]);
            // On very short legs the label would cover both buildings. A trip with several
            // stops can use a path twice, which still needs only one label.
            if (this.map.distance(a, b) < 60 || labelled.has(String(middle))) continue;
            labelled.add(String(middle));
            L.marker(middle, {
                interactive: false, keyboard: false,
                icon: L.divIcon({ className: 'leg-label', iconSize: [60, 18], html: h('span', {}, `${t('metres', { n: this.legs[`${path[i - 1]}|${path[i]}`] })}`) }),
            }).addTo(this.routeLayer);
        }
        if (fit) this.fit(path);
    }

    fit(names = Object.keys(this.coordinates)) {
        this.map.closePopup();
        this.moveTo(names, { ...this.padding(), maxZoom: 18 });
    }

    setSearch(step) {
        this.search = step;
        this.drawMarkers();
    }

    focus(name) {
        // Opening the popup pans the map if needed, so the building is always in view.
        this.map.closePopup();
        this.map.setView(this.coordinates[name], Math.max(this.map.getZoom(), 17.5), { animate: false });
        this.keepSheet = true; // the chat asked for this, so do not push the chat away
        this.markers[name].openPopup();
        this.keepSheet = false;
    }

    resize() {
        this.map.invalidateSize();
    }
}
