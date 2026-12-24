// The words on the page in English, Hindi and Kannada. The server has its own list
// (backend/messages.py) for chat replies and errors.
// Building names, services and hours are shown as they are in the campus data.
// TODO(aditya): ask native speakers to check the Hindi and Kannada.

export const LANGUAGES = [['en', 'English', 'en-IN'], ['hi', 'हिन्दी', 'hi-IN'], ['kn', 'ಕನ್ನಡ', 'kn-IN']];

const TEXT = {
    // Page
    subtitle: ['Chanakya University', 'चाणक्य यूनिवर्सिटी', 'ಚಾಣಕ್ಯ ವಿಶ್ವವಿದ್ಯಾಲಯ'],
    language: ['Language', 'भाषा', 'ಭಾಷೆ'],
    to_light: ['Switch to light mode', 'लाइट मोड चालू करें', 'ಲೈಟ್ ಮೋಡ್‌ಗೆ ಬದಲಿಸಿ'],
    to_dark: ['Switch to dark mode', 'डार्क मोड चालू करें', 'ಡಾರ್ಕ್ ಮೋಡ್‌ಗೆ ಬದಲಿಸಿ'],
    sheet: ['Expand or shrink the panel', 'पैनल बड़ा या छोटा करें', 'ಫಲಕವನ್ನು ಹಿಗ್ಗಿಸಿ ಅಥವಾ ಕುಗ್ಗಿಸಿ'],
    skip: ['Skip to the route planner', 'सीधे रास्ता खोजने पर जाएँ', 'ದಾರಿ ಹುಡುಕುವ ಭಾಗಕ್ಕೆ ಹೋಗಿ'],
    tab_route: ['Route', 'रास्ता', 'ದಾರಿ'],
    tab_chat: ['Ask', 'पूछें', 'ಕೇಳಿ'],
    tab_compare: ['Compare', 'तुलना', 'ಹೋಲಿಕೆ'],

    // Trip form
    from: ['From', 'से', 'ಇಂದ'],
    stop: ['Stop', 'पड़ाव', 'ನಿಲುಗಡೆ'],
    to: ['To', 'तक', 'ವರೆಗೆ'],
    choose: ['Choose a place', 'जगह चुनें', 'ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ'],
    loading_places: ['Loading places...', 'जगहें लोड हो रही हैं...', 'ಸ್ಥಳಗಳು ಲೋಡ್ ಆಗುತ್ತಿವೆ...'],
    swap: ['Reverse the trip', 'यात्रा उलटें', 'ಪ್ರಯಾಣವನ್ನು ತಿರುಗಿಸಿ'],
    add_stop: ['Add a stop', 'पड़ाव जोड़ें', 'ನಿಲುಗಡೆ ಸೇರಿಸಿ'],
    remove_stop: ['Remove this stop', 'यह पड़ाव हटाएँ', 'ಈ ನಿಲುಗಡೆ ತೆಗೆದುಹಾಕಿ'],
    nearest: ['Find the nearest', 'सबसे पास खोजें', 'ಹತ್ತಿರದ್ದನ್ನು ಹುಡುಕಿ'],
    need_food: ['Food', 'खाना', 'ಊಟ'],
    'need_medical help': ['Medical help', 'इलाज', 'ವೈದ್ಯಕೀಯ'],
    'need_a place to study': ['Study', 'पढ़ाई', 'ಓದು'],
    need_sports: ['Sports', 'खेल', 'ಕ್ರೀಡೆ'],
    'need_admissions and fees': ['Admissions', 'दाख़िला', 'ಪ್ರವೇಶ'],
    'need_classrooms and labs': ['Classrooms', 'कक्षाएँ', 'ತರಗತಿ'],
    algorithm: ['Search algorithm', 'खोज एल्गोरिदम', 'ಹುಡುಕಾಟದ ಅಲ್ಗಾರಿದಮ್'],
    'hint_A*': ['Best route, guided towards the destination.', 'सबसे अच्छा रास्ता, मंज़िल की ओर बढ़ते हुए।', 'ಗಮ್ಯದ ಕಡೆಗೆ ಸಾಗುವ ಅತ್ಯುತ್ತಮ ದಾರಿ.'],
    hint_UCS: ['Best route, searching evenly in all directions.', 'सबसे अच्छा रास्ता, हर दिशा में बराबर खोज।', 'ಎಲ್ಲ ದಿಕ್ಕಿನಲ್ಲೂ ಸಮಾನವಾಗಿ ಹುಡುಕುವ ಅತ್ಯುತ್ತಮ ದಾರಿ.'],
    hint_BFS: ['Fewest stops, which is not always the shortest walk.', 'सबसे कम पड़ाव, जो हमेशा सबसे छोटा नहीं होता।', 'ಕಡಿಮೆ ನಿಲ್ದಾಣಗಳು, ಆದರೆ ಯಾವಾಗಲೂ ಚಿಕ್ಕ ದಾರಿಯಲ್ಲ.'],
    hint_DFS: ['Follows one path as far as it goes. Often a longer walk.', 'एक ही रास्ते पर आगे बढ़ता है। अक्सर लंबा होता है।', 'ಒಂದೇ ದಾರಿಯನ್ನು ಕೊನೆಯವರೆಗೂ ಹಿಡಿಯುತ್ತದೆ. ಹೆಚ್ಚಾಗಿ ಉದ್ದವಾಗಿರುತ್ತದೆ.'],
    find: ['Find route', 'रास्ता खोजें', 'ದಾರಿ ಹುಡುಕಿ'],
    finding: ['Finding route...', 'रास्ता खोज रहे हैं...', 'ದಾರಿ ಹುಡುಕುತ್ತಿದೆ...'],
    need_all: ['Choose a start and a destination.', 'शुरुआत और मंज़िल चुनें।', 'ಆರಂಭ ಮತ್ತು ಗಮ್ಯ ಆಯ್ಕೆಮಾಡಿ.'],
    need_start: ['Choose where you are first.', 'पहले चुनें कि आप कहाँ हैं।', 'ಮೊದಲು ನೀವು ಎಲ್ಲಿದ್ದೀರಿ ಎಂದು ಆಯ್ಕೆಮಾಡಿ.'],
    need_goal: ['Choose a destination.', 'मंज़िल चुनें।', 'ಗಮ್ಯ ಆಯ್ಕೆಮಾಡಿ.'],
    need_stop: ['Choose a place for every stop, or remove the empty one.', 'हर पड़ाव के लिए जगह चुनें, या खाली पड़ाव हटाएँ।', 'ಪ್ರತಿ ನಿಲುಗಡೆಗೆ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ, ಅಥವಾ ಖಾಲಿ ಇರುವುದನ್ನು ತೆಗೆದುಹಾಕಿ.'],
    same: ['You are already there. Choose two different places.', 'आप वहीं हैं। दो अलग जगहें चुनें।', 'ನೀವು ಈಗಾಗಲೇ ಅಲ್ಲಿದ್ದೀರಿ. ಎರಡು ಬೇರೆ ಸ್ಥಳಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.'],

    // Route options
    options: ['Route options', 'रास्ते के विकल्प', 'ದಾರಿಯ ಆಯ್ಕೆಗಳು'],
    route_type: ['Route type', 'रास्ते का प्रकार', 'ದಾರಿಯ ಪ್ರಕಾರ'],
    shortest: ['Shortest', 'सबसे छोटा', 'ಚಿಕ್ಕದು'],
    fastest: ['Fastest', 'सबसे तेज़', 'ವೇಗದ್ದು'],
    'step-free': ['Step-free', 'बिना सीढ़ी', 'ಮೆಟ್ಟಿಲಿಲ್ಲ'],
    no_speeds: ['All paths have the same walking speed for now, so fastest matches shortest.', 'अभी सभी रास्तों की गति एक जैसी है, इसलिए सबसे तेज़ और सबसे छोटा एक ही है।', 'ಸದ್ಯ ಎಲ್ಲ ದಾರಿಗಳ ವೇಗ ಒಂದೇ, ಆದ್ದರಿಂದ ವೇಗದ್ದು ಮತ್ತು ಚಿಕ್ಕದು ಒಂದೇ.'],
    no_steps: ['Step-free is off until we know which paths have steps.', 'जब तक सीढ़ियों की जानकारी नहीं मिलती, बिना सीढ़ी वाला विकल्प बंद है।', 'ಮೆಟ್ಟಿಲುಗಳ ಮಾಹಿತಿ ಸಿಗುವವರೆಗೆ ಮೆಟ್ಟಿಲಿಲ್ಲದ ಆಯ್ಕೆ ಲಭ್ಯವಿಲ್ಲ.'],
    closed_paths: ['Closed paths', 'बंद रास्ते', 'ಮುಚ್ಚಿದ ದಾರಿಗಳು'],
    close_path: ['Close a path...', 'कोई रास्ता बंद करें...', 'ಒಂದು ದಾರಿ ಮುಚ್ಚಿ...'],
    on_map: ['On the map', 'नक्शे पर', 'ನಕ್ಷೆಯಲ್ಲಿ'],
    reopen: ['Reopen {path}', '{path} खोलें', '{path} ತೆರೆಯಿರಿ'],
    closed_count: ['{n} closed', '{n} बंद', '{n} ಮುಚ್ಚಿದೆ'],
    block_help: ['Tap a path to close or reopen it.', 'बंद करने या खोलने के लिए रास्ते पर टैप करें।', 'ಮುಚ್ಚಲು ಅಥವಾ ತೆರೆಯಲು ದಾರಿಯ ಮೇಲೆ ಟ್ಯಾಪ್ ಮಾಡಿ.'],
    done: ['Done', 'हो गया', 'ಮುಗಿಯಿತು'],

    // Route card
    empty_route: ['Choose where you are and where you want to go. You can also tap a building on the map.', 'चुनें कि आप कहाँ हैं और कहाँ जाना है। आप नक्शे पर इमारत पर टैप भी कर सकते हैं।', 'ನೀವು ಎಲ್ಲಿದ್ದೀರಿ ಮತ್ತು ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು ಆಯ್ಕೆಮಾಡಿ. ನಕ್ಷೆಯಲ್ಲಿ ಕಟ್ಟಡದ ಮೇಲೂ ಟ್ಯಾಪ್ ಮಾಡಬಹುದು.'],
    title: ['{start} to {goal}', '{start} से {goal}', '{start} ನಿಂದ {goal} ಗೆ'],
    minutes: ['{n} min', '{n} मिनट', '{n} ನಿಮಿಷ'],
    metres: ['{n} m', '{n} मी', '{n} ಮೀ'],
    walk: ['{n} m walk', '{n} मी पैदल', '{n} ಮೀ ನಡಿಗೆ'],
    leg: ['walk {n} m', '{n} मी चलें', '{n} ಮೀ ನಡೆಯಿರಿ'],
    algorithm_short: ['Algorithm', 'एल्गोरिदम', 'ಅಲ್ಗಾರಿದಮ್'],
    explored: ['Places explored', 'देखी गई जगहें', 'ನೋಡಿದ ಸ್ಥಳಗಳು'],
    of: ['{n} of {all}', '{all} में से {n}', '{all} ರಲ್ಲಿ {n}'],
    steps: ['Steps', 'कदम', 'ಹಂತಗಳು'],
    ways: ['Other ways', 'दूसरे रास्ते', 'ಬೇರೆ ದಾರಿಗಳು'],
    no_ways: ['This is the only way on the map.', 'नक्शे पर यही एक रास्ता है।', 'ನಕ್ಷೆಯಲ್ಲಿ ಇದೊಂದೇ ದಾರಿ.'],
    via: ['via {places}', '{places} होकर', '{places} ಮೂಲಕ'],
    direct: ['direct', 'सीधा', 'ನೇರ'],
    longer: ['{n} m longer', '{n} मी ज़्यादा', '{n} ಮೀ ಹೆಚ್ಚು'],
    shorter: ['{n} m shorter', '{n} मी कम', '{n} ಮೀ ಕಡಿಮೆ'],
    equal: ['same distance', 'बराबर दूरी', 'ಅದೇ ದೂರ'],
    watch: ['Watch search', 'खोज देखें', 'ಹುಡುಕಾಟ ನೋಡಿ'],
    watch_part: ['Watch {title}', 'देखें: {title}', 'ನೋಡಿ: {title}'],
    compare: ['Compare', 'तुलना', 'ಹೋಲಿಸಿ'],
    share: ['Share this route', 'यह रास्ता शेयर करें', 'ಈ ದಾರಿಯನ್ನು ಹಂಚಿಕೊಳ್ಳಿ'],
    copied: ['Link copied.', 'लिंक कॉपी हो गया।', 'ಲಿಂಕ್ ನಕಲಾಗಿದೆ.'],
    copy_failed: ['Copy this link: {link}', 'यह लिंक कॉपी करें: {link}', 'ಈ ಲಿಂಕ್ ನಕಲಿಸಿ: {link}'],
    retry: ['Try again', 'फिर कोशिश करें', 'ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ'],

    // Building card
    type_Entry: ['Entrance', 'प्रवेश', 'ಪ್ರವೇಶ'],
    type_Admin: ['Administration', 'प्रशासन', 'ಆಡಳಿತ'],
    type_Academic: ['Academic', 'शैक्षणिक', 'ಶೈಕ್ಷಣಿಕ'],
    type_Service: ['Service', 'सुविधा', 'ಸೌಲಭ್ಯ'],
    type_Residential: ['Residential', 'आवास', 'ವಸತಿ'],
    type_Sports: ['Sports', 'खेल', 'ಕ್ರೀಡೆ'],
    open: ['Open now', 'अभी खुला', 'ಈಗ ತೆರೆದಿದೆ'],
    closed: ['Closed now', 'अभी बंद', 'ಈಗ ಮುಚ್ಚಿದೆ'],
    construction: ['Under construction', 'निर्माणाधीन', 'ನಿರ್ಮಾಣ ಹಂತದಲ್ಲಿದೆ'],
    events: ['Open for events', 'कार्यक्रमों के समय खुला', 'ಕಾರ್ಯಕ್ರಮಗಳಿಗೆ ತೆರೆದಿರುತ್ತದೆ'],
    closes: ['Closes at {time}', '{time} पर बंद होगा', '{time} ಕ್ಕೆ ಮುಚ್ಚುತ್ತದೆ'],
    opens: ['Opens at {time}', '{time} पर खुलेगा', '{time} ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ'],
    all_day: ['Day and night', 'दिन-रात', 'ಹಗಲು ರಾತ್ರಿ'],
    timings: ['Timings', 'समय', 'ಸಮಯ'],
    services: ['What is here', 'यहाँ क्या है', 'ಇಲ್ಲಿ ಏನಿದೆ'],
    next_to: ['Paths from here', 'यहाँ से रास्ते', 'ಇಲ್ಲಿಂದ ದಾರಿಗಳು'],
    start_here: ['Start here', 'यहाँ से चलें', 'ಇಲ್ಲಿಂದ ಆರಂಭ'],
    go_here: ['Go here', 'यहाँ जाएँ', 'ಇಲ್ಲಿಗೆ ಹೋಗಿ'],
    qr: ['QR code', 'QR कोड', 'QR ಕೋಡ್'],
    qr_help: ['Scan to open BotBrain with {place} as the start.', 'स्कैन करने पर BotBrain {place} से शुरू होगा।', 'ಸ್ಕ್ಯಾನ್ ಮಾಡಿದರೆ BotBrain {place} ನಿಂದ ಆರಂಭವಾಗುತ್ತದೆ.'],
    qr_local: ['This code only works on this computer. Put the app online and set PUBLIC_URL to make codes for phones.', 'यह कोड सिर्फ़ इसी कंप्यूटर पर चलेगा। फ़ोन के लिए ऐप को ऑनलाइन रखें और PUBLIC_URL सेट करें।', 'ಈ ಕೋಡ್ ಈ ಕಂಪ್ಯೂಟರ್‌ನಲ್ಲಿ ಮಾತ್ರ ಕೆಲಸ ಮಾಡುತ್ತದೆ. ಫೋನ್‌ಗಳಿಗಾಗಿ ಆ್ಯಪ್ ಅನ್ನು ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಇರಿಸಿ PUBLIC_URL ಹೊಂದಿಸಿ.'],
    download: ['Download', 'डाउनलोड', 'ಡೌನ್‌ಲೋಡ್'],
    close: ['Close', 'बंद करें', 'ಮುಚ್ಚಿ'],

    // Closed destination
    is_closed: ['{place} is closed now and opens at {opens}.', '{place} अभी बंद है, {opens} पर खुलेगा।', '{place} ಈಗ ಮುಚ್ಚಿದೆ, {opens} ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ.'],
    is_construction: ['{place} is under construction.', '{place} अभी बन रहा है।', '{place} ಇನ್ನೂ ನಿರ್ಮಾಣ ಹಂತದಲ್ಲಿದೆ.'],
    instead: ['Nearest open alternative: {name}, {distance} m.', 'सबसे पास का खुला विकल्प: {name}, {distance} मी।', 'ಹತ್ತಿರದ ತೆರೆದ ಪರ್ಯಾಯ: {name}, {distance} ಮೀ.'],
    no_instead: ['I know no other open place for this.', 'इसके लिए मुझे कोई और खुली जगह नहीं पता।', 'ಇದಕ್ಕಾಗಿ ಬೇರೆ ತೆರೆದ ಸ್ಥಳ ನನಗೆ ತಿಳಿದಿಲ್ಲ.'],
    go_to: ['Go to {name}', '{name} चलें', '{name} ಗೆ ಹೋಗಿ'],

    // Map
    map: ['Campus map', 'कैंपस का नक्शा', 'ಕ್ಯಾಂಪಸ್ ನಕ್ಷೆ'],
    map_loading: ['Loading the campus map...', 'नक्शा लोड हो रहा है...', 'ನಕ್ಷೆ ಲೋಡ್ ಆಗುತ್ತಿದೆ...'],
    map_offline: ['The map needs an internet connection. Routes, chat and comparisons still work.', 'नक्शे के लिए इंटरनेट चाहिए। रास्ते, चैट और तुलना फिर भी चलेंगे।', 'ನಕ್ಷೆಗೆ ಇಂಟರ್ನೆಟ್ ಬೇಕು. ದಾರಿ, ಚಾಟ್ ಮತ್ತು ಹೋಲಿಕೆ ಕೆಲಸ ಮಾಡುತ್ತವೆ.'],
    satellite: ['Satellite view', 'सैटेलाइट दृश्य', 'ಉಪಗ್ರಹ ನೋಟ'],
    state_start: ['start', 'शुरुआत', 'ಆರಂಭ'],
    state_goal: ['destination', 'मंज़िल', 'ಗಮ್ಯ'],
    state_via: ['stop', 'पड़ाव', 'ನಿಲುಗಡೆ'],
    state_current: ['visiting now', 'अभी यहाँ', 'ಈಗ ಇಲ್ಲಿ'],
    state_frontier: ['waiting', 'इंतज़ार में', 'ಕಾಯುತ್ತಿದೆ'],
    state_visited: ['visited', 'देखा गया', 'ನೋಡಲಾಗಿದೆ'],

    // Visualiser
    vis_label: ['Search visualiser', 'खोज दृश्य', 'ಹುಡುಕಾಟ ನೋಟ'],
    vis_title: ['How {algorithm} searched', '{algorithm} ने कैसे खोजा', '{algorithm} ಹೇಗೆ ಹುಡುಕಿತು'],
    vis_step: ['Step {n} of {all}: visiting {place}.', 'कदम {n}/{all}: {place} पर।', 'ಹಂತ {n}/{all}: {place}.'],
    vis_first: ['The search begins here.', 'खोज यहाँ से शुरू होती है।', 'ಹುಡುಕಾಟ ಇಲ್ಲಿಂದ ಆರಂಭ.'],
    vis_last: ['This is the destination, so the search stops.', 'यही मंज़िल है, इसलिए खोज रुकती है।', 'ಇದೇ ಗಮ್ಯ, ಆದ್ದರಿಂದ ಹುಡುಕಾಟ ನಿಲ್ಲುತ್ತದೆ.'],
    why_BFS: ['It was at the front of the queue.', 'यह कतार में सबसे आगे था।', 'ಇದು ಸರತಿಯ ಮುಂಭಾಗದಲ್ಲಿತ್ತು.'],
    why_DFS: ['It was on top of the stack.', 'यह स्टैक में सबसे ऊपर था।', 'ಇದು ಸ್ಟ್ಯಾಕ್‌ನ ಮೇಲ್ಭಾಗದಲ್ಲಿತ್ತು.'],
    why_UCS: ['It had the lowest cost so far: g = {g} {unit}.', 'इसकी अब तक की लागत सबसे कम थी: g = {g} {unit}।', 'ಇದರ ಈವರೆಗಿನ ವೆಚ್ಚ ಅತಿ ಕಡಿಮೆ: g = {g} {unit}.'],
    'why_A*': ['It had the lowest f: g {g} + h {h} = {f}.', 'इसका f सबसे कम था: g {g} + h {h} = {f}।', 'ಇದರ f ಅತಿ ಕಡಿಮೆ: g {g} + h {h} = {f}.'],
    list_BFS: ['Queue, front first', 'कतार, आगे से', 'ಸರತಿ, ಮುಂದಿನಿಂದ'],
    list_DFS: ['Stack, top first', 'स्टैक, ऊपर से', 'ಸ್ಟ್ಯಾಕ್, ಮೇಲಿನಿಂದ'],
    list_UCS: ['Priority queue, lowest g first', 'प्राथमिकता कतार, सबसे कम g पहले', 'ಆದ್ಯತಾ ಸರತಿ, ಕಡಿಮೆ g ಮೊದಲು'],
    'list_A*': ['Priority queue, lowest f first', 'प्राथमिकता कतार, सबसे कम f पहले', 'ಆದ್ಯತಾ ಸರತಿ, ಕಡಿಮೆ f ಮೊದಲು'],
    visited_list: ['Visited, in order', 'देखी गई, क्रम से', 'ನೋಡಿದವು, ಕ್ರಮವಾಗಿ'],
    now: ['Now', 'अभी', 'ಈಗ'],
    frontier: ['Waiting (frontier)', 'इंतज़ार में (frontier)', 'ಕಾಯುತ್ತಿರುವವು (frontier)'],
    visited: ['Visited', 'देखी गई', 'ನೋಡಿದವು'],
    empty: ['Empty', 'खाली', 'ಖಾಲಿ'],
    play: ['Play', 'चलाएँ', 'ಪ್ಲೇ'],
    pause: ['Pause', 'रोकें', 'ವಿರಾಮ'],
    previous: ['Previous step', 'पिछला कदम', 'ಹಿಂದಿನ ಹಂತ'],
    next: ['Next step', 'अगला कदम', 'ಮುಂದಿನ ಹಂತ'],
    step: ['Step', 'कदम', 'ಹಂತ'],
    speed: ['Speed', 'गति', 'ವೇಗ'],
    vis_close: ['Close the visualiser', 'खोज दृश्य बंद करें', 'ಹುಡುಕಾಟ ನೋಟ ಮುಚ್ಚಿ'],

    // Compare
    my_trip: ['My trip', 'मेरी यात्रा', 'ನನ್ನ ಪ್ರಯಾಣ'],
    samples: ['3 sample trips', '3 नमूना यात्राएँ', '3 ಮಾದರಿ ಪ್ರಯಾಣಗಳು'],
    compare_empty: ['Choose two different places in the Route tab to compare all four algorithms on your trip.', 'अपनी यात्रा पर चारों एल्गोरिदम की तुलना के लिए रास्ता टैब में दो अलग जगहें चुनें।', 'ನಿಮ್ಮ ಪ್ರಯಾಣದಲ್ಲಿ ನಾಲ್ಕೂ ಅಲ್ಗಾರಿದಮ್ ಹೋಲಿಸಲು ದಾರಿ ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಎರಡು ಬೇರೆ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ.'],
    distance: ['Distance', 'दूरी', 'ದೂರ'],
    time: ['Time', 'समय', 'ಸಮಯ'],
    explored_short: ['Explored', 'देखी गई', 'ನೋಡಿದವು'],
    all_best: ['All four found the best route here.', 'यहाँ चारों ने सबसे अच्छा रास्ता खोजा।', 'ಇಲ್ಲಿ ನಾಲ್ಕೂ ಅತ್ಯುತ್ತಮ ದಾರಿ ಹುಡುಕಿದವು.'],
    some_best: ['{names} found the best route.', '{names} ने सबसे अच्छा रास्ता खोजा।', '{names} ಅತ್ಯುತ್ತಮ ದಾರಿ ಹುಡುಕಿದವು.'],
    was_longer: ['{name} was {n} m longer.', '{name} {n} मी लंबा था।', '{name} {n} ಮೀ ಹೆಚ್ಚು ಉದ್ದ.'],
    was_slower: ['{name} was {n} min slower.', '{name} {n} मिनट धीमा था।', '{name} {n} ನಿಮಿಷ ನಿಧಾನ.'],
    fewest: ['{names} explored the fewest places ({n}).', '{names} ने सबसे कम जगहें देखीं ({n})।', '{names} ಅತಿ ಕಡಿಮೆ ಸ್ಥಳಗಳನ್ನು ನೋಡಿದವು ({n}).'],
    and: [' and ', ' और ', ' ಮತ್ತು '],

    // Chat
    chat_hello: ['Hi! Tell me where you are and where you want to go. Typos are fine.', 'नमस्ते! बताइए आप कहाँ हैं और कहाँ जाना है।', 'ನಮಸ್ಕಾರ! ನೀವು ಎಲ್ಲಿದ್ದೀರಿ ಮತ್ತು ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು ಹೇಳಿ.'],
    chat_placeholder: ['Where do you want to go?', 'आप कहाँ जाना चाहते हैं?', 'ನೀವು ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?'],
    chat_log: ['Conversation', 'बातचीत', 'ಸಂಭಾಷಣೆ'],
    chat_wait: ['BotBrain is thinking', 'BotBrain सोच रहा है', 'BotBrain ಯೋಚಿಸುತ್ತಿದೆ'],
    send: ['Send message', 'संदेश भेजें', 'ಸಂದೇಶ ಕಳುಹಿಸಿ'],
    s_route: ['Hostel to Library', 'Hostel से Library', 'Hostel ನಿಂದ Library ಗೆ'],
    s_food: ['I need food', 'मुझे खाना चाहिए', 'ನನಗೆ ಊಟ ಬೇಕು'],
    s_hours: ['Library hours', 'Library का समय', 'Library ಸಮಯ'],
    s_compare: ['Compare algorithms', 'एल्गोरिदम की तुलना', 'ಅಲ್ಗಾರಿದಮ್ ಹೋಲಿಕೆ'],
    speak: ['Speak your message', 'बोलकर पूछें', 'ಮಾತನಾಡಿ ಕೇಳಿ'],
    stop_listening: ['Stop listening', 'सुनना बंद करें', 'ಕೇಳುವುದನ್ನು ನಿಲ್ಲಿಸಿ'],
    listening: ['Listening... Your browser may send the sound to its own speech service.', 'सुन रहे हैं... आपका ब्राउज़र आवाज़ अपनी स्पीच सेवा को भेज सकता है।', 'ಕೇಳುತ್ತಿದೆ... ನಿಮ್ಮ ಬ್ರೌಸರ್ ಧ್ವನಿಯನ್ನು ತನ್ನ ಸ್ಪೀಚ್ ಸೇವೆಗೆ ಕಳುಹಿಸಬಹುದು.'],
    'voice_not-allowed': ['The microphone is blocked. Allow it in your browser settings, or type instead.', 'माइक्रोफ़ोन बंद है। ब्राउज़र सेटिंग में अनुमति दें, या लिखें।', 'ಮೈಕ್ರೊಫೋನ್ ನಿರ್ಬಂಧಿಸಲಾಗಿದೆ. ಬ್ರೌಸರ್ ಸೆಟ್ಟಿಂಗ್‌ನಲ್ಲಿ ಅನುಮತಿಸಿ, ಅಥವಾ ಬರೆಯಿರಿ.'],
    'voice_no-speech': ['I did not hear anything. Try again.', 'कुछ सुनाई नहीं दिया। फिर कोशिश करें।', 'ಏನೂ ಕೇಳಿಸಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'],
    voice_failed: ['Voice input is not working right now. Please type instead.', 'आवाज़ से लिखना अभी काम नहीं कर रहा। कृपया लिखें।', 'ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಈಗ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಬರೆಯಿರಿ.'],

    // Errors made on the page
    offline: ['I could not reach the server. Check that it is running, then try again.', 'सर्वर से संपर्क नहीं हुआ। देखें कि वह चल रहा है, फिर कोशिश करें।', 'ಸರ್ವರ್ ತಲುಪಲು ಆಗಲಿಲ್ಲ. ಅದು ಚಾಲನೆಯಲ್ಲಿದೆಯೇ ನೋಡಿ, ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'],
    server_error: ['Something went wrong on the server. Please try again.', 'सर्वर पर कुछ गड़बड़ हुई। फिर कोशिश करें।', 'ಸರ್ವರ್‌ನಲ್ಲಿ ಏನೋ ತಪ್ಪಾಗಿದೆ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'],
};

const saved = localStorage.getItem('language');
export const language = LANGUAGES.some(([code]) => code === saved) ? saved : 'en';
const column = LANGUAGES.findIndex(([code]) => code === language);
export const speechCode = LANGUAGES[column][2];

/** The text for `key`, with {name} blanks filled in. */
export function t(key, values = {}) {
    return TEXT[key][column].replace(/\{(\w+)\}/g, (_, name) => values[name]);
}

/** Fill in the words of index.html: data-t is visible text, data-t-label a spoken name. */
export function translatePage() {
    document.documentElement.lang = language;
    document.querySelectorAll('[data-t]').forEach(el => el.append(t(el.dataset.t)));
    document.querySelectorAll('[data-t-label]').forEach(el => {
        const text = t(el.dataset.tLabel);
        el.setAttribute('aria-label', text);
        if (el.tagName === 'BUTTON') el.title = text;
        if (el.tagName === 'INPUT') el.placeholder = text;
    });
}
