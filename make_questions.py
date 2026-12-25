"""Write questions.json using only movies and phrases found in scripts.json."""
import json
import re

# (movie, question, phrase that should appear in the right passage)
QUESTIONS = [
    ("10 Things I Hate About You", "Which college does Kat want to attend?", "Sarah Lawrence"),
    ("12 Monkeys", "What wiped out most of humanity?", "virus"),
    ("127 Hours", "What traps Aron's arm?", "boulder"),
    ("17 Again", "What sport did Mike play in high school?", "basketball"),
    ("2001: A Space Odyssey", "What is the ship's computer called?", "HAL"),
    ("500 Days of Summer", "Where does Tom work?", "greeting card"),
    ("Abyss, The", "What kind of vessel sinks?", "submarine"),
    ("Airplane", "What does the doctor ask not to be called?", "Shirley"),
    ("Alien", "What is the name of the ship?", "Nostromo"),
    ("Alien", "What is the cat called?", "Jones"),
    ("Aliens", "What is the little girl called?", "Newt"),
    ("Amadeus", "Who is jealous of Mozart?", "Salieri"),
    ("American Beauty", "What does Ricky film floating in the wind?", "bag"),
    ("American Psycho", "Which band does Bateman talk about?", "Huey Lewis"),
    ("Armageddon", "What is heading toward Earth?", "asteroid"),
    ("As Good As It Gets", "What is the dog's name?", "Verdell"),
    ("Avatar", "What mineral are the humans mining?", "unobtanium"),
    ("Back to the Future", "What part makes time travel possible?", "flux capacitor"),
    ("Basic Instinct", "What is the murder weapon?", "ice pick"),
    ("Beautiful Mind, A", "What prize does Nash receive?", "Nobel"),
    ("Being John Malkovich", "What does Craig find behind the cabinet?", "portal"),
    ("Big Lebowski, The", "What did the intruders ruin?", "rug"),
    ("Black Swan", "Which ballet is being staged?", "Swan Lake"),
    ("Blade Runner", "What test detects replicants?", "Voight"),
    ("Braveheart", "What does Wallace shout for at the end?", "freedom"),
    ("Breakfast Club, The", "Why are the students at school on Saturday?", "detention"),
    ('Cars', 'What is the name of the trophy McQueen wants?', 'Piston Cup'),
    ('Casablanca', "What is the name of Rick's piano player?", 'Sam'),
    ('Cast Away', 'What does Chuck name the volleyball?', 'Wilson'),
    ('Chinatown', "What is Gittes' job about water?", 'water'),
    ('Clueless', "What is the heroine's name?", 'Cher'),
    ('Coraline', 'What do the other parents have instead of eyes?', 'buttons'),
    ('Dark Knight, The', "Who is Gotham's district attorney?", 'Harvey Dent'),
    ('Dead Poets Society', 'What Latin phrase does Keating teach?', 'carpe diem'),
    ('Die Hard', 'Which building is taken over?', 'Nakatomi'),
    ('Django Unchained', "What is Django's wife called?", 'Broomhilda'),
    ('Donnie Darko', 'What is the name of the man in the rabbit suit?', 'Frank'),
    ('E.T.', 'What does E.T. want to do?', 'phone home'),
    ('Fargo', 'What machine is used to dispose of a body?', 'chipper'),
    ('Fight Club', 'What is the first rule?', 'Fight Club'),
    ('Forrest Gump', 'What is life compared to?', 'box of chocolates'),
    ('Gattaca', 'What is used to identify people?', 'DNA'),
    ('Ghostbusters', 'What is the giant monster made of?', 'marshmallow'),
    ('Gladiator', 'Who is the new emperor?', 'Commodus'),
    ('Godfather, The', "What animal's head is found in a bed?", 'horse'),
    ('Good Will Hunting', 'Where does Will work as a janitor?', 'MIT'),
    ('Groundhog Day', 'Which town does Phil get stuck in?', 'Punxsutawney'),
    ('Inception', 'What object does Cobb use to test reality?', 'top'),
    ('Indiana Jones and the Raiders of the Lost Ark', 'What is Indy searching for?', 'Ark'),
    ('Interstellar', 'What do they travel through to reach another galaxy?', 'wormhole'),
    ('Jaws', 'What do they need that is bigger?', 'boat'),
    ('Juno', 'What news does Juno have to share?', 'pregnant'),
    ('Jurassic Park', 'What preserved the dinosaur DNA?', 'amber'),
    ('Kill Bill Volume 1 & 2', "Who makes the Bride's sword?", 'Hanzo'),
    ('La La Land', 'What kind of club does Sebastian want to open?', 'jazz'),
    ('Memento', 'What does Leonard use to remember things?', 'tattoo'),
    ('Pulp Fiction', 'What is a Quarter Pounder called in France?', 'Royale'),
    ('Rocky', "Who is Rocky's opponent?", 'Apollo'),
    ('Seven', 'What is the theme of the murders?', 'deadly sins'),
    ('Shawshank Redemption, The', 'What does Andy use to dig the tunnel?', 'rock hammer'),
    ('Shining, The', 'What word does Danny write?', 'redrum'),
    ('Shrek', 'Where does Shrek live?', 'swamp'),
    ('Silence of the Lambs', 'What did Lecter eat with the liver?', 'fava beans'),
    ('Sixth Sense, The', 'What does Cole say he sees?', 'dead people'),
    ('Social Network, The', "What were the twins' names?", 'Winklevoss'),
    ('Terminator', 'Who is the Terminator looking for?', 'Sarah Connor'),
    ('Titanic', 'What is the name of the necklace?', 'Heart of the Ocean'),
    ('Toy Story', 'Who is the new toy?', 'Buzz'),
    ('Truman Show, The', "What is the name of the show's creator?", 'Christof'),
    ('Up', 'What lifts the house?', 'balloons'),
    ('Whiplash', 'What instrument does Andrew play?', 'drum'),
    ('Zootropolis', "What is the rabbit's name?", 'Judy'),
]


def normalize(title):
    title = title.lower().strip()
    title = re.sub(r"^(.*), (the|a|an)$", r"\2 \1", title)
    return re.sub(r"[^a-z0-9]", "", title)


with open("scripts.json", encoding="utf-8") as f:
    movies = {normalize(m["title"]): m for m in json.load(f)}

cases, missing = [], []
for title, question, phrase in QUESTIONS:
    movie = movies.get(normalize(title))
    if movie and re.search(rf"\b{re.escape(phrase)}\b", movie["content"], re.IGNORECASE):
        cases.append({"question": question, "movie": movie["title"],
                      "answer_contains": phrase})
    else:
        reason = "phrase not found" if movie else "movie not scraped"
        missing.append({"question": question, "movie": title, "reason": reason})

with open("questions.json", "w", encoding="utf-8") as f:
    json.dump(cases, f, indent=2)
with open("missing.json", "w", encoding="utf-8") as f:
    json.dump(missing, f, indent=2)
print(f"Kept {len(cases)} of {len(QUESTIONS)} questions, {len(missing)} listed in missing.json")