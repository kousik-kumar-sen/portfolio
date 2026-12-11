import io
import json
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
    from PIL import Image
except ImportError:
    print("Missing packages. Run: pip install pymupdf pillow")
    sys.exit(1)

PDF_FILENAME = "ANIMATED MOVIES _261211_124103.pdf"
REVIEW_DATE = "2026-12-11"
MAX_WIDTH = 900
WEBP_QUALITY = 88

# (page_1_based, slug, title, year, rating, genres, verdict, impression, standout)
MOVIES = [
    (
        2,
        "ratatouille",
        "Ratatouille",
        2007,
        8.5,
        ["Animation", "Comedy", "Family"],
        "A warm, sharply written celebration of craft, taste, and refusing to let anyone shrink your ambition.",
        "Pixar turns an absurd premise about a rat in a Parisian kitchen into one of its smartest statements on creativity and passion. The pacing stays effortless, balancing slapstick kitchen chaos with genuine affection for food and artistry.",
        "Anton Ego's final monologue remains one of the sharpest defenses of creative risk ever written for an animated film, backed by Michael Giacchino's effortlessly Parisian score.",
    ),
    (
        3,
        "puss-in-boots-the-last-wish",
        "Puss in Boots: The Last Wish",
        2022,
        9.0,
        ["Animation", "Adventure", "Fantasy"],
        "Painterly action, real emotional weight, and an awesome, genuinely terrifying villain who steals every scene.",
        "This sequel punches far above expectations by pairing expressive, storybook-inspired animation with an honest look at mortality and pride. What truly elevates the entire film is its villain—Death (the Wolf) is genuinely awesome, intimidating, and unforgettable every single time he whistles onto the screen.",
        "The shift in frame rate during sword fights gives every duel kinetic punch, while Death's presence turns a fairy-tale quest into something with real suspense and stakes.",
    ),
    (
        5,
        "the-wild-robot",
        "The Wild Robot",
        2024,
        8.9,
        ["Animation", "Sci-Fi", "Adventure"],
        "A lush, heartfelt fable about learning to care beyond your programming in a wild, unforgiving world.",
        "Watching Roz adapt from a rigid utility unit into a fiercely devoted mother feels deeply earned because the film lets quiet visual moments carry the emotional weight. Its painterly brushwork makes every forest vista feel alive.",
        "The migration sequence and Kris Bowers' sweeping score deliver a soaring emotional peak without ever talking down to the audience.",
    ),
    (
        7,
        "up",
        "Up",
        2009,
        9.2,
        ["Animation", "Adventure", "Drama"],
        "The first fifteen minutes alone are enough to pull you completely in and bring tears to your eyes.",
        "Few films capture an entire lifetime of love, shared dreams, and grief as effortlessly as Up does right at the start—those opening fifteen minutes are enough to hold you completely and leave you fighting back tears. From there, Carl's reluctant adventure becomes a deeply moving story about letting go of the past without forgetting it.",
        "The wordless 'Married Life' montage is a masterclass in visual storytelling, and the quiet moment Carl reads Ellie's adventure book pays off every beat that came before it.",
    ),
    (
        9,
        "toy-story",
        "Toy Story",
        1995,
        9.0,
        ["Animation", "Comedy", "Adventure"],
        "The groundbreaking classic that proved computer animation could carry razor-sharp comedy and genuine heart.",
        "Decades later, Toy Story still works because its rivalry between Woody and Buzz is built on real insecurity rather than simple slapstick. Every scene moves with tight comic timing and crisp character dynamics.",
        "The dynamic between Woody's jealousy and Buzz's earnest delusion—especially the pizza-truck escape and Sid's room—keeps the original endlessly rewatchable.",
    ),
    (
        12,
        "toy-story-2",
        "Toy Story 2",
        1999,
        8.9,
        ["Animation", "Comedy", "Adventure"],
        "A rare sequel that expands the world while deepening the emotional stakes of being loved and outgrown.",
        "Rather than repeating the first film, Toy Story 2 confronts the painful question at the center of the series: is it worth being loved if you know it won't last forever? It weaves high-energy set pieces around a surprisingly poignant core.",
        "Jessie's backstory set to 'When She Loved Me' hits with unexpected weight, balanced by the inventive airport baggage-claim finale.",
    ),
    (
        13,
        "toy-story-3",
        "Toy Story 3",
        2010,
        9.4,
        ["Animation", "Adventure", "Drama"],
        "Easily the best movie in the Toy Story franchise—an unforgettable, tear-jerking farewell to childhood.",
        "Toy Story 3 stands firmly as the peak of the entire Toy Story franchise, blending a tense prison-break thriller at Sunnyside Daycare with a devastating meditation on growing up. Every character arc built across fifteen years lands with total precision.",
        "The incinerator sequence delivers genuine dread before giving way to Andy's final playtime with Bonnie—one of the most earned endings in cinema.",
    ),
    (
        15,
        "toy-story-4",
        "Toy Story 4",
        2019,
        8.8,
        ["Animation", "Comedy", "Adventure"],
        "A visually astonishing epilogue that gives Woody a thoughtful, bittersweet final chapter of his own.",
        "Even after the third film's near-perfect ending, Toy Story 4 justifies itself by zooming in on Woody's struggle to define his purpose once he's no longer the favorite. The lighting, dust, and fabric textures look almost tactile.",
        "Bo Peep's reinvention and Forky's existential panic add fresh comedic energy, while the quiet carnival goodbye feels honest and mature.",
    ),
    (
        17,
        "wall-e",
        "WALL-E",
        2008,
        9.5,
        ["Animation", "Sci-Fi", "Romance"],
        "A nearly dialogue-free sci-fi masterpiece that says more with two expressive lenses than most scripts say in two hours.",
        "WALL-E opens with forty minutes of pure visual cinema—lonely, tender, and darkly funny—before widening into a sharp warning about convenience and passivity. Ben Burtt's sound design gives both robots unmistakable souls.",
        "The zero-gravity fire-extinguisher dance through space is pure movie magic, turning a tiny rusted trash compactor into one of cinema's great romantics.",
    ),
    (
        19,
        "coco",
        "Coco",
        2017,
        9.8,
        ["Animation", "Family", "Music"],
        "Dazzling in color, rich in heritage, and devastating in how it turns music into memory and family.",
        "Coco builds one of the most vibrant, breathtaking worlds Pixar has ever put on screen, yet never loses sight of its intimate family story. Its mystery unfolds cleanly and sets up an emotional finale that hits harder every time you watch it.",
        "The final rendition of 'Remember Me' with Mama Coco transforms a catchy tune into one of the most moving scenes in animated history.",
    ),
    (
        21,
        "inside-out",
        "Inside Out",
        2015,
        9.5,
        ["Animation", "Comedy", "Drama"],
        "An inventive, deeply empathetic blueprint of growing up that honors the quiet necessity of sadness.",
        "Inside Out takes an abstract concept—the mechanics of memory and emotion—and makes it effortlessly intuitive, hilarious, and heartbreaking. Its central realization that joy cannot work alone gives the film lasting wisdom.",
        "Bing Bong's sacrifice in the Memory Dump and Riley's honest breakdown with her parents elevate the story far beyond clever world-building.",
    ),
    (
        23,
        "inside-out-2",
        "Inside Out 2",
        2024,
        9.3,
        ["Animation", "Comedy", "Drama"],
        "A sharp, relatable follow-up that captures teenage anxiety with remarkable honesty and warmth.",
        "Introducing Anxiety as a well-meaning force that spirals out of control gives this sequel real psychological resonance. It expands headquarters seamlessly while keeping Joy's own growth right at the heart of the story.",
        "The panic-attack climax during the hockey scrimmage visualizes racing thoughts with startling accuracy, leading into a grounded, comforting resolution.",
    ),
    (
        25,
        "kung-fu-panda",
        "Kung Fu Panda",
        2008,
        9.0,
        ["Animation", "Action", "Comedy"],
        "A joyful, surprisingly sincere martial-arts epic backed by crisp choreography and an iconic score.",
        "What starts as a goofy underdog comedy turns into a genuinely respectful wuxia story about self-acceptance and discipline. Jack Black's warmth makes Po's transformation feel both hilarious and inspiring.",
        "Tai Lung's prison escape and the bridge showdown showcase exhilarating action framing, elevated by Hans Zimmer and John Powell's thunderous theme.",
    ),
    (
        27,
        "kung-fu-panda-2",
        "Kung Fu Panda 2",
        2011,
        9.1,
        ["Animation", "Action", "Drama"],
        "Darker, richer, and emotionally deeper—anchoring spectacular martial-arts action in the search for inner peace.",
        "The sequel raises the dramatic stakes with Lord Shen, a sharp, theatrical villain tied directly to Po's forgotten past. Blending 2D shadow-puppet flashbacks with fluid 3D combat gives the film striking visual identity.",
        "Po catching and redirecting cannonballs in the harbor finale delivers a transcendent payoff to his journey toward inner peace.",
    ),
    (
        29,
        "kung-fu-panda-3",
        "Kung Fu Panda 3",
        2016,
        9.2,
        ["Animation", "Action", "Adventure"],
        "A vibrant, heartfelt culmination of Po's journey from clumsy student to confident master.",
        "Kung Fu Panda 3 brings full-circle closure to Po's identity by uniting his adoptive and biological fathers while asking him to teach others what makes them unique. Its color palette in the Spirit Realm is breathtaking.",
        "Kai's heavy, booming entrance theme and the panda village rally turn the finale into a bright, celebratory payoff for the original trilogy.",
    ),
    (
        31,
        "kung-fu-panda-4",
        "Kung Fu Panda 4",
        2024,
        9.0,
        ["Animation", "Action", "Comedy"],
        "Fast-paced, energetic martial-arts fun that passes the torch while keeping Po's charm front and center.",
        "Taking Po out of the Valley of Peace into the bustling streets of Juniper City injects fresh energy and crisp buddy-comedy momentum. It stays lively, colorful, and consistently entertaining from start to finish.",
        "The Chameleon's shapeshifting showdown and the playful chemistry between Po and Zhen keep the action inventive and light on its feet.",
    ),
    (
        33,
        "grave-of-the-fireflies",
        "Grave of the Fireflies",
        1988,
        9.9,
        ["Animation", "Drama", "War"],
        "An unflinching, shattering masterpiece of empathy that stays etched in your memory forever.",
        "Isao Takahata refuses easy sentimentality, presenting the human cost of war through two siblings simply trying to survive and hold onto brief flashes of childhood joy. Every quiet detail—from fruit drops to fireflies in a dark shelter—carries immense weight.",
        "Its quiet restraint and refusal to look away make it one of the most devastating anti-war films ever made, animated or live-action.",
    ),
    (
        35,
        "spirited-away",
        "Spirited Away",
        2001,
        8.7,
        ["Animation", "Fantasy", "Adventure"],
        "A dreamlike, hand-drawn wonder overflowing with imagination, atmosphere, and quiet resilience.",
        "Hayao Miyazaki builds a spirit bathhouse so dense with lived-in detail that every corner feels like its own myth. Watching Chihiro shed her fear and earn her footing without losing her kindness anchors the surreal magic.",
        "The silent, rain-washed train ride across the flooded sea remains one of the most hypnotic and atmospheric sequences in animation.",
    ),
    (
        37,
        "your-name",
        "Your Name",
        2016,
        9.6,
        ["Animation", "Romance", "Fantasy"],
        "Luminous visuals, an electrifying twist, and a soaring score woven into an unforgettable story of longing.",
        "Makoto Shinkai starts with a playful body-swap premise and deftly pivots into a sweeping, high-stakes race against time and fate. Every frame—skies, train stations, twilight horizons—looks painted with light.",
        "The golden-hour twilight reunion on the crater rim and RADWIMPS' driving soundtrack turn emotional yearning into pure spectacle.",
    ),
    (
        39,
        "a-silent-voice",
        "A Silent Voice",
        2016,
        9.4,
        ["Animation", "Drama", "Romance"],
        "A raw, deeply humane portrait of guilt, forgiveness, and learning how to listen to others and yourself.",
        "Naoko Yamada approaches bullying, isolation, and self-loathing with remarkable sensitivity, never letting its protagonist off the hook too easily. The visual motif of X-marks over strangers' faces communicates social anxiety without over-explaining.",
        "The quiet sound design, expressive framing, and final moment where the X-marks finally fall away deliver an overwhelmingly earned catharsis.",
    ),
    (
        41,
        "moana",
        "Moana",
        2016,
        8.8,
        ["Animation", "Adventure", "Family"],
        "Sun-drenched ocean animation, infectious songs, and a fearless heroine charting her own horizon.",
        "Moana combines sparkling water simulation with an empowering voyage rooted in heritage and curiosity. The bickering chemistry between Moana and Maui keeps the adventure brisk, funny, and full of warmth.",
        "'How Far I'll Go' and the quiet, compassionate confrontation with Te Ka turn a mythic quest into a stirring personal triumph.",
    ),
    (
        43,
        "zootopia",
        "Zootopia",
        2016,
        9.0,
        ["Animation", "Comedy", "Mystery"],
        "A razor-sharp buddy-cop mystery tucked inside one of Disney's cleverest, most detailed cities.",
        "Zootopia works on two levels at once: a genuinely well-plotted detective noir and a witty, thoughtful look at prejudice and assumptions. Judy Hopps and Nick Wilde bounce off each other with effortless comedic rhythm.",
        "The multi-climate city design and the iconic DMV sloth scene sit seamlessly alongside a smart, twist-filled mystery.",
    ),
    (
        45,
        "if-2024",
        "IF",
        2024,
        8.6,
        ["Comedy", "Family", "Fantasy"],
        "A gentle, whimsical reminder that the imagination we outgrow never truly leaves us behind.",
        "John Krasinski leans into unabashed sincerity, crafting a cozy, nostalgic fantasy about holding onto wonder during life's heavier chapters. The colorful cast of forgotten imaginary friends brings genuine charm and warmth.",
        "Michael Giacchino's tender score and the quiet final reveal give the film a sweet emotional resonance that lingers after the credits.",
    ),
    (
        48,
        "klaus",
        "Klaus",
        2019,
        9.3,
        ["Animation", "Comedy", "Family"],
        "A fresh, groundbreaking new style of 2D animation paired with a witty, deeply moving holiday origin story.",
        "Klaus immediately stands out for its genuinely new type of animation—blending hand-drawn 2D craft with bespoke volumetric lighting and rich textures that make every snowy frame feel sculpted and alive. Beneath that visual breakthrough sits a sharp, heartfelt tale about how one selfless act sparks another.",
        "Its distinctive luminous 2D visual language and Jesper's gradual transformation from spoiled postman to genuine friend make it an instant modern classic.",
    ),
    (
        50,
        "rango",
        "Rango",
        2011,
        9.6,
        ["Animation", "Adventure", "Comedy"],
        "A weird, dusty, gloriously unhinged animated Western with jaw-dropping texture work and sharp wit.",
        "Gore Verbinski and ILM treat Rango like a genuine Sergio Leone Western rather than a safe family cartoon—gritty, eccentric, and packed with cinematic references. Johnny Depp's theatrical chameleon gives the film irresistible swagger and vulnerability.",
        "The canyon bat-chase set to 'Ride of the Valkyries' and Rattlesnake Jake's chilling entrance rank among the coolest set pieces in animated cinema.",
    ),
    (
        52,
        "finding-nemo",
        "Finding Nemo",
        2003,
        8.5,
        ["Animation", "Adventure", "Family"],
        "A timeless underwater odyssey balancing vivid oceanic wonder with a parent's fear of letting go.",
        "Finding Nemo pairs sunlit coral-reef beauty with a relatable, deeply felt father-son dynamic. Dory's buoyant optimism provides the exact emotional counterpoint Marlin needs to step out of fear and trust the world again.",
        "The glowing East Australian Current sequence and Thomas Newman's shimmering piano score give the ocean an unforgettable sense of scale.",
    ),
    (
        53,
        "shrek",
        "Shrek",
        2001,
        8.8,
        ["Animation", "Comedy", "Fantasy"],
        "An irreverent fairy-tale parody with razor-sharp humor that still delivers genuine heart beneath the sarcasm.",
        "Shrek flipped the animated playbook upside down by mocking classic storybook tropes while still caring deeply about its misfit leads. Mike Myers and Eddie Murphy's rapid-fire banter keeps every scene endlessly quotable.",
        "Beneath the needle-drops and jokes, Shrek and Fiona's bond turns a cheeky spoof into a surprisingly sweet story about accepting who you are.",
    ),
    (
        54,
        "cars",
        "Cars",
        2006,
        9.0,
        ["Animation", "Adventure", "Comedy"],
        "A nostalgic, sun-baked road movie about slowing down long enough to appreciate the drive.",
        "Cars trades high-stakes spectacle for small-town warmth, following Lightning McQueen's detour from arrogant rookie to grounded friend in Radiator Springs. Its desert-highway lighting and affection for classic Americana give it unmistakable comfort-movie charm.",
        "The Piston Cup finale—where McQueen chooses sportsmanship over the trophy—pays off Doc Hudson's mentorship with real heart.",
    ),
    (
        55,
        "that-christmas",
        "That Christmas",
        2024,
        8.3,
        ["Animation", "Comedy", "Family"],
        "A cozy, snowy ensemble holiday tale brimming with British wit and warm seasonal spirit.",
        "Written by Richard Curtis, That Christmas weaves multiple tangled family stories in a seaside town during a massive blizzard. It leans into gentle humor, relatable holiday chaos, and heartfelt kindness without feeling forced.",
        "Brian Cox's dry, twinkling take on Santa Claus anchors the interwoven subplots with effortless warmth.",
    ),
    (
        56,
        "flow",
        "Flow",
        2024,
        9.0,
        ["Animation", "Adventure", "Fantasy"],
        "A hypnotic, wordless survival journey that proves pure movement and atmosphere need no dialogue.",
        "Gints Zilbalodis crafts an immersive, fluid fable following a solitary cat navigating a flooded world alongside an unlikely crew of animals. Without a single spoken line or anthropomorphic gimmick, every glance, meow, and hesitation feels vividly alive.",
        "The gliding, unbroken camera work and serene flooded landscapes create a meditative, deeply moving experience unlike anything else in modern animation.",
    ),
    (
        57,
        "orion-and-the-dark",
        "Orion and the Dark",
        2024,
        9.2,
        ["Animation", "Comedy", "Fantasy"],
        "A wildly inventive, meta, and comforting adventure about befriending the fears that keep us awake.",
        "Penned by Charlie Kaufman, Orion and the Dark takes a simple childhood fear of the dark and spins it into a clever, delightfully unpredictable journey through the night entities. It balances witty meta-storytelling with sincere empathy for anxious minds.",
        "The playful dynamic between anxious Orion and earnest, gentle Dark turns an intimidating concept into something warm, funny, and reassuring.",
    ),
    (
        58,
        "sing",
        "Sing",
        2016,
        8.5,
        ["Animation", "Comedy", "Music"],
        "An upbeat, crowd-pleasing musical showcase powered by lovable underdogs and infectious stage energy.",
        "Sing keeps its storytelling light and earnest, letting a scrappy ensemble of everyday dreamers find their confidence under the spotlight. Its brisk pacing and big-hearted musical numbers make it an effortless feel-good watch.",
        "The makeshift outdoor finale brings every character's arc together with contagious joy and standout vocal performances.",
    ),
    (
        59,
        "the-bad-guys",
        "The Bad Guys",
        2022,
        9.6,
        ["Animation", "Crime", "Comedy"],
        "Slick, swaggering heist cinema wrapped in bold, kinetic animation that oozes style from frame one.",
        "DreamWorks channels classic caper movies with razor-sharp comedic timing, expressive character acting, and an irresistible criminal crew discovering how good it actually feels to do the right thing. Every car chase and double-cross pops off the screen.",
        "The punchy, graphic-novel-inspired visual flair and Mr. Wolf's magnetic charm make this one of the coolest, most rewatchable animated capers around.",
    ),
    (
        60,
        "spider-man-across-the-spider-verse",
        "Spider-Man: Across the Spider-Verse",
        2023,
        9.6,
        ["Animation", "Action", "Sci-Fi"],
        "An audacious, boundary-shattering visual symphony that pushes animated storytelling to dizzying new heights.",
        "Across the Spider-Verse multiplies everything that made the original special—giving every universe its own distinct art language while grounding the multiverse spectacle in Miles Morales' deeply personal fight to write his own story. Daniel Pemberton's score pulses with relentless energy.",
        "Gwen's watercolor opening, the sprawling Spider-Society chase across Nueva York, and that electric cliffhanger leave you breathless.",
    ),
    (
        61,
        "spider-man-into-the-spider-verse",
        "Spider-Man: Into the Spider-Verse",
        2018,
        9.5,
        ["Animation", "Action", "Adventure"],
        "A comic book brought vividly to life—redefining modern animation with heart, rhythm, and fearless style.",
        "Into the Spider-Verse broke open the visual language of mainstream animation by merging halftone textures, staggered frame rates, and street-art energy with a pitch-perfect coming-of-age origin story. Miles Morales' journey feels fresh, funny, and deeply earned.",
        "The 'Leap of Faith' sequence set to 'What's Up Danger' remains one of the single most exhilarating superhero moments ever put on film.",
    ),
    (
        63,
        "the-secret-life-of-pets",
        "The Secret Life of Pets",
        2016,
        9.0,
        ["Animation", "Comedy", "Adventure"],
        "Fast, colorful New York chaos packed with spot-on pet quirks and infectious slapstick energy.",
        "Built around a universally relatable premise, The Secret Life of Pets turns a Manhattan rescue chase into a breezy, hilarious showcase of animal personalities. Its vibrant autumn cityscapes and sharp visual gags keep the laughs rolling.",
        "Snowball's hilariously unhinged rebel-bunny persona steals every scene and turns a simple buddy rescue into nonstop comic fun.",
    ),
    (
        64,
        "the-secret-life-of-pets-2",
        "The Secret Life of Pets 2",
        2019,
        9.0,
        ["Animation", "Comedy", "Adventure"],
        "A breezy, joyful sequel that splits its beloved pets across three lively, laugh-out-loud adventures.",
        "Expanding the playground from New York apartments to the countryside gives Max a sweet arc about stepping past overprotective anxiety, while Gidget and Snowball anchor snappy side-quests that keep the energy high throughout.",
        "Rooster's gruff, steady farmyard mentorship (voiced by Harrison Ford) brings effortless charisma and grounds Max's growth cleanly.",
    ),
    (
        66,
        "ramayana-the-legend-of-prince-rama",
        "Ramayana: The Legend of Prince Rama",
        2025,
        9.5,
        ["Animation", "Action", "Fantasy"],
        "A timeless, reverent hand-drawn epic whose 4K restoration reminds you why traditional animation feels majestic.",
        "Blending Japanese anime craftsmanship with deep respect for Valmiki's epic, this landmark adaptation captures the grace, devotion, and scale of the Ramayana with extraordinary clarity. Seeing its hand-inked artistry restored in crisp 4K gives every palace, forest, and battle sequence timeless grandeur.",
        "The soaring devotional music, luminous cel-animated framing, and climactic Lanka battle showcase a level of sincerity and craft that never ages.",
    ),
    (
        67,
        "moana-2",
        "Moana 2",
        2024,
        8.8,
        ["Animation", "Adventure", "Family"],
        "A sweeping, visually dazzling return to the Pacific that widens Moana's horizon with a lively new crew.",
        "Moana 2 leans into grander seafaring stakes, pairing stunning ocean vistas with a fun new ensemble of wayfinders alongside Maui's trademark swagger. It keeps the spirit of curiosity and courage alive across storm-tossed set pieces.",
        "The thunderous storm-god showdown and the rich, luminous ocean rendering give the sequel genuine big-screen scale.",
    ),
    (
        68,
        "migration",
        "Migration",
        2023,
        8.5,
        ["Animation", "Adventure", "Comedy"],
        "A bright, brisk family road trip in the sky full of warm banter and colorful stops along the way.",
        "Illumination delivers a crisp, visually vibrant adventure about an overcautious duck dad finally nudged out of his comfort zone by his family. It keeps things breezy, funny, and full of charming detours from a quiet pond to bustling New York.",
        "The luminous cloud-dancing sequence and the eccentric bird allies encountered along the route give the journey genuine charm.",
    ),
    (
        69,
        "brave",
        "Brave",
        2012,
        8.9,
        ["Animation", "Adventure", "Fantasy"],
        "A misty Scottish fairy tale with fierce archery, rich textures, and a heartfelt mother-daughter core.",
        "Instead of a traditional romance, Brave focuses on the stubborn clash—and eventual understanding—between Merida and Queen Elinor. The atmospheric Highland forests, Celtic melodies, and Merida's fiery animation give the film a distinct identity.",
        "Merida shooting for her own hand in the archery tournament remains an iconic standout, setting up a genuinely touching reconciliation.",
    ),
    (
        70,
        "how-to-train-your-dragon-2025",
        "How to Train Your Dragon",
        2025,
        9.5,
        ["Action", "Adventure", "Fantasy"],
        "A thrilling, big-hearted live-action soaring triumph that brings Berk and Toothless vividly to life.",
        "Bringing this beloved dragon-riding tale into live action pays off through breathtaking IMAX flight photography, rich Nordic textures, and faithful emotional heart. Hiccup and Toothless's bond feels just as magical, playful, and stirring on a massive cinematic scale.",
        "The 'Test Drive' flight sequence and John Powell's unmistakable soaring score hit with goosebump-inducing spectacle.",
    ),
    (
        71,
        "mahavatar-narsimha",
        "Mahavatar Narsimha",
        2025,
        9.8,
        ["Animation", "Action", "Fantasy"],
        "A fierce, awe-inspiring mythological spectacle that marks a massive leap forward for Indian animation.",
        "Mahavatar Narsimha treats its Puranic saga with uncompromising intensity, grand visual scale, and deep devotional fervor—from Varaha's rescue of Bhudevi to Prahlad's unshakable faith against Hiranyakashipu. Its atmospheric lighting and dramatic framing command the screen.",
        "Lord Narasimha's thunderous emergence from the pillar and the climactic confrontation deliver spine-tingling power and unforgettable visual impact.",
    ),
    (
        72,
        "the-bad-guys-2",
        "The Bad Guys 2",
        2025,
        9.0,
        ["Animation", "Crime", "Comedy"],
        "Another slick, high-energy heist romp that doubles down on sharp banter, fresh rivals, and stylish action.",
        "Trying to stay on the straight and narrow proves hilarious—and harder than expected—for Mr. Wolf's reformed crew once a rival heist squad pulls them back into the game. It keeps the first film's punchy graphic style while dialing up the globe-trotting caper energy.",
        "The playful banter among the gang and the inventive, fast-cut heist sequences keep the momentum sharp from opening chase to finale.",
    ),
    (
        73,
        "hoppers",
        "Hoppers",
        2026,
        9.1,
        ["Animation", "Comedy", "Sci-Fi"],
        "Wildly funny, inventive Pixar sci-fi comedy that turns undercover beaver politics into heartfelt chaos.",
        "Hoppers runs with its offbeat premise—transferring a fiercely determined college student's mind into a robotic beaver to save a local glade—and wrings constant laughs and real ecological heart out of the animal kingdom's secret society.",
        "Mabel's fish-out-of-water banter with optimistic beaver monarch King George and the escalating animal-council chaos make it a delight from start to finish.",
    ),
    (
        74,
        "swapped",
        "Swapped",
        2026,
        8.9,
        ["Animation", "Adventure", "Fantasy"],
        "A lively, big-hearted body-swap adventure about empathy, perspective, and uniting divided worlds.",
        "Swapped takes two wildly different woodland creatures—Ollie and Ivy—and drops them into each other's bodies, turning an energetic survival trek across the Valley into a warm story about seeing life through someone else's eyes.",
        "Michael B. Jordan and Juno Temple bring infectious comic chemistry to the role-reversal, keeping the adventure colorful, spirited, and genuinely heartfelt.",
    ),
]


