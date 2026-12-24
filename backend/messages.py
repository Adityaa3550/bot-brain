"""Every sentence the server can say, in English, Hindi and Kannada.

Building names, services and hours stay exactly as they are in campus_data.py in all
languages, because we have no official Hindi or Kannada names for them.
TODO(aditya): ask native speakers to check the Hindi and Kannada lines.
"""
from contextvars import ContextVar

LANGUAGES = ("en", "hi", "kn")

# WHY a ContextVar: the server answers several people at once. Each request sees its own
# language, so one person's Hindi can never leak into another person's reply.
language = ContextVar("language", default="en")

# WHY a dict of tuples: one lookup finds a sentence, and its three languages sit side by
# side, so a missing translation is easy to see (and a test looks for it).
MESSAGES = {
    # Problems with a request
    "choose_places": ("Choose a start and a destination from the list.", "सूची से शुरुआत और मंज़िल चुनें।", "ಪಟ್ಟಿಯಿಂದ ಆರಂಭ ಮತ್ತು ಗಮ್ಯಸ್ಥಾನ ಆಯ್ಕೆಮಾಡಿ."),
    "choose_need": ("Choose what you are looking for from the list.", "सूची से चुनें कि आपको क्या चाहिए।", "ನಿಮಗೆ ಏನು ಬೇಕು ಎಂದು ಪಟ್ಟಿಯಿಂದ ಆಯ್ಕೆಮಾಡಿ."),
    "unknown_algorithm": ("Unknown algorithm. Use BFS, DFS, UCS or A*.", "अनजान एल्गोरिदम। BFS, DFS, UCS या A* चुनें।", "ಅಪರಿಚಿತ ಅಲ್ಗಾರಿದಮ್. BFS, DFS, UCS ಅಥವಾ A* ಬಳಸಿ."),
    "unknown_preference": ("Unknown route type. Use shortest, fastest or step-free.", "अनजान रास्ते का प्रकार।", "ಅಪರಿಚಿತ ಮಾರ್ಗದ ಪ್ರಕಾರ."),
    "same_place": ("You are already there. Choose two different places.", "आप वहीं हैं। दो अलग जगहें चुनें।", "ನೀವು ಈಗಾಗಲೇ ಅಲ್ಲಿದ್ದೀರಿ. ಎರಡು ಬೇರೆ ಸ್ಥಳಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ."),
    "too_many_stops": ("A trip can have at most {most} places.", "एक यात्रा में ज़्यादा से ज़्यादा {most} जगहें हो सकती हैं।", "ಒಂದು ಪ್ರಯಾಣದಲ್ಲಿ ಗರಿಷ್ಠ {most} ಸ್ಥಳಗಳು ಇರಬಹುದು."),
    "no_path": ("There is no walking path from {start} to {goal} on my map.", "मेरे नक्शे पर {start} से {goal} तक कोई पैदल रास्ता नहीं है।", "ನನ್ನ ನಕ್ಷೆಯಲ್ಲಿ {start} ನಿಂದ {goal} ಗೆ ನಡೆಯುವ ದಾರಿ ಇಲ್ಲ."),
    "no_path_closed": ("With the closed paths, there is no way from {start} to {goal}. Reopen a path to continue.", "बंद रास्तों की वजह से {start} से {goal} तक कोई रास्ता नहीं है। आगे बढ़ने के लिए कोई रास्ता खोलें।", "ಮುಚ್ಚಿದ ದಾರಿಗಳಿಂದಾಗಿ {start} ನಿಂದ {goal} ಗೆ ದಾರಿ ಇಲ್ಲ. ಮುಂದುವರಿಯಲು ಒಂದು ದಾರಿಯನ್ನು ತೆರೆಯಿರಿ."),
    "no_path_need": ("I can't find a walking path from {start} to a place for {need}.", "{start} से {need} की किसी जगह तक रास्ता नहीं मिला।", "{start} ನಿಂದ {need} ಸಿಗುವ ಸ್ಥಳಕ್ಕೆ ದಾರಿ ಸಿಗಲಿಲ್ಲ."),
    "no_step_data": ("I don't know yet which paths have steps, so I can't promise a step-free route.", "मुझे अभी नहीं पता कि किन रास्तों पर सीढ़ियाँ हैं, इसलिए मैं बिना सीढ़ी वाला रास्ता पक्का नहीं बता सकता।", "ಯಾವ ದಾರಿಗಳಲ್ಲಿ ಮೆಟ್ಟಿಲುಗಳಿವೆ ಎಂದು ನನಗೆ ಇನ್ನೂ ತಿಳಿದಿಲ್ಲ, ಆದ್ದರಿಂದ ಮೆಟ್ಟಿಲಿಲ್ಲದ ದಾರಿಯನ್ನು ಖಚಿತವಾಗಿ ಹೇಳಲಾರೆ."),
    "empty_message": ("Please type a message.", "कृपया संदेश लिखें।", "ದಯವಿಟ್ಟು ಸಂದೇಶ ಬರೆಯಿರಿ."),
    "long_message": ("Please keep messages under {most} characters.", "कृपया संदेश {most} अक्षरों से छोटा रखें।", "ದಯವಿಟ್ಟು ಸಂದೇಶವನ್ನು {most} ಅಕ್ಷರಗಳೊಳಗೆ ಇರಿಸಿ."),

    # Hours
    "always_open": ("open 24/7", "24/7 खुला", "24/7 ತೆರೆದಿರುತ್ತದೆ"),
    "construction": ("Under Construction", "निर्माणाधीन", "ನಿರ್ಮಾಣ ಹಂತದಲ್ಲಿದೆ"),
    "events_only": ("open only for events", "सिर्फ़ कार्यक्रमों के समय खुला", "ಕಾರ್ಯಕ್ರಮಗಳಿಗೆ ಮಾತ್ರ ತೆರೆದಿರುತ್ತದೆ"),
    "open_now": ("{hours} (open now, by the listed hours)", "{hours} (दिए गए समय के अनुसार अभी खुला है)", "{hours} (ನೀಡಿರುವ ಸಮಯದಂತೆ ಈಗ ತೆರೆದಿದೆ)"),
    "closed_now": ("{hours} (closed now, by the listed hours)", "{hours} (दिए गए समय के अनुसार अभी बंद है)", "{hours} (ನೀಡಿರುವ ಸಮಯದಂತೆ ಈಗ ಮುಚ್ಚಿದೆ)"),
    "open_at": ("{hours} (open at {time}, by the listed hours)", "{hours} ({time} पर खुला रहेगा)", "{hours} ({time} ಕ್ಕೆ ತೆರೆದಿರುತ್ತದೆ)"),
    "closed_at": ("{hours} (closed at {time}, by the listed hours)", "{hours} ({time} पर बंद रहेगा)", "{hours} ({time} ಕ್ಕೆ ಮುಚ್ಚಿರುತ್ತದೆ)"),
    "building": ("{name}: {services}. Hours: {hours}.", "{name}: {services}. समय: {hours}।", "{name}: {services}. ಸಮಯ: {hours}."),
    "hours": ("{name}: {hours}.", "{name}: {hours}।", "{name}: {hours}."),

    # A closed destination
    "is_closed": ("{place} is closed now and opens at {opens}.", "{place} अभी बंद है, {opens} पर खुलेगा।", "{place} ಈಗ ಮುಚ್ಚಿದೆ, {opens} ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ."),
    "is_construction": ("{place} is under construction.", "{place} अभी बन रहा है।", "{place} ಇನ್ನೂ ನಿರ್ಮಾಣ ಹಂತದಲ್ಲಿದೆ."),
    "go_instead": ("The nearest open alternative is {name}, {distance} m away.", "सबसे पास का खुला विकल्प {name} है, {distance} मी दूर।", "ಹತ್ತಿರದ ತೆರೆದ ಪರ್ಯಾಯ {name}, {distance} ಮೀ ದೂರ."),
    "already_instead": ("{name}, where you are, is an open alternative.", "आप {name} पर हैं, जो एक खुला विकल्प है।", "ನೀವು ಇರುವ {name} ತೆರೆದ ಪರ್ಯಾಯವಾಗಿದೆ."),
    "none_instead": ("I don't know another open place for {need}.", "{need} के लिए मुझे कोई और खुली जगह नहीं पता।", "{need} ಗಾಗಿ ಬೇರೆ ತೆರೆದ ಸ್ಥಳ ನನಗೆ ತಿಳಿದಿಲ್ಲ."),

    # Routes in the chat
    "title": ("{start} to {goal}", "{start} से {goal}", "{start} ನಿಂದ {goal} ಗೆ"),
    "route": ("{title}: {distance} m, about {minutes} min. Found with {algorithm}, {explored} places explored.", "{title}: {distance} मी, लगभग {minutes} मिनट। {algorithm} से मिला, {explored} जगहें देखी गईं।", "{title}: {distance} ಮೀ, ಸುಮಾರು {minutes} ನಿಮಿಷ. {algorithm} ಮೂಲಕ ಸಿಕ್ಕಿದೆ, {explored} ಸ್ಥಳಗಳನ್ನು ನೋಡಲಾಗಿದೆ."),
    "step": ("Walk {distance} m to {place}", "{place} तक {distance} मी चलें", "{place} ವರೆಗೆ {distance} ಮೀ ನಡೆಯಿರಿ"),
    "already_here": ("You are already at the {name}. {about}", "आप पहले से {name} पर हैं। {about}", "ನೀವು ಈಗಾಗಲೇ {name} ನಲ್ಲಿದ್ದೀರಿ. {about}"),
    "left_out": ("I don't have {name} on my campus map, so I left it out.", "{name} मेरे नक्शे पर नहीं है, इसलिए मैंने उसे छोड़ दिया।", "{name} ನನ್ನ ನಕ್ಷೆಯಲ್ಲಿ ಇಲ್ಲ, ಆದ್ದರಿಂದ ಅದನ್ನು ಬಿಟ್ಟಿದ್ದೇನೆ."),
    "cannot_avoid": ("I can't avoid a place from the chat, so I left that out. You can close a path on the map instead.", "मैं चैट से किसी जगह से बचकर रास्ता नहीं दे सकता, इसलिए वह हिस्सा छोड़ दिया। आप नक्शे पर रास्ता बंद कर सकते हैं।", "ಚಾಟ್‌ನಿಂದ ಒಂದು ಸ್ಥಳವನ್ನು ತಪ್ಪಿಸಲು ಆಗುವುದಿಲ್ಲ, ಆದ್ದರಿಂದ ಅದನ್ನು ಬಿಟ್ಟಿದ್ದೇನೆ. ನಕ್ಷೆಯಲ್ಲಿ ದಾರಿಯನ್ನು ಮುಚ್ಚಬಹುದು."),
    "same_speed": ("All paths have the same walking speed for now, so the fastest route is also the shortest.", "अभी सभी रास्तों की चलने की गति एक जैसी है, इसलिए सबसे तेज़ रास्ता ही सबसे छोटा है।", "ಸದ್ಯ ಎಲ್ಲ ದಾರಿಗಳ ನಡಿಗೆಯ ವೇಗ ಒಂದೇ, ಆದ್ದರಿಂದ ವೇಗದ ದಾರಿಯೇ ಚಿಕ್ಕ ದಾರಿ."),
    "nearest": ("The nearest place for {need} is the {name}.", "{need} के लिए सबसे पास की जगह {name} है।", "{need} ಗೆ ಹತ್ತಿರದ ಸ್ಥಳ {name}."),
    "one_route": ("There is only one route from {start} to {goal} on my map: {distance} m, about {minutes} min.", "मेरे नक्शे पर {start} से {goal} का एक ही रास्ता है: {distance} मी, लगभग {minutes} मिनट।", "ನನ್ನ ನಕ್ಷೆಯಲ್ಲಿ {start} ನಿಂದ {goal} ಗೆ ಒಂದೇ ದಾರಿ ಇದೆ: {distance} ಮೀ, ಸುಮಾರು {minutes} ನಿಮಿಷ."),
    "other_routes": ("Other ways from {start} to {goal}:", "{start} से {goal} के दूसरे रास्ते:", "{start} ನಿಂದ {goal} ಗೆ ಬೇರೆ ದಾರಿಗಳು:"),
    "way": ("{distance} m, about {minutes} min: {path}", "{distance} मी, लगभग {minutes} मिनट: {path}", "{distance} ಮೀ, ಸುಮಾರು {minutes} ನಿಮಿಷ: {path}"),
    "best_route": ("The shortest route is {distance} m: {path}", "सबसे छोटा रास्ता {distance} मी है: {path}", "ಅತಿ ಚಿಕ್ಕ ದಾರಿ {distance} ಮೀ: {path}"),
    "best_route_fastest": ("The fastest route is {distance} m: {path}", "सबसे तेज़ रास्ता {distance} मी है: {path}", "ಅತಿ ವೇಗದ ದಾರಿ {distance} ಮೀ: {path}"),
    "best_route_step-free": ("The shortest step-free route is {distance} m: {path}", "बिना सीढ़ी वाला सबसे छोटा रास्ता {distance} मी है: {path}", "ಮೆಟ್ಟಿಲಿಲ್ಲದ ಅತಿ ಚಿಕ್ಕ ದಾರಿ {distance} ಮೀ: {path}"),
    "compare_row": ("{algorithm}: {distance} m, {explored} explored", "{algorithm}: {distance} मी, {explored} जगहें देखीं", "{algorithm}: {distance} ಮೀ, {explored} ಸ್ಥಳಗಳು"),
    "compare_end": ("UCS and A* always give the shortest distance. BFS finds the fewest stops, and DFS takes the first route it finds.", "UCS और A* हमेशा सबसे छोटी दूरी देते हैं। BFS सबसे कम पड़ाव वाला रास्ता देता है, और DFS जो रास्ता पहले मिले वही लेता है।", "UCS ಮತ್ತು A* ಯಾವಾಗಲೂ ಅತಿ ಕಡಿಮೆ ದೂರ ಕೊಡುತ್ತವೆ. BFS ಕಡಿಮೆ ನಿಲ್ದಾಣಗಳ ದಾರಿ ಹುಡುಕುತ್ತದೆ, DFS ಮೊದಲು ಸಿಕ್ಕ ದಾರಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ."),
    "compare_end_fastest": ("UCS and A* always give the quickest route here. BFS finds the fewest stops, and DFS takes the first route it finds.", "यहाँ UCS और A* हमेशा सबसे तेज़ रास्ता देते हैं। BFS सबसे कम पड़ाव वाला रास्ता देता है, और DFS जो रास्ता पहले मिले वही लेता है।", "ಇಲ್ಲಿ UCS ಮತ್ತು A* ಯಾವಾಗಲೂ ಅತಿ ವೇಗದ ದಾರಿ ಕೊಡುತ್ತವೆ. BFS ಕಡಿಮೆ ನಿಲ್ದಾಣಗಳ ದಾರಿ ಹುಡುಕುತ್ತದೆ, DFS ಮೊದಲು ಸಿಕ್ಕ ದಾರಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ."),

    # Conversation
    "help": ("I can find routes with several stops, compare the search algorithms, suggest other ways, find the nearest facility, and tell you about buildings and opening hours. Try one of these:", "मैं कई पड़ावों वाले रास्ते ढूँढ सकता हूँ, एल्गोरिदम की तुलना कर सकता हूँ, दूसरे रास्ते और सबसे पास की सुविधा बता सकता हूँ, और इमारतों व उनके समय की जानकारी दे सकता हूँ। इनमें से कुछ आज़माएँ:", "ನಾನು ಹಲವು ನಿಲ್ದಾಣಗಳ ದಾರಿ ಹುಡುಕಬಲ್ಲೆ, ಅಲ್ಗಾರಿದಮ್‌ಗಳನ್ನು ಹೋಲಿಸಬಲ್ಲೆ, ಬೇರೆ ದಾರಿ ಮತ್ತು ಹತ್ತಿರದ ಸೌಲಭ್ಯ ಹೇಳಬಲ್ಲೆ, ಕಟ್ಟಡಗಳು ಮತ್ತು ಸಮಯದ ಮಾಹಿತಿ ಕೊಡಬಲ್ಲೆ. ಇವುಗಳಲ್ಲಿ ಒಂದನ್ನು ಪ್ರಯತ್ನಿಸಿ:"),
    "welcome": ("You're welcome! Anywhere else you need to go?", "आपका स्वागत है! क्या कहीं और जाना है?", "ಪರವಾಗಿಲ್ಲ! ಬೇರೆ ಎಲ್ಲಿಗಾದರೂ ಹೋಗಬೇಕೇ?"),
    "goodbye": ("Goodbye, and have a good walk!", "अलविदा, सफ़र अच्छा रहे!", "ಹೋಗಿ ಬನ್ನಿ, ಶುಭ ಪ್ರಯಾಣ!"),
    "hello": ("Hi! I'm BotBrain. Where would you like to go?", "नमस्ते! मैं BotBrain हूँ। आप कहाँ जाना चाहते हैं?", "ನಮಸ್ಕಾರ! ನಾನು BotBrain. ನೀವು ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?"),
    "not_understood": ("Sorry, I didn't understand that. I can help with routes, buildings and opening hours.", "माफ़ कीजिए, मैं समझ नहीं पाया। मैं रास्तों, इमारतों और उनके समय में मदद कर सकता हूँ।", "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ. ನಾನು ದಾರಿ, ಕಟ್ಟಡಗಳು ಮತ್ತು ಸಮಯದ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."),
    "ask_which": ("Which one do you mean?", "आपका मतलब कौन सा है?", "ನೀವು ಯಾವುದನ್ನು ಹೇಳುತ್ತಿದ್ದೀರಿ?"),
    "ask_building": ("Which building?", "कौन सी इमारत?", "ಯಾವ ಕಟ್ಟಡ?"),
    "ask_start": ("Where are you now?", "आप अभी कहाँ हैं?", "ನೀವು ಈಗ ಎಲ್ಲಿದ್ದೀರಿ?"),
    "ask_goal": ("Where do you want to go?", "आप कहाँ जाना चाहते हैं?", "ನೀವು ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?"),
    "not_on_map": ("I don't have {name} on my campus map.", "{name} मेरे कैंपस नक्शे पर नहीं है।", "{name} ನನ್ನ ಕ್ಯಾಂಪಸ್ ನಕ್ಷೆಯಲ್ಲಿ ಇಲ್ಲ."),

    # Chat buttons
    "b_elsewhere": ("Go somewhere else", "कहीं और जाएँ", "ಬೇರೆ ಕಡೆ ಹೋಗಿ"),
    "b_other": ("Another route", "दूसरा रास्ता", "ಬೇರೆ ದಾರಿ"),
    "b_compare": ("Compare algorithms", "एल्गोरिदम की तुलना", "ಅಲ್ಗಾರಿದಮ್ ಹೋಲಿಕೆ"),
    "b_with": ("Show it with {algorithm}", "{algorithm} से दिखाएँ", "{algorithm} ಮೂಲಕ ತೋರಿಸಿ"),
    "b_back": ("Way back", "वापसी का रास्ता", "ಹಿಂದಿರುಗುವ ದಾರಿ"),
    "b_show": ("Show that route", "वह रास्ता दिखाएँ", "ಆ ದಾರಿ ತೋರಿಸಿ"),
    "b_shortest": ("Back to the shortest", "सबसे छोटा रास्ता", "ಅತಿ ಚಿಕ್ಕ ದಾರಿ"),
    "b_go": ("Directions there", "वहाँ का रास्ता", "ಅಲ್ಲಿಗೆ ದಾರಿ"),
    "b_go_instead": ("Go to {name} instead", "{name} चलें", "ಬದಲಿಗೆ {name} ಗೆ ಹೋಗಿ"),
    "b_about": ("About the {name}", "{name} की जानकारी", "{name} ಬಗ್ಗೆ"),
    "b_example": ("Hostel to Library", "Hostel से Library", "Hostel ನಿಂದ Library ಗೆ"),
    "b_food": ("I need food", "मुझे खाना चाहिए", "ನನಗೆ ಊಟ ಬೇಕು"),
    "b_hours": ("Library hours", "Library का समय", "Library ಸಮಯ"),

    # Needs, named inside other sentences
    "food": ("food", "खाने", "ಊಟ"),
    "medical help": ("medical help", "इलाज", "ವೈದ್ಯಕೀಯ ಸಹಾಯ"),
    "a place to study": ("a place to study", "पढ़ाई", "ಓದು"),
    "sports": ("sports", "खेल", "ಕ್ರೀಡೆ"),
    "admissions and fees": ("admissions and fees", "दाख़िले और फ़ीस", "ಪ್ರವೇಶ ಮತ್ತು ಶುಲ್ಕ"),
    "classrooms and labs": ("classrooms and labs", "कक्षाओं और लैब", "ತರಗತಿ ಮತ್ತು ಲ್ಯಾಬ್"),
}


def say(key, **values):
    """The sentence for `key` in the current person's language."""
    if values.get("need"):
        values["need"] = say(values["need"])
    return MESSAGES[key][LANGUAGES.index(language.get())].format(**values)