def find_pdf(cli_arg: str | None) -> Path:
    if cli_arg:
        p = Path(cli_arg).expanduser().resolve()
        if p.exists():
            return p
        raise FileNotFoundError(f"PDF not found at: {p}")

    home = Path.home()
    candidates = [
        Path.cwd() / PDF_FILENAME,
        home / "Downloads" / PDF_FILENAME,
        home / "Desktop" / PDF_FILENAME,
        home / "Documents" / PDF_FILENAME,
    ]
    for path in candidates:
        if path.exists():
            return path

    # Fallback: fuzzy search Downloads for ANIMATED MOVIES*.pdf
    downloads = home / "Downloads"
    if downloads.exists():
        matches = sorted(downloads.glob("ANIMATED MOVIES*.pdf"))
        if matches:
            return matches[-1]

    raise FileNotFoundError(
        f"Could not find '{PDF_FILENAME}'. Pass the full path, e.g.:\n"
        f'  python scripts/import_animated_reviews.py "C:\\Users\\YourName\\Downloads\\{PDF_FILENAME}"'
    )


def trim_pure_white_border(img: Image.Image, threshold: int = 252) -> Image.Image:
    """Safely trims only solid pure-white outer borders if baked into a scan."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    pixels = rgb.load()

    def is_white_row(y: int) -> bool:
        step = max(1, w // 40)
        return all(
            pixels[x, y][0] >= threshold
            and pixels[x, y][1] >= threshold
            and pixels[x, y][2] >= threshold
            for x in range(0, w, step)
        )

    def is_white_col(x: int) -> bool:
        step = max(1, h // 40)
        return all(
            pixels[x, y][0] >= threshold
            and pixels[x, y][1] >= threshold
            and pixels[x, y][2] >= threshold
            for y in range(0, h, step)
        )

    top = 0
    while top < h // 8 and is_white_row(top):
        top += 1
    bottom = h - 1
    while bottom > h - h // 8 and is_white_row(bottom):
        bottom -= 1
    left = 0
    while left < w // 8 and is_white_col(left):
        left += 1
    right = w - 1
    while right > w - w // 8 and is_white_col(right):
        right -= 1

    if left < right and top < bottom and (left > 0 or top > 0 or right < w - 1 or bottom < h - 1):
        return rgb.crop((left, top, right + 1, bottom + 1))
    return rgb


def extract_best_poster(doc: fitz.Document, page_1_based: int) -> tuple[Image.Image, str]:
    page = doc[page_1_based - 1]
    images = page.get_images(full=True)

    candidates = []
    seen_xrefs = set()
    for info in images:
        xref = info[0]
        if xref in seen_xrefs:
            continue
        seen_xrefs.add(xref)
        base = doc.extract_image(xref)
        raw_bytes = base.get("image")
        if not raw_bytes:
            continue
        im = Image.open(io.BytesIO(raw_bytes))
        w, h = im.size
        if w < 180 or h < 180:
            continue
        is_portrait = h >= w * 0.9
        candidates.append((is_portrait, w * h, im, f"embedded:{w}x{h}"))

    if candidates:
        # Prefer portrait poster images, then largest pixel area
        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        _, _, best_img, source_info = candidates[0]
        return trim_pure_white_border(best_img), source_info

    # Fallback: render page if image is drawn via vector/form XObject
    pix = page.get_pixmap(dpi=200)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    return trim_pure_white_border(im), f"rendered:{pix.width}x{pix.height}"


def build_markdown(
    slug: str,
    title: str,
    year: int,
    rating: float,
    genres: list[str],
    verdict: str,
    impression: str,
    standout: str,
) -> str:
    genres_yaml = json.dumps(genres, ensure_ascii=False)
    return (
        f"---\n"
        f"title: {json.dumps(title, ensure_ascii=False)}\n"
        f'type: "Movie"\n'
        f"year: {year}\n"
        f"rating: {rating}\n"
        f"genre: {genres_yaml}\n"
        f'date: "{REVIEW_DATE}"\n'
        f"verdict: {json.dumps(verdict, ensure_ascii=False)}\n"
        f'cover: "/images/covers/{slug}.webp"\n'
        f"---\n\n"
        f"## Why It Leaves a Lasting Impression\n\n"
        f"{impression}\n\n"
        f"## Standout Elements\n\n"
        f"{standout}\n"
    )


def main() -> None:
    pdf_path = find_pdf(sys.argv[1] if len(sys.argv) > 1 else None)
    root = Path.cwd()
    covers_dir = root / "public" / "images" / "covers"
    reviews_dir = root / "src" / "content" / "reviews"

    covers_dir.mkdir(parents=True, exist_ok=True)
    reviews_dir.mkdir(parents=True, exist_ok=True)

    print(f"Reading PDF: {pdf_path}")
    doc = fitz.open(pdf_path)

    warnings = []
    for page_num, slug, title, year, rating, genres, verdict, impression, standout in MOVIES:
        img, src_info = extract_best_poster(doc, page_num)
        if img.width > MAX_WIDTH:
            new_h = int(round(img.height * (MAX_WIDTH / img.width)))
            img = img.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)

        cover_out = covers_dir / f"{slug}.webp"
        img.save(cover_out, format="WEBP", quality=WEBP_QUALITY, method=6)

        md_out = reviews_dir / f"{slug}.md"
        md_text = build_markdown(slug, title, year, rating, genres, verdict, impression, standout)
        md_out.write_text(md_text, encoding="utf-8")

        flag = ""
        if img.width > img.height:
            flag = "  <-- CHECK (landscape)"
            warnings.append((page_num, slug, f"{img.width}x{img.height}"))

        print(f"  [p.{page_num:02d}] {slug:<38} {src_info:<18} -> {img.width}x{img.height}{flag}")

    doc.close()
    print(f"\nDone! Extracted {len(MOVIES)} posters to {covers_dir}")
    print(f"Wrote {len(MOVIES)} reviews to {reviews_dir}")
    if warnings:
        print("\nLandscape warnings to double-check:")
        for p, s, dims in warnings:
            print(f"  - p.{p} ({s}): {dims}")


if __name__ == "__main__":
    main()