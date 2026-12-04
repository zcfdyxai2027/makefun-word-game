#!/usr/bin/env python3
"""LETTER REACTOR — 6-Turn Tactical Resonance Word Game.

Pure Python 3.13 standard library, zero dependencies, instant offline play.
"""

from __future__ import annotations

import argparse
import random
import sys
from dataclasses import dataclass
from typing import Iterable

VOWELS = frozenset("AEIOU")

# Curated, well-balanced offline dictionary of common 3-to-8 letter English words.
# Grouped by word length for clean readability and fast indexing.
WORD_BANK: tuple[str, ...] = (
    # 3-letter words
    "ACE", "ACT", "AGE", "AID", "AIM", "AIR", "ALE", "ANT", "APE", "ARC",
    "ARE", "ARK", "ARM", "ART", "ASH", "ATE", "AWE", "AXE", "BAD", "BAG",
    "BAN", "BAR", "BAT", "BAY", "BED", "BEE", "BET", "BID", "BIG", "BIN",
    "BIT", "BOW", "BOX", "BOY", "BUD", "BUG", "BUS", "BUT", "BUY", "CAB",
    "CAN", "CAP", "CAR", "CAT", "COB", "COD", "COG", "COP", "COT", "COW",
    "CRY", "CUB", "CUP", "CUR", "CUT", "DAB", "DAD", "DAM", "DAY", "DEN",
    "DEW", "DID", "DIG", "DIM", "DIP", "DOC", "DOE", "DOG", "DOT", "DRY",
    "DUB", "DUE", "DUG", "DUO", "DYE", "EAR", "EAT", "EEL", "EGG", "ELK",
    "ELM", "END", "ERA", "EVE", "EYE", "FAB", "FAD", "FAN", "FAR", "FAT",
    "FAX", "FED", "FEE", "FEW", "FIG", "FIN", "FIR", "FIT", "FIX", "FLU",
    "FLY", "FOE", "FOG", "FOR", "FOX", "FRY", "FUN", "FUR", "GAB", "GAG",
    "GAP", "GAS", "GEL", "GEM", "GET", "GIG", "GIN", "GOD", "GOT", "GUM",
    "GUN", "GUT", "GUY", "GYM", "HAD", "HAM", "HAS", "HAT", "HAY", "HEM",
    "HEN", "HER", "HEW", "HEX", "HID", "HIM", "HIP", "HIS", "HIT", "HOB",
    "HOG", "HOP", "HOT", "HOW", "HUB", "HUE", "HUG", "HUM", "HUT", "ICE",
    "ICY", "ILL", "IMP", "INK", "INN", "ION", "IRE", "IRK", "IVY", "JAB",
    "JAG", "JAM", "JAR", "JAW", "JAY", "JET", "JIG", "JOB", "JOG", "JOT",
    "JOY", "JUG", "KEG", "KEN", "KEY", "KID", "KIN", "KIT", "LAB", "LAC",
    "LAD", "LAG", "LAP", "LAW", "LAX", "LAY", "LEA", "LED", "LEG", "LET",
    "LID", "LIE", "LIP", "LIT", "LOB", "LOG", "LOP", "LOT", "LOW", "LUG",
    "LYE", "MAD", "MAN", "MAP", "MAR", "MAT", "MAW", "MAX", "MAY", "MEN",
    "MET", "MID", "MIX", "MOB", "MOD", "MOM", "MOP", "MOW", "MUD", "MUG",
    "NAB", "NAG", "NAP", "NAY", "NET", "NEW", "NIB", "NIL", "NIP", "NIT",
    "NOD", "NOR", "NOT", "NOW", "NUB", "NUN", "NUT", "OAF", "OAK", "OAR",
    "OAT", "ODD", "ODE", "OFF", "OFT", "OHM", "OIL", "OLD", "ONE", "OPT",
    "ORB", "ORE", "OUR", "OUT", "OVA", "OWE", "OWL", "OWN", "PAD", "PAL",
    "PAN", "PAP", "PAR", "PAT", "PAW", "PAY", "PEA", "PEG", "PEN", "PEP",
    "PER", "PET", "PEW", "PIE", "PIG", "PIN", "PIT", "PLY", "POD", "POP",
    "POT", "POW", "PRO", "PRY", "PUB", "PUG", "PUN", "PUP", "PUS", "PUT",
    "RAD", "RAG", "RAM", "RAN", "RAP", "RAT", "RAW", "RAY", "RED", "REP",
    "RIB", "RID", "RIG", "RIM", "RIP", "ROB", "ROD", "ROE", "ROT", "ROW",
    "RUB", "RUG", "RUM", "RUN", "RUT", "RYE", "SAC", "SAD", "SAG", "SAP",
    "SAT", "SAW", "SAY", "SEA", "SET", "SEW", "SHE", "SHY", "SIN", "SIP",
    "SIR", "SIS", "SIT", "SIX", "SKI", "SKY", "SLY", "SOB", "SOD", "SON",
    "SOP", "SOT", "SOW", "SOY", "SPA", "SPY", "STY", "SUB", "SUE", "SUM",
    "SUN", "SUP", "TAB", "TAD", "TAG", "TAN", "TAP", "TAR", "TAT", "TAX",
    "TEA", "TEN", "THE", "THY", "TIC", "TIE", "TIN", "TIP", "TOE", "TON",
    "TOO", "TOP", "TOR", "TOT", "TOW", "TOY", "TRY", "TUB", "TUG", "TWO",
    "URN", "USE", "VAN", "VAT", "VET", "VEX", "VIA", "VIE", "VOW", "WAD",
    "WAG", "WAN", "WAR", "WAS", "WAX", "WAY", "WEB", "WED", "WEE", "WET",
    "WHO", "WHY", "WIG", "WIN", "WIT", "WOE", "WOK", "WON", "WOO", "WOW",
    "WRY", "YAK", "YAM", "YAP", "YAW", "YEA", "YES", "YET", "YEW", "YIN",
    "YIP", "YOU", "ZAP", "ZED", "ZEE", "ZEN", "ZIG", "ZIP", "ZIT", "ZOO",
    # 4-letter words
    "ABLE", "ACHE", "ACID", "ACME", "ACRE", "AGED", "AIDE", "ARCH", "AREA",
    "ARMY", "ARTS", "ATOM", "AUNT", "AUTO", "AVID", "AWAY", "AXIS", "BABY",
    "BACK", "BAIL", "BAIT", "BAKE", "BALD", "BALE", "BALL", "BAND", "BANE",
    "BANG", "BANK", "BARE", "BARK", "BARN", "BASE", "BASH", "BASK", "BATH",
    "BEAD", "BEAK", "BEAM", "BEAN", "BEAR", "BEAT", "BECK", "BEEF", "BEEN",
    "BEER", "BELL", "BELT", "BEND", "BENT", "BEST", "BETA", "BIAS", "BIKE",
    "BILE", "BILL", "BIND", "BIRD", "BITE", "BLAH", "BLOT", "BLOW", "BLUE",
    "BLUR", "BOAR", "BOAT", "BODE", "BODY", "BOIL", "BOLD", "BOLT", "BOND",
    "BONE", "BOOK", "BOOM", "BOOT", "BORE", "BORN", "BOSS", "BOTH", "BOUT",
    "BOWL", "BRAG", "BRAN", "BRAT", "BRAY", "BRED", "BREW", "BRIM", "BROW",
    "BUCK", "BULB", "BULK", "BULL", "BUMP", "BURN", "BURP", "BURY", "BUSH",
    "BUST", "BUSY", "BYTE", "CAFE", "CAGE", "CAKE", "CALF", "CALL", "CALM",
    "CAME", "CAMP", "CANE", "CAPE", "CARD", "CARE", "CARP", "CART", "CASE",
    "CASH", "CAST", "CAVE", "CELL", "CENT", "CHAT", "CHEF", "CHEW", "CHIN",
    "CHIP", "CHOP", "CITE", "CITY", "CLAD", "CLAM", "CLAN", "CLAP", "CLAW",
    "CLAY", "CLEF", "CLIP", "CLOD", "CLOG", "CLUB", "CLUE", "COAL", "COAT",
    "COAX", "CODE", "COIL", "COIN", "COLD", "COLT", "COMB", "COME", "CONE",
    "COOK", "COOL", "COPE", "COPY", "CORD", "CORE", "CORK", "CORN", "COST",
    "COSY", "COVE", "CRAB", "CRAG", "CRAM", "CREW", "CRIB", "CROP", "CROW",
    "CUBE", "CUFF", "CULT", "CURB", "CURE", "CURL", "CUTE", "DARE", "DARK",
    "DARN", "DART", "DASH", "DATA", "DATE", "DAWN", "DAYS", "DAZE", "DEAD",
    "DEAF", "DEAL", "DEAN", "DEAR", "DEBT", "DECK", "DEED", "DEEM", "DEEP",
    "DEER", "DEMO", "DENT", "DENY", "DESK", "DIAL", "DICE", "DIED", "DIET",
    "DIME", "DINE", "DING", "DIRE", "DIRT", "DISC", "DISH", "DISK", "DIVE",
    "DOCK", "DOES", "DOLE", "DOLL", "DOME", "DONE", "DOOM", "DOOR", "DOSE",
    "DOTS", "DOVE", "DOWN", "DRAB", "DRAG", "DRAM", "DRAW", "DREW", "DRIP",
    "DROP", "DRUG", "DRUM", "DUAL", "DUCK", "DUCT", "DUDE", "DUEL", "DUET",
    "DUKE", "DULL", "DUMB", "DUMP", "DUNE", "DUSK", "DUST", "DUTY", "EACH",
    "EARL", "EARN", "EASE", "EAST", "EASY", "ECHO", "EDGE", "EDIT", "EELS",
    "ELSE", "EMIT", "ENVY", "EPIC", "EVEN", "EVER", "EVIL", "EXAM", "EXIT",
    "EXPO", "EYED", "FACE", "FACT", "FADE", "FAIL", "FAIR", "FAKE", "FALL",
    "FAME", "FANG", "FARE", "FARM", "FAST", "FATE", "FAWN", "FEAR", "FEAT",
    "FEED", "FEEL", "FEET", "FELL", "FELT", "FERN", "FEST", "FEUD", "FILE",
    "FILL", "FILM", "FIND", "FINE", "FIRE", "FIRM", "FISH", "FIST", "FIVE",
    "FLAG", "FLAK", "FLAM", "FLAP", "FLAT", "FLAW", "FLAY", "FLEA", "FLED",
    "FLEE", "FLEW", "FLEX", "FLIP", "FLIT", "FLOG", "FLOW", "FLUX", "FOAM",
    "FOIL", "FOLD", "FOLK", "FOND", "FONT", "FOOD", "FOOL", "FOOT", "FORD",
    "FORE", "FORK", "FORM", "FORT", "FOUL", "FOUR", "FOWL", "FRAY", "FREE",
    "FRET", "FROG", "FROM", "FUEL", "FULL", "FUME", "FUND", "FUNK", "FURY",
    "FUSE", "FUSS", "FUZE", "GAIN", "GAIT", "GALA", "GALE", "GALL", "GAME",
    "GANG", "GAPE", "GARB", "GASH", "GASP", "GATE", "GAVE", "GAZE", "GEAR",
    "GELD", "GEMS", "GENE", "GERM", "GIFT", "GILD", "GILL", "GILT", "GIRL",
    "GIST", "GIVE", "GLAD", "GLEE", "GLEN", "GLIB", "GLOB", "GLOW", "GLUE",
    "GLUM", "GLUT", "GNAT", "GNAW", "GOAL", "GOAT", "GOLD", "GOLF", "GONE",
    "GOOD", "GOOF", "GORE", "GORY", "GOWN", "GRAB", "GRAD", "GRAM", "GRAY",
    "GREW", "GREY", "GRID", "GRIM", "GRIN", "GRIP", "GRIT", "GROW", "GRUB",
    "GULF", "GULL", "GULP", "GURU", "GUSH", "GUST", "HACK", "HAIL", "HAIR",
    "HALE", "HALF", "HALL", "HALO", "HALT", "HAND", "HANG", "HARD", "HARE",
    "HARK", "HARM", "HARP", "HART", "HASH", "HAST", "HATE", "HAUL", "HAVE",
    "HAWK", "HAZE", "HAZY", "HEAD", "HEAL", "HEAP", "HEAR", "HEAT", "HEED",
    "HEEL", "HEFT", "HEIR", "HELD", "HELL", "HELM", "HELP", "HERB", "HERD",
    "HERE", "HERO", "HERS", "HIDE", "HIGH", "HIKE", "HILL", "HILT", "HIND",
    "HINT", "HIRE", "HISS", "HIVE", "HOAX", "HOCK", "HOLD", "HOLE", "HOLY",
    "HOME", "HONE", "HONK", "HOOD", "HOOF", "HOOK", "HOOP", "HOOT", "HOPE",
    "HORN", "HOSE", "HOST", "HOUR", "HOWL", "HUBS", "HUED", "HUGE", "HULK",
    "HULL", "HUMP", "HUNG", "HUNK", "HUNT", "HURL", "HURT", "HUSH", "HUSK",
    "HYMN", "ICED", "ICON", "IDEA", "IDLE", "IDOL", "INCH", "INFO", "INTO",
    "IRON", "ISLE", "ITEM", "JACK", "JADE", "JAIL", "JAZZ", "JEAN", "JEEP",
    "JEER", "JERK", "JEST", "JILT", "JIVE", "JOBS", "JOCK", "JOIN", "JOKE",
    "JOLT", "JUMP", "JUNE", "JUNK", "JURY", "JUST", "JUTE", "KEEL", "KEEN",
    "KEEP", "KELP", "KEPT", "KICK", "KILL", "KILN", "KILT", "KIND", "KING",
    "KINK", "KISS", "KITE", "KITH", "KNEE", "KNEW", "KNIT", "KNOB", "KNOT",
    "KNOW", "LACE", "LACK", "LACY", "LADY", "LAID", "LAIR", "LAKE", "LAMB",
    "LAME", "LAMP", "LAND", "LANE", "LANK", "LARD", "LARK", "LASH", "LASS",
    "LAST", "LATE", "LAUD", "LAVA", "LAWN", "LAWS", "LAYS", "LAZE", "LAZY",
    "LEAD", "LEAF", "LEAK", "LEAN", "LEAP", "LEFT", "LEND", "LENS", "LENT",
    "LESS", "LEST", "LEVY", "LIAR", "LICK", "LIED", "LIEN", "LIFE", "LIFT",
    "LIKE", "LILT", "LILY", "LIMB", "LIME", "LIMP", "LINE", "LINK", "LINT",
    "LION", "LISP", "LIST", "LIVE", "LOAD", "LOAF", "LOAM", "LOAN", "LOBE",
    "LOCK", "LODE", "LOFT", "LOGO", "LOIN", "LONE", "LONG", "LOOK", "LOOM",
    "LOOP", "LOOT", "LOPE", "LORD", "LORE", "LOSE", "LOSS", "LOST", "LOTS",
    "LOUD", "LOVE", "LUAU", "LUBE", "LUCK", "LUGE", "LULL", "LUMP", "LUNE",
    "LUNG", "LURE", "LURK", "LUSH", "LUST", "LUTE", "LYNX", "LYRE", "MACE",
    "MADE", "MAGI", "MAID", "MAIL", "MAIN", "MAKE", "MALE", "MALL", "MALT",
    "MANE", "MANY", "MAPS", "MARE", "MARK", "MARS", "MASH", "MASK", "MASS",
    "MAST", "MATE", "MATH", "MAUL", "MAZE", "MEAD", "MEAL", "MEAN", "MEAT",
    "MEEK", "MEET", "MELD", "MELT", "MEMO", "MEND", "MENU", "MERE", "MESH",
    "MESS", "META", "MICA", "MICE", "MILD", "MILE", "MILK", "MILL", "MIME",
    "MIND", "MINE", "MINI", "MINK", "MINT", "MIRE", "MIRK", "MISS", "MIST",
    "MITE", "MITT", "MOAN", "MOAT", "MOCK", "MODE", "MOLD", "MOLE", "MOLT",
    "MONK", "MONO", "MOOD", "MOON", "MOOR", "MOOT", "MOPE", "MORE", "MORN",
    "MOSS", "MOST", "MOTH", "MOVE", "MOWN", "MUCH", "MUCK", "MUFF", "MULE",
    "MULL", "MURK", "MUSE", "MUSH", "MUSK", "MUST", "MUTE", "MUTT", "MYTH",
    "NAIL", "NAME", "NAPE", "NAVE", "NAVY", "NEAR", "NEAT", "NECK", "NEED",
    "NEON", "NERD", "NEST", "NETS", "NEWS", "NEWT", "NEXT", "NICE", "NICK",
    "NINE", "NODE", "NOEL", "NONE", "NOOK", "NOON", "NORM", "NOSE", "NOSY",
    "NOTE", "NOUN", "NOVA", "NUDE", "NUKE", "NULL", "NUMB", "OATH", "OBEY",
    "ODDS", "ODOR", "OFFS", "OGLE", "OILS", "OILY", "OKAY", "OMEN", "OMIT",
    "ONCE", "ONLY", "ONTO", "ONUS", "ONYX", "OOZE", "OPAL", "OPEN", "OPTS",
    "OPUS", "ORAL", "ORCA", "ORES", "ORGY", "OUST", "OUTS", "OVAL", "OVEN",
    "OVER", "OVUM", "OWED", "OWES", "OWLS", "OWNS", "PACE", "PACK", "PACT",
    "PAGE", "PAID", "PAIL", "PAIN", "PAIR", "PALE", "PALL", "PALM", "PANE",
    "PANG", "PANT", "PAPA", "PARE", "PARK", "PART", "PASS", "PAST", "PATH",
    "PAVE", "PAWL", "PAWN", "PEAK", "PEAL", "PEAR", "PEAS", "PEAT", "PECK",
    "PEEK", "PEEL", "PEEP", "PEER", "PELT", "PEND", "PENT", "PEON", "PERK",
    "PERM", "PERT", "PEST", "PETS", "PICK", "PIED", "PIER", "PIKE", "PILE",
    "PILL", "PIMP", "PINE", "PING", "PINK", "PINT", "PIPE", "PITH", "PITY",
    "PLAN", "PLAT", "PLAY", "PLEA", "PLED", "PLOD", "PLOP", "PLOT", "PLOW",
    "PLOY", "PLUG", "PLUM", "PLUS", "POCK", "PODS", "POEM", "POET", "POKE",
    "POLE", "POLL", "POLO", "POMP", "POND", "PONY", "POOL", "POOP", "POOR",
    "POPE", "PORE", "PORK", "PORT", "POSE", "POSH", "POST", "POSY", "POUR",
    "POUT", "PRAM", "PRAY", "PREP", "PREY", "PRIG", "PRIM", "PROD", "PROF",
    "PROM", "PROP", "PROW", "PUFF", "PULL", "PULP", "PUMA", "PUMP", "PUNK",
    "PUNS", "PUNT", "PUNY", "PUPA", "PURE", "PURL", "PURR", "PUSH", "PUSS",
    "PUTT", "PYRE", "QUAD", "QUAY", "QUID", "QUIP", "QUIT", "QUIZ", "RACE",
    "RACK", "RAFT", "RAGE", "RAID", "RAIL", "RAIN", "RAKE", "RAMP", "RANG",
    "RANK", "RANT", "RAPE", "RAPT", "RARE", "RASH", "RASP", "RATE", "RAVE",
    "RAZE", "READ", "REAL", "REAM", "REAP", "REAR", "REDO", "REED", "REEF",
    "REEK", "REEL", "REIN", "RELY", "REND", "RENT", "REST", "RICE", "RICH",
    "RIDE", "RIFE", "RIFF", "RIFT", "RIND", "RING", "RINK", "RIOT", "RIPE",
    "RISE", "RISK", "RITE", "ROAD", "ROAM", "ROAN", "ROAR", "ROBE", "ROCK",
    "RODE", "ROLE", "ROLL", "ROMP", "ROOF", "ROOK", "ROOM", "ROOT", "ROPE",
    "ROSE", "ROSY", "ROTE", "ROUT", "ROVE", "RUBE", "RUBY", "RUCK", "RUDE",
    "RUED", "RUFF", "RUIN", "RULE", "RUMP", "RUNE", "RUNG", "RUNT", "RUSE",
    "RUSH", "RUST", "RUTH", "SACK", "SAFE", "SAGA", "SAGE", "SAID", "SAIL",
    "SAKE", "SALE", "SALT", "SAME", "SAND", "SANE", "SANG", "SANK", "SASH",
    "SAUL", "SAVE", "SAWN", "SAYS", "SCAB", "SCAM", "SCAN", "SCAR", "SCAT",
    "SCUD", "SCUM", "SEAL", "SEAM", "SEAR", "SEAT", "SECT", "SEED", "SEEK",
    "SEEM", "SEEN", "SEEP", "SEER", "SELF", "SELL", "SEMI", "SEND", "SENT",
    "SERF", "SETS", "SEWN", "SHAD", "SHAG", "SHAH", "SHAM", "SHED", "SHIM",
    "SHIN", "SHIP", "SHOD", "SHOE", "SHOO", "SHOP", "SHOT", "SHOW", "SHUN",
    "SHUT", "SICK", "SIDE", "SIFT", "SIGH", "SIGN", "SILK", "SILL", "SILO",
    "SILT", "SINE", "SING", "SINK", "SIRE", "SITE", "SIZE", "SKEW", "SKID",
    "SKIM", "SKIN", "SKIP", "SKIT", "SLAB", "SLAG", "SLAM", "SLAP", "SLAT",
    "SLAY", "SLED", "SLEW", "SLID", "SLIM", "SLIP", "SLIT", "SLOB", "SLOE",
    "SLOG", "SLOP", "SLOT", "SLOW", "SLUG", "SLUM", "SLUR", "SMOG", "SMUG",
    "SMUT", "SNAG", "SNAP", "SNIP", "SNOB", "SNOT", "SNOW", "SNUB", "SNUG",
    "SOAK", "SOAP", "SOAR", "SOCK", "SODA", "SOFA", "SOFT", "SOIL", "SOLD",
    "SOLE", "SOLO", "SOME", "SONG", "SOON", "SOOT", "SORE", "SORT", "SOUL",
    "SOUP", "SOUR", "SPAN", "SPAR", "SPAT", "SPEC", "SPED", "SPIN", "SPIT",
    "SPOT", "SPRY", "SPUD", "SPUN", "SPUR", "STAB", "STAG", "STAR", "STAY",
    "STEM", "STEP", "STEW", "STIR", "STOP", "STOW", "STUB", "STUD", "STUN",
    "SUCH", "SUDS", "SUED", "SUIT", "SULK", "SUMP", "SUNG", "SUNK", "SURE",
    "SURF", "SWAB", "SWAG", "SWAM", "SWAN", "SWAP", "SWAT", "SWAY", "SWIG",
    "SWIM", "SWUM", "SYNC", "TABS", "TACK", "TACT", "TAIL", "TAKE", "TALE",
    "TALK", "TALL", "TAME", "TAMP", "TANG", "TANK", "TAPE", "TAPS", "TARE",
    "TARN", "TARP", "TART", "TASK", "TAUT", "TAXI", "TEAK", "TEAL", "TEAM",
    "TEAR", "TEAS", "TECH", "TEED", "TEEM", "TEEN", "TELL", "TEMP", "TEND",
    "TENS", "TENT", "TERM", "TERN", "TEST", "TEXT", "THAN", "THAT", "THAW",
    "THEM", "THEN", "THEY", "THIN", "THIS", "THOU", "THUD", "THUG", "THUS",
    "TICK", "TIDE", "TIDY", "TIED", "TIER", "TIES", "TIFF", "TILE", "TILL",
    "TILT", "TIME", "TINE", "TING", "TINT", "TINY", "TIPS", "TIRE", "TOAD",
    "TOCK", "TOED", "TOES", "TOFF", "TOFU", "TOGA", "TOIL", "TOLD", "TOLL",
    "TOMB", "TOME", "TONE", "TONG", "TONS", "TOOK", "TOOL", "TOOT", "TOPS",
    "TORE", "TORN", "TORO", "TORT", "TOSS", "TOTE", "TOUR", "TOUT", "TOWN",
    "TOYS", "TRAM", "TRAP", "TRAY", "TREE", "TREK", "TRIM", "TRIO", "TRIP",
    "TROD", "TROT", "TRUE", "TSAR", "TUBA", "TUBE", "TUCK", "TUFT", "TUNA",
    "TUNE", "TURF", "TURN", "TUSK", "TUTU", "TWIG", "TWIN", "TWIT", "TYPE",
    "TYPO", "UGLY", "UNDO", "UNIT", "UNTO", "UPON", "URGE", "URNS", "USED",
    "USER", "USES", "VAIN", "VALE", "VAMP", "VANE", "VANS", "VARY", "VASE",
    "VAST", "VATS", "VEAL", "VEER", "VEIL", "VEIN", "VELD", "VENT", "VERB",
    "VERY", "VEST", "VETO", "VIAL", "VICE", "VIED", "VIEW", "VILE", "VINE",
    "VISA", "VISE", "VOID", "VOLT", "VOTE", "VOWS", "WADE", "WAFT", "WAGE",
    "WAIF", "WAIL", "WAIT", "WAKE", "WALK", "WALL", "WAND", "WANE", "WANT",
    "WARD", "WARE", "WARM", "WARN", "WARP", "WARS", "WART", "WARY", "WASH",
    "WASP", "WATT", "WAVE", "WAVY", "WAXY", "WAYS", "WEAK", "WEAL", "WEAN",
    "WEAR", "WEED", "WEEK", "WEEP", "WEFT", "WEIR", "WELD", "WELL", "WELT",
    "WENT", "WEPT", "WERE", "WEST", "WHAT", "WHEN", "WHET", "WHEW", "WHEY",
    "WHIM", "WHIP", "WHIR", "WHIT", "WHIZ", "WHOM", "WICK", "WIDE", "WIFE",
    "WILD", "WILE", "WILL", "WILT", "WILY", "WIMP", "WIND", "WINE", "WING",
    "WINK", "WINS", "WIPE", "WIRE", "WIRY", "WISE", "WISH", "WISP", "WITH",
    "WITS", "WOKE", "WOLF", "WOMB", "WONT", "WOOD", "WOOF", "WOOL", "WORD",
    "WORE", "WORK", "WORM", "WORN", "WORT", "WOVE", "WRAP", "WREN", "WRIT",
    "YACK", "YANK", "YARD", "YARN", "YAWL", "YAWN", "YAWP", "YEAR", "YEAS",
    "YELL", "YELP", "YETI", "YOGA", "YOGI", "YOKE", "YOLK", "YORE", "YOUR",
    "YOWL", "YULE", "ZANY", "ZEAL", "ZERO", "ZEST", "ZINC", "ZING", "ZION",
    "ZONE", "ZOOM", "ZOOS",
    # 5-to-8 letter high-impact words
    "ABODE", "ABOUT", "ABOVE", "ABUSE", "ACTOR", "ACUTE", "ADAPT", "ADDED",
    "ADEPT", "ADMIN", "ADMIT", "ADOPT", "ADULT", "AFTER", "AGAIN", "AGENT",
    "AGILE", "AGING", "AGONY", "AGREE", "AHEAD", "AISLE", "ALARM", "ALBUM",
    "ALERT", "ALIEN", "ALIGN", "ALIKE", "ALIVE", "ALLEY", "ALLOT", "ALLOW",
    "ALLOY", "ALONE", "ALONG", "ALOOF", "ALOUD", "ALPHA", "ALTAR", "ALTER",
    "AMBER", "AMEND", "AMONG", "AMPLE", "AMUSE", "ANGEL", "ANGER", "ANGLE",
    "ANGRY", "ANIME", "ANKLE", "ANNEX", "ANTIC", "ANVIL", "AORTA", "APART",
    "APHID", "APPLE", "APPLY", "APRON", "ARBOR", "ARDOR", "ARENA", "ARGUE",
    "ARISE", "ARMOR", "AROMA", "AROSE", "ARRAY", "ARROW", "ARSON", "ASSET",
    "ATLAS", "ATTIC", "AUDIO", "AUDIT", "AUGUR", "AUNTY", "AVAIL", "AVERT",
    "AVOID", "AWAIT", "AWAKE", "AWARD", "AWARE", "AWFUL", "AWOKE", "AXIOM",
    "AZURE", "BACON", "BADGE", "BADLY", "BAGEL", "BAKER", "BALMY", "BANJO",
    "BARGE", "BARON", "BASIC", "BASIL", "BASIN", "BASIS", "BATCH", "BATON",
    "BEACH", "BEARD", "BEAST", "BEECH", "BEGAN", "BEGIN", "BEING", "BELCH",
    "BELLE", "BELLY", "BELOW", "BENCH", "BERTH", "BESET", "BEVEL", "BINGE",
    "BIOME", "BIRCH", "BIRTH", "BISON", "BLACK", "BLADE", "BLAME", "BLAND",
    "BLANK", "BLARE", "BLAST", "BLAZE", "BLEAK", "BLEAT", "BLEED", "BLEND",
    "BLESS", "BLIMP", "BLIND", "BLINK", "BLISS", "BLITZ", "BLOCK", "BLOKE",
    "BLOND", "BLOOD", "BLOOM", "BLOWN", "BLUES", "BLUFF", "BLUNT", "BLURB",
    "BLURT", "BLUSH", "BOARD", "BOAST", "BONUS", "BOOST", "BOOTH", "BOOTY",
    "BOOZE", "BORAX", "BORNE", "BOSOM", "BOSSY", "BOUND", "BRACE", "BRAID",
    "BRAIN", "BRAKE", "BRAND", "BRASH", "BRASS", "BRAVE", "BRAVO", "BRAWL",
    "BRAWN", "BREAD", "BREAK", "BREED", "BRIAR", "BRIBE", "BRICK", "BRIDE",
    "BRIEF", "BRINE", "BRING", "BRINK", "BRISK", "BROAD", "BROIL", "BROKE",
    "BROOD", "BROOK", "BROOM", "BROTH", "BROWN", "BRUNT", "BRUSH", "BRUTE",
    "BUDDY", "BUDGE", "BUGGY", "BUGLE", "BUILD", "BUILT", "BULGE", "BULKY",
    "BUNCH", "BUNNY", "BURLY", "BURNT", "BURST", "BUSHY", "BUTCH", "BUYER",
    "CABAL", "CABIN", "CABLE", "CACAO", "CACHE", "CACTI", "CADET", "CADRE",
    "CAGEY", "CAIRN", "CAMEL", "CAMEO", "CANAL", "CANDY", "CANNY", "CANOE",
    "CANON", "CAPER", "CARAT", "CARGO", "CAROL", "CARRY", "CARVE", "CASTE",
    "CATCH", "CATER", "CAULK", "CAUSE", "CAVIL", "CEASE", "CEDAR", "CHAFE",
    "CHAIN", "CHAIR", "CHALK", "CHAMP", "CHANT", "CHAOS", "CHARD", "CHARM",
    "CHART", "CHASE", "CHASM", "CHEAP", "CHEAT", "CHECK", "CHEEK", "CHEER",
    "CHESS", "CHEST", "CHICK", "CHIDE", "CHIEF", "CHILD", "CHILI", "CHILL",
    "CHIME", "CHINA", "CHIRP", "CHOIR", "CHOKE", "CHORD", "CHORE", "CHOSE",
    "CHUCK", "CHUMP", "CHUNK", "CHURN", "CHUTE", "CIDER", "CIGAR", "CINCH",
    "CIRCA", "CIVIC", "CIVIL", "CLACK", "CLAIM", "CLAMP", "CLANG", "CLANK",
    "CLASH", "CLASP", "CLASS", "CLEAN", "CLEAR", "CLEAT", "CLEFT", "CLERK",
    "CLICK", "CLIFF", "CLIMB", "CLING", "CLINK", "CLOAK", "CLOCK", "CLONE",
    "CLOSE", "CLOTH", "CLOUD", "CLOUT", "CLOVE", "CLOWN", "CLUCK", "CLUED",
    "CLUMP", "CLUNG", "COACH", "COAST", "COBRA", "COCOA", "COLON", "COLOR",
    "COMET", "COMFY", "COMIC", "COMMA", "CONCH", "CONDO", "CONIC", "CORAL",
    "CORNY", "COUCH", "COUGH", "COULD", "COUNT", "COUPE", "COURT", "COVEN",
    "COVER", "COVET", "COWER", "COYLY", "CRACK", "CRAFT", "CRAMP", "CRANE",
    "CRANK", "CRASH", "CRASS", "CRATE", "CRAVE", "CRAWL", "CRAZE", "CRAZY",
    "CREAK", "CREAM", "CREDO", "CREED", "CREEK", "CREEP", "CREME", "CREPE",
    "CREPT", "CRESS", "CREST", "CRICK", "CRIED", "CRIER", "CRIME", "CRIMP",
    "CRISP", "CROAK", "CROCK", "CRONE", "CRONY", "CROOK", "CROSS", "CROUP",
    "CROWD", "CROWN", "CRUDE", "CRUEL", "CRUMB", "CRUMP", "CRUSH", "CRUST",
    "CRYPT", "CUBIC", "CUMIN", "CURIO", "CURLY", "CURRY", "CURSE", "CURVE",
    "CURVY", "CUTIE", "CYBER", "CYCLE", "CYNIC", "DADDY", "DAILY", "DAIRY",
    "DAISY", "DALLY", "DANCE", "DANDY", "DATUM", "DAUNT", "DEALT", "DEATH",
    "DEBAR", "DEBIT", "DEBUG", "DEBUT", "DECAL", "DECAY", "DECOR", "DECOY",
    "DECRY", "DEFER", "DEITY", "DELAY", "DELTA", "DELVE", "DEMON", "DEMUR",
    "DENIM", "DENSE", "DEPOT", "DEPTH", "DERBY", "DETER", "DETOX", "DEUCE",
    "DEVIL", "DIARY", "DICEY", "DIGIT", "DILLY", "DIMLY", "DINER", "DINGO",
    "DINGY", "DIODE", "DIRGE", "DIRTY", "DISCO", "DITCH", "DITTO", "DITTY",
    "DIVER", "DIZZY", "DODGE", "DODGY", "DOGMA", "DOING", "DOLLY", "DONOR",
    "DONUT", "DOPEY", "DOUBT", "DOUGH", "DOWDY", "DOWEL", "DOWNY", "DOWRY",
    "DOZEN", "DRAFT", "DRAIN", "DRAKE", "DRAMA", "DRANK", "DRAPE", "DRAWL",
    "DRAWN", "DREAD", "DREAM", "DRESS", "DRIED", "DRIER", "DRIFT", "DRILL",
    "DRINK", "DRIVE", "DROLL", "DRONE", "DROOL", "DROOP", "DROSS", "DROVE",
    "DROWN", "DRUID", "DRUNK", "DRYER", "DRYLY", "DUCHY", "DULLY", "DUMMY",
    "DUMPY", "DUNCE", "DUSKY", "DUSTY", "DUTCH", "DUVET", "DWARF", "DWELL",
    "DWELT", "DYING", "EAGER", "EAGLE", "EARLY", "EARTH", "EASEL", "EATEN",
    "EATER", "EBONY", "ECLAT", "EDICT", "EDIFY", "EERIE", "EGRET", "EIGHT",
    "EJECT", "EKING", "ELATE", "ELBOW", "ELDER", "ELECT", "ELEGY", "ELFIN",
    "ELIDE", "ELITE", "ELOPE", "ELUDE", "EMAIL", "EMBED", "EMBER", "EMCEE",
    "EMPTY", "ENACT", "ENDOW", "ENEMA", "ENEMY", "ENJOY", "ENNUI", "ENSUE",
    "ENTER", "ENTRY", "ENVOY", "EPOCH", "EPOXY", "EQUAL", "EQUIP", "ERASE",
    "ERECT", "ERODE", "ERROR", "ERUPT", "ESSAY", "ESTER", "ETHER", "ETHIC",
    "ETHOS", "EVADE", "EVENT", "EVERY", "EVICT", "EVOKE", "EXACT", "EXALT",
    "EXCEL", "EXERT", "EXILE", "EXIST", "EXPEL", "EXTOL", "EXTRA", "EXULT",
    "FABLE", "FACET", "FAINT", "FAIRY", "FAITH", "FALSE", "FANCY", "FANNY",
    "FARCE", "FATAL", "FATTY", "FAULT", "FAUNA", "FAVOR", "FEAST", "FEIGN",
    "FEINT", "FELLA", "FELON", "FEMME", "FEMUR", "FENCE", "FERAL", "FERRY",
    "FETAL", "FETCH", "FETID", "FETUS", "FEVER", "FEWER", "FIBER", "FICUS",
    "FIELD", "FIEND", "FIERY", "FIFTH", "FIFTY", "FIGHT", "FILER", "FILET",
    "FILLY", "FILMY", "FILTH", "FINAL", "FINCH", "FINER", "FIRST", "FISHY",
    "FIXER", "FIZZY", "FJORD", "FLACK", "FLAIL", "FLAIR", "FLAKE", "FLAKY",
    "FLAME", "FLANK", "FLARE", "FLASH", "FLASK", "FLECK", "FLEET", "FLESH",
    "FLICK", "FLIER", "FLING", "FLINT", "FLIRT", "FLOAT", "FLOCK", "FLOOD",
    "FLOOR", "FLORA", "FLOSS", "FLOUR", "FLOUT", "FLOWN", "FLUFF", "FLUID",
    "FLUKE", "FLUME", "FLUNG", "FLUNK", "FLUSH", "FLUTE", "FLYER", "FOAMY",
    "FOCAL", "FOCUS", "FOGGY", "FOIST", "FOLIO", "FOLLY", "FORAY", "FORCE",
    "FORGE", "FORGO", "FORTE", "FORTH", "FORTY", "FORUM", "FOUND", "FOYER",
    "FRAIL", "FRAME", "FRANK", "FRAUD", "FREAK", "FREED", "FREER", "FRESH",
    "FRIAR", "FRIED", "FRILL", "FRISK", "FRITZ", "FROCK", "FROND", "FRONT",
    "FROST", "FROTH", "FROWN", "FROZE", "FRUIT", "FUDGE", "FUGUE", "FULLY",
    "FUNGI", "FUNKY", "FUNNY", "FUROR", "FURRY", "FUSSY", "FUZZY", "GAFFE",
    "GAILY", "GAMER", "GAMMA", "GAMUT", "GASSY", "GAUDY", "GAUGE", "GAUNT",
    "GAUZE", "GAVEL", "GAWKY", "GAYER", "GAZER", "GECKO", "GEEKY", "GEESE",
    "GENIE", "GENRE", "GHOST", "GHOUL", "GIANT", "GIDDY", "GIPSY", "GIRLY",
    "GIRTH", "GIVEN", "GIVER", "GLADE", "GLAND", "GLARE", "GLASS", "GLAZE",
    "GLEAM", "GLEAN", "GLIDE", "GLINT", "GLOAT", "GLOBE", "GLOOM", "GLORY",
    "GLOSS", "GLOVE", "GLYPH", "GNASH", "GNOME", "GODLY", "GOING", "GOLEM",
    "GOLLY", "GONAD", "GONER", "GOODY", "GOOEY", "GOOFY", "GOOSE", "GORGE",
    "GOUGE", "GOURD", "GRACE", "GRADE", "GRAFT", "GRAIL", "GRAIN", "GRAND",
    "GRANT", "GRAPE", "GRAPH", "GRASP", "GRASS", "GRATE", "GRAVE", "GRAVY",
    "GRAZE", "GREAT", "GREED", "GREEN", "GREET", "GRIEF", "GRILL", "GRIME",
    "GRIMY", "GRIND", "GRIPE", "GROAN", "GROIN", "GROOM", "GROPE", "GROSS",
    "GROUP", "GROUT", "GROVE", "GROWL", "GROWN", "GRUEL", "GRUFF", "GRUNT",
    "GUARD", "GUAVA", "GUESS", "GUEST", "GUIDE", "GUILD", "GUILE", "GUILT",
    "GUISE", "GULCH", "GULLY", "GUMBO", "GUMMY", "GUPPY", "GUSTO", "GUSTY",
    "GYPSY", "HABIT", "HAIRY", "HALVE", "HANDY", "HAPPY", "HARDY", "HAREM",
    "HARPY", "HARRY", "HARSH", "HASTE", "HASTY", "HATCH", "HATER", "HAUNT",
    "HAUTE", "HAVEN", "HAVOC", "HAZEL", "HEADY", "HEARD", "HEART", "HEATH",
    "HEAVE", "HEAVY", "HEDGE", "HEFTY", "HEIST", "HELIX", "HELLO", "HENCE",
    "HERON", "HILLY", "HINGE", "HIPPO", "HIPPY", "HITCH", "HOARD", "HOBBY",
    "HOIST", "HOLLY", "HOMER", "HONEY", "HONOR", "HORDE", "HORNY", "HORSE",
    "HOTEL", "HOTLY", "HOUND", "HOUSE", "HOVEL", "HOVER", "HOWDY", "HUMAN",
    "HUMID", "HUMOR", "HUMPH", "HUMUS", "HUNCH", "HUNKY", "HURRY", "HUSKY",
    "HUSSY", "HUTCH", "HYDRO", "HYENA", "HYMEN", "HYPER", "ICILY", "ICING",
    "IDEAL", "IDIOM", "IDIOT", "IDLER", "IDYLL", "IGLOO", "ILIAC", "IMAGE",
    "IMBUE", "IMPEL", "IMPLY", "INANE", "INBOX", "INCUR", "INDEX", "INEPT",
    "INERT", "INFER", "INGOT", "INLAY", "INLET", "INNER", "INPUT", "INTER",
    "INTRO", "IONIC", "IRATE", "IRONY", "ISLET", "ISSUE", "ITCHY", "IVORY",
    "JAUNT", "JAZZY", "JELLY", "JERKY", "JETTY", "JEWEL", "JIFFY", "JOINT",
    "JOIST", "JOKER", "JOLLY", "JOUST", "JUDGE", "JUICE", "JUICY", "JUMBO",
    "JUMPY", "JUNTA", "JUNTO", "JUROR", "KAPPA", "KARMA", "KAYAK", "KEBAB",
    "KHAKI", "KINKY", "KIOSK", "KITTY", "KNACK", "KNAVE", "KNEAD", "KNEED",
    "KNEEL", "KNELT", "KNIFE", "KNOCK", "KNOLL", "KNOWN", "KOALA", "KRILL",
    "LABEL", "LABOR", "LADEN", "LADLE", "LAGER", "LANCE", "LANKY", "LAPEL",
    "LAPSE", "LARGE", "LARVA", "LASSO", "LATCH", "LATER", "LATHE", "LATTE",
    "LAUGH", "LAYER", "LEACH", "LEAFY", "LEAKY", "LEANT", "LEAPT", "LEARN",
    "LEASE", "LEASH", "LEAST", "LEAVE", "LEDGE", "LEECH", "LEERY", "LEFTY",
    "LEGAL", "LEGGY", "LEMON", "LEMUR", "LEPER", "LEVEL", "LEVER", "LIBEL",
    "LIEGE", "LIGHT", "LIKEN", "LILAC", "LIMBO", "LIMIT", "LINEN", "LINER",
    "LINGO", "LIPID", "LITHE", "LIVER", "LIVID", "LLAMA", "LOAMY", "LOATH",
    "LOBBY", "LOCAL", "LOCUS", "LODGE", "LOFTY", "LOGIC", "LOGIN", "LOOPY",
    "LOOSE", "LORRY", "LOSER", "LOUSE", "LOUSY", "LOVER", "LOWER", "LOWLY",
    "LOYAL", "LUCID", "LUCKY", "LUMEN", "LUMPY", "LUNAR", "LUNCH", "LUNGE",
    "LUPUS", "LURCH", "LURID", "LUSTY", "LYING", "LYMPH", "LYNCH", "LYRIC",
    "MACAW", "MACHO", "MACRO", "MADAM", "MADLY", "MAFIA", "MAGIC", "MAGMA",
    "MAIZE", "MAJOR", "MAKER", "MAMBO", "MAMMA", "MAMMY", "MANGA", "MANGE",
    "MANGO", "MANGY", "MANIA", "MANIC", "MANLY", "MANOR", "MAPLE", "MARCH",
    "MARRY", "MARSH", "MASON", "MASSE", "MATCH", "MATEY", "MAUVE", "MAXIM",
    "MAYBE", "MAYOR", "MEALY", "MEANT", "MEATY", "MECCA", "MEDAL", "MEDIA",
    "MEDIC", "MELEE", "MELON", "MERCY", "MERGE", "MERIT", "MERRY", "METAL",
    "METER", "METRO", "MICRO", "MIDGE", "MIDST", "MIGHT", "MILKY", "MIMIC",
    "MINCE", "MINER", "MINIM", "MINOR", "MINTY", "MINUS", "MIRTH", "MISER",
    "MISSY", "MOCHA", "MODAL", "MODEL", "MODEM", "MOGUL", "MOIST", "MOLAR",
    "MOLDY", "MONEY", "MONTH", "MOODY", "MOOSE", "MORAL", "MORON", "MORPH",
    "MOSSY", "MOTEL", "MOTIF", "MOTOR", "MOTTO", "MOULT", "MOUND", "MOUNT",
    "MOURN", "MOUSE", "MOUTH", "MOVER", "MOVIE", "MOWER", "MUCKY", "MUCUS",
    "MUDDY", "MULCH", "MUMMY", "MUNCH", "MURAL", "MURKY", "MUSHY", "MUSIC",
    "MUSKY", "MUSTY", "MYRRH", "NADIR", "NAIVE", "NANNY", "NASAL", "NASTY",
    "NATAL", "NAVAL", "NAVEL", "NEEDY", "NEIGH", "NERDY", "NERVE", "NEVER",
    "NEWER", "NEWLY", "NICER", "NICHE", "NIECE", "NIGHT", "NINJA", "NINNY",
    "NINTH", "NOBLE", "NOBLY", "NOISE", "NOISY", "NOMAD", "NOOSE", "NORTH",
    "NOSEY", "NOTCH", "NOVEL", "NUDGE", "NURSE", "NUTTY", "NYLON", "NYMPH",
    "OAKEN", "OBESE", "OCCUR", "OCEAN", "OCTAL", "OCTET", "ODDER", "ODDLY",
    "OFFAL", "OFFER", "OFTEN", "OLDEN", "OLDER", "OLIVE", "OMBRE", "OMEGA",
    "ONION", "ONSET", "OPERA", "OPINE", "OPIUM", "OPTIC", "ORBIT", "ORDER",
    "ORGAN", "OTHER", "OTTER", "OUGHT", "OUNCE", "OUTDO", "OUTER", "OUTGO",
    "OVARY", "OVATE", "OVERT", "OVINE", "OVOID", "OWING", "OWNER", "OXIDE",
    "OZONE", "PADDY", "PAGAN", "PAINT", "PALER", "PALSY", "PANEL", "PANIC",
    "PANSY", "PAPAL", "PAPER", "PARER", "PARKA", "PARRY", "PARSE", "PARTY",
    "PASTA", "PASTE", "PASTY", "PATCH", "PATIO", "PATSY", "PATTY", "PAUSE",
    "PAYEE", "PAYER", "PEACE", "PEACH", "PEARL", "PECAN", "PEDAL", "PENAL",
    "PENCE", "PENNE", "PENNY", "PERCH", "PERIL", "PERKY", "PESKY", "PESTO",
    "PETAL", "PETTY", "PHASE", "PHONE", "PHONY", "PHOTO", "PIANO", "PICKY",
    "PIECE", "PIETY", "PIGGY", "PILOT", "PINCH", "PINEY", "PINKY", "PINTO",
    "PIPER", "PIQUE", "PITCH", "PITHY", "PIVOT", "PIXEL", "PIXIE", "PIZZA",
    "PLACE", "PLAID", "PLAIN", "PLAIT", "PLANE", "PLANK", "PLANT", "PLATE",
    "PLAZA", "PLEAD", "PLEAT", "PLIED", "PLIER", "PLUCK", "PLUMB", "PLUME",
    "PLUMP", "PLUNK", "PLUSH", "POESY", "POINT", "POISE", "POKER", "POLAR",
    "POLKA", "POLYP", "POOCH", "POPPY", "PORCH", "POSER", "POSIT", "POSSE",
    "POUCH", "POUND", "POUTY", "POWER", "PRANK", "PRAWN", "PREEN", "PRESS",
    "PRICE", "PRICK", "PRIDE", "PRIED", "PRIME", "PRIMO", "PRINT", "PRIOR",
    "PRISM", "PRIVY", "PRIZE", "PROBE", "PRONE", "PRONG", "PROOF", "PROSE",
    "PROUD", "PROVE", "PROWL", "PROXY", "PRUDE", "PRUNE", "PSALM", "PUBIC",
    "PUDGY", "PUFFY", "PULPY", "PULSE", "PUNCH", "PUPIL", "PUPPY", "PUREE",
    "PURER", "PURGE", "PURSE", "PUSHY", "PUTTY", "PYGMY", "QUACK", "QUAIL",
    "QUAKE", "QUALM", "QUARK", "QUART", "QUASH", "QUASI", "QUEEN", "QUEER",
    "QUELL", "QUERY", "QUEST", "QUEUE", "QUICK", "QUIET", "QUILL", "QUILT",
    "QUIRK", "QUITE", "QUOTA", "QUOTE", "QUOTH", "RABBI", "RABID", "RACER",
    "RADAR", "RADII", "RADIO", "RAINY", "RAISE", "RAJAH", "RALLY", "RALPH",
    "RAMEN", "RANCH", "RANDY", "RANGE", "RAPID", "RARER", "RASPY", "RATIO",
    "RATTY", "RAVEN", "RAYON", "RAZOR", "REACH", "REACT", "READY", "REALM",
    "REARM", "REBAR", "REBEL", "REBUS", "REBUT", "RECAP", "RECUR", "RECUT",
    "REEDY", "REFER", "REFIT", "REGAL", "REHAB", "REIGN", "RELAX", "RELAY",
    "RELIC", "REMIT", "RENAL", "RENEW", "REPAY", "REPEL", "REPLY", "RERUN",
    "RESET", "RESIN", "RETCH", "RETRO", "RETRY", "REUSE", "REVEL", "REVUE",
    "RHINO", "RHYME", "RIDER", "RIDGE", "RIFLE", "RIGHT", "RIGID", "RIGOR",
    "RINSE", "RIPEN", "RIPER", "RISEN", "RISER", "RISKY", "RIVAL", "RIVER",
    "RIVET", "ROACH", "ROAST", "ROBIN", "ROBOT", "ROCKY", "RODEO", "ROGER",
    "ROGUE", "ROOMY", "ROOST", "ROTOR", "ROUGE", "ROUGH", "ROUND", "ROUSE",
    "ROUTE", "ROVER", "ROWDY", "ROWER", "ROYAL", "RUDDY", "RUDER", "RUGBY",
    "RULER", "RUMBA", "RUMOR", "RUPEE", "RURAL", "RUSTY", "SADLY", "SAFER",
    "SAINT", "SALAD", "SALLY", "SALON", "SALSA", "SALTY", "SALVE", "SALVO",
    "SANDY", "SANER", "SAPPY", "SASSY", "SATIN", "SATYR", "SAUCE", "SAUCY",
    "SAUNA", "SAUTE", "SAVOR", "SAVOY", "SAVVY", "SCALD", "SCALE", "SCALP",
    "SCALY", "SCAMP", "SCANT", "SCARE", "SCARF", "SCARY", "SCENE", "SCENT",
    "SCION", "SCOFF", "SCOLD", "SCONE", "SCOOP", "SCOPE", "SCORE", "SCORN",
    "SCOUR", "SCOUT", "SCOWL", "SCRAM", "SCRAP", "SCREE", "SCREW", "SCRUB",
    "SCRUM", "SCUBA", "SEDAN", "SEEDY", "SEGUE", "SEIZE", "SEMEN", "SENSE",
    "SEPIA", "SERIF", "SERUM", "SERVE", "SETUP", "SEVEN", "SEVER", "SEWER",
    "SHACK", "SHADE", "SHADY", "SHAFT", "SHAKE", "SHAKY", "SHALE", "SHALL",
    "SHALT", "SHAME", "SHANK", "SHAPE", "SHARD", "SHARE", "SHARK", "SHARP",
    "SHAVE", "SHAWL", "SHEAR", "SHEEN", "SHEEP", "SHEER", "SHEET", "SHEIK",
    "SHELF", "SHELL", "SHIED", "SHIFT", "SHINE", "SHINY", "SHIRE", "SHIRK",
    "SHIRT", "SHOAL", "SHOCK", "SHONE", "SHOOK", "SHOOT", "SHORE", "SHORN",
    "SHORT", "SHOUT", "SHOVE", "SHOWN", "SHOWY", "SHREW", "SHRUB", "SHRUG",
    "SHUCK", "SHUNT", "SHUSH", "SHYLY", "SIEGE", "SIEVE", "SIGHT", "SIGMA",
    "SILKY", "SILLY", "SINCE", "SINEW", "SINGE", "SIREN", "SISSY", "SIXTH",
    "SIXTY", "SKATE", "SKIER", "SKIFF", "SKILL", "SKIMP", "SKIRT", "SKULK",
    "SKULL", "SKUNK", "SLACK", "SLAIN", "SLANG", "SLANT", "SLASH", "SLATE",
    "SLAVE", "SLEEK", "SLEEP", "SLEET", "SLEPT", "SLICE", "SLICK", "SLIDE",
    "SLIME", "SLIMY", "SLING", "SLINK", "SLOOP", "SLOPE", "SLOSH", "SLOTH",
    "SLUMP", "SLUNG", "SLUNK", "SLURP", "SLUSH", "SLYLY", "SMACK", "SMALL",
    "SMART", "SMASH", "SMEAR", "SMELL", "SMELT", "SMILE", "SMIRK", "SMITE",
    "SMITH", "SMOCK", "SMOKE", "SMOKY", "SMOTE", "SNACK", "SNAFU", "SNAIL",
    "SNAKE", "SNAKY", "SNARE", "SNARL", "SNEAK", "SNEER", "SNIDE", "SNIFF",
    "SNIPE", "SNOOP", "SNORE", "SNORT", "SNOUT", "SNOWY", "SNUCK", "SNUFF",
    "SOAPY", "SOBER", "SOGGY", "SOLAR", "SOLID", "SOLVE", "SONAR", "SONIC",
    "SOOTH", "SOOTY", "SORRY", "SOUND", "SOUTH", "SOWER", "SPACE", "SPADE",
    "SPANK", "SPARE", "SPARK", "SPASM", "SPAWN", "SPEAK", "SPEAR", "SPECK",
    "SPEED", "SPELL", "SPELT", "SPEND", "SPENT", "SPERM", "SPICE", "SPICY",
    "SPIED", "SPIEL", "SPIKE", "SPIKY", "SPILL", "SPILT", "SPINE", "SPINY",
    "SPIRE", "SPITE", "SPLAT", "SPLIT", "SPOIL", "SPOKE", "SPOOF", "SPOOK",
    "SPOOL", "SPOON", "SPORE", "SPORT", "SPOUT", "SPRAY", "SPREE", "SPRIG",
    "SPUNK", "SPURN", "SPURT", "SQUAD", "SQUAT", "SQUIB", "STACK", "STAFF",
    "STAGE", "STAID", "STAIN", "STAIR", "STAKE", "STALE", "STALK", "STALL",
    "STAMP", "STAND", "STANK", "STARE", "STARK", "START", "STASH", "STATE",
    "STAVE", "STEAD", "STEAK", "STEAL", "STEAM", "STEED", "STEEL", "STEEP",
    "STEER", "STEIN", "STERN", "STICK", "STIFF", "STILL", "STILT", "STING",
    "STINK", "STINT", "STOCK", "STOIC", "STOKE", "STOLE", "STOMP", "STONE",
    "STONY", "STOOD", "STOOL", "STOOP", "STORE", "STORK", "STORM", "STORY",
    "STOUT", "STOVE", "STRAP", "STRAW", "STRAY", "STRIP", "STRUT", "STUCK",
    "STUDY", "STUFF", "STUMP", "STUNG", "STUNK", "STUNT", "STYLE", "SUAVE",
    "SUGAR", "SUING", "SUITE", "SULKY", "SULLY", "SUMAC", "SUNNY", "SUPER",
    "SURER", "SURGE", "SURLY", "SUSHI", "SWAMI", "SWAMP", "SWARM", "SWASH",
    "SWATH", "SWEAR", "SWEAT", "SWEEP", "SWEET", "SWELL", "SWEPT", "SWIFT",
    "SWILL", "SWINE", "SWING", "SWIRL", "SWISH", "SWOON", "SWOOP", "SWORD",
    "SWORE", "SWORN", "SWUNG", "SYNOD", "SYRUP", "TABBY", "TABLE", "TABOO",
    "TACIT", "TACKY", "TAFFY", "TAINT", "TAKEN", "TAKER", "TALLY", "TALON",
    "TAMER", "TANGO", "TANGY", "TAPER", "TAPIR", "TARDY", "TAROT", "TASTE",
    "TASTY", "TATTY", "TAUNT", "TAWNY", "TEACH", "TEARY", "TEASE", "TEDDY",
    "TEETH", "TEMPO", "TENET", "TENOR", "TENSE", "TENTH", "TEPEE", "TEPID",
    "TERRA", "TERSE", "TESTY", "THANK", "THEFT", "THEIR", "THEME", "THERE",
    "THESE", "THETA", "THICK", "THIEF", "THIGH", "THING", "THINK", "THIRD",
    "THONG", "THORN", "THOSE", "THREE", "THREW", "THROB", "THROW", "THRUM",
    "THUMB", "THUMP", "THYME", "TIARA", "TIBIA", "TIDAL", "TIGER", "TIGHT",
    "TILDE", "TIMER", "TIMID", "TIPSY", "TITAN", "TITHE", "TITLE", "TOAST",
    "TODAY", "TODDY", "TOKEN", "TONAL", "TONGA", "TONIC", "TOOTH", "TOPAZ",
    "TOPIC", "TORCH", "TORSO", "TORUS", "TOTAL", "TOTEM", "TOUCH", "TOUGH",
    "TOWEL", "TOWER", "TOXIC", "TOXIN", "TRACE", "TRACK", "TRACT", "TRADE",
    "TRAIL", "TRAIN", "TRAIT", "TRAMP", "TRASH", "TRAWL", "TREAD", "TREAT",
    "TREND", "TRIAD", "TRIAL", "TRIBE", "TRICE", "TRICK", "TRIED", "TRIPE",
    "TRITE", "TROLL", "TROOP", "TROPE", "TROUT", "TROVE", "TRUCE", "TRUCK",
    "TRUER", "TRULY", "TRUMP", "TRUNK", "TRUSS", "TRUST", "TRUTH", "TRYST",
    "TUBAL", "TUBER", "TULIP", "TULLE", "TUMOR", "TUNIC", "TURBO", "TUTOR",
    "TWANG", "TWEAK", "TWEED", "TWEET", "TWICE", "TWINE", "TWIRL", "TWIST",
    "TWIXT", "TYING", "UDDER", "ULCER", "ULTRA", "UMBRA", "UNCLE", "UNCUT",
    "UNDER", "UNDID", "UNDUE", "UNFED", "UNFIT", "UNIFY", "UNION", "UNITE",
    "UNITY", "UNLIT", "UNMET", "UNSET", "UNTIE", "UNTIL", "UNWED", "UNZIP",
    "UPPER", "UPSET", "URBAN", "URINE", "USAGE", "USHER", "USING", "USUAL",
    "USURP", "UTILE", "UTTER", "VAGUE", "VALET", "VALID", "VALOR", "VALUE",
    "VALVE", "VAPID", "VAPOR", "VAULT", "VAUNT", "VEGAN", "VENOM", "VENUE",
    "VERGE", "VERSE", "VERSO", "VERVE", "VICAR", "VIDEO", "VIGIL", "VIGOR",
    "VILLA", "VINYL", "VIOLA", "VIPER", "VIRAL", "VIRUS", "VISIT", "VISOR",
    "VISTA", "VITAL", "VIVID", "VIXEN", "VOCAL", "VODKA", "VOGUE", "VOICE",
    "VOILA", "VOMIT", "VOTER", "VOUCH", "VOWEL", "VYING", "WACKY", "WAFER",
    "WAGER", "WAGON", "WAIST", "WAIVE", "WALTZ", "WARTY", "WASTE", "WATCH",
    "WATER", "WAVER", "WAXEN", "WEARY", "WEAVE", "WEDGE", "WEEDY", "WEIGH",
    "WEIRD", "WELCH", "WELSH", "WHACK", "WHALE", "WHARF", "WHEAT", "WHEEL",
    "WHELP", "WHERE", "WHICH", "WHIFF", "WHILE", "WHINE", "WHINY", "WHIRL",
    "WHISK", "WHITE", "WHOLE", "WHOOP", "WHOSE", "WIDEN", "WIDER", "WIDOW",
    "WIDTH", "WIELD", "WIGHT", "WILLY", "WIMPY", "WINCE", "WINCH", "WINDY",
    "WISER", "WISPY", "WITCH", "WITTY", "WOKEN", "WOMAN", "WOMEN", "WOODY",
    "WOOER", "WOOLY", "WOOZY", "WORDY", "WORLD", "WORRY", "WORSE", "WORST",
    "WORTH", "WOULD", "WOUND", "WOVEN", "WRACK", "WRATH", "WREAK", "WRECK",
    "WREST", "WRING", "WRIST", "WRITE", "WRONG", "WROTE", "WRUNG", "WRYLY",
    "YACHT", "YEARN", "YEAST", "YIELD", "YOUNG", "YOUTH", "ZEBRA", "ZESTY",
    "ZONAL",
    # 6-to-8 letter bonus words
    "ACTION", "ANALOG", "ANCHOR", "ANIMAL", "ANSWER", "ARCADE", "ARCANE",
    "ARCHER", "AROUND", "ARTIST", "ATOMIC", "ATTACK", "BEACON", "BEAUTY",
    "BECOME", "BEFORE", "BEHOLD", "BELIEF", "BINARY", "BLAZER", "BORDER",
    "BOUNCE", "BRANCH", "BREATH", "BRIDGE", "BRIGHT", "BROKEN", "BRONZE",
    "BUFFER", "BURNER", "BUTTON", "CANYON", "CARBON", "CASTLE", "CENTER",
    "CHANCE", "CHANGE", "CHARGE", "CIPHER", "CIRCLE", "COBALT", "CODING",
    "COMBAT", "COMING", "CORNER", "COSMIC", "COURSE", "CREATE", "CREDIT",
    "CRISIS", "CRYSTAL", "CUSTOM", "DAMAGE", "DANCER", "DANGER", "DEALER",
    "DECIDE", "DEFEAT", "DEFEND", "DEFINE", "DEGREE", "DESIGN", "DETAIL",
    "DEVICE", "DIRECT", "DOCTOR", "DOMAIN", "DOUBLE", "DRAGON", "DRIVEN",
    "DRIVER", "DYNAMIC", "EAGLES", "EDITOR", "EFFECT", "EFFORT", "EMERGE",
    "EMPIRE", "ENERGY", "ENGINE", "ENOUGH", "ESCAPE", "ESTATE", "ETHICS",
    "EVOLVE", "EXCEPT", "EXPAND", "EXPECT", "EXPERT", "EXPORT", "EXTEND",
    "FABRIC", "FACTOR", "FALCON", "FAMILY", "FATHOM", "FILTER", "FINGER",
    "FINISH", "FLIGHT", "FLOWER", "FLYING", "FOLLOW", "FORCED", "FOREST",
    "FORGET", "FORMAT", "FORMER", "FOSSIL", "FOSTER", "FROZEN", "FUTURE",
    "GALAXY", "GARDEN", "GATHER", "GENDER", "GENIUS", "GLOBAL", "GOLDEN",
    "GROUND", "GROWTH", "GUITAR", "HAMMER", "HANDLE", "HARBOR", "HAZARD",
    "HEALTH", "HEATER", "HEIGHT", "HEROIC", "HIDDEN", "HIGHER", "HONEST",
    "HORIZON", "IMPACT", "IMPORT", "INCOME", "INDEED", "INDOOR", "INFANT",
    "INFORM", "INJURY", "INSECT", "INSIDE", "INTENT", "INVEST", "ISLAND",
    "JUNGLE", "KEEPER", "KERNEL", "KNIGHT", "LAUNCH", "LAWYER", "LEADER",
    "LEAGUE", "LEGACY", "LEGEND", "LENGTH", "LESSON", "LETTER", "LINEAR",
    "LIQUID", "LISTEN", "LITTLE", "LIVING", "LOCKED", "LOGGER", "LONGER",
    "MAGNET", "MAKING", "MANAGE", "MANNER", "MANUAL", "MARGIN", "MARINE",
    "MARKER", "MARKET", "MASTER", "MATRIX", "MATTER", "MEDIUM", "MEMORY",
    "MENTAL", "METEOR", "METHOD", "MIDDLE", "MINING", "MIRROR", "MOBILE",
    "MODERN", "MODULE", "MOMENT", "MOTION", "MOVING", "MURDER", "MUSCLE",
    "MUSEUM", "MUTUAL", "MYSTIC", "NARROW", "NATION", "NATIVE", "NATURE",
    "NEARBY", "NEBULA", "NEEDLE", "NEURAL", "NORMAL", "NOTICE", "NOTION",
    "NUMBER", "OBJECT", "OBTAIN", "OFFICE", "ONLINE", "OPTION", "ORANGE",
    "ORBITAL", "ORIGIN", "OUTPUT", "OXYGEN", "PACKET", "PALACE", "PARENT",
    "PARTLY", "PATENT", "PATROL", "PATTERN", "PENCIL", "PEOPLE", "PERIOD",
    "PERMIT", "PERSON", "PHRASE", "PLANET", "PLAYER", "POCKET", "POETRY",
    "POLICE", "POLICY", "PORTAL", "POSTER", "POWDER", "PRAISE", "PRAYER",
    "PREFER", "PRETTY", "PRINCE", "PRISON", "PROFIT", "PROPER", "PROTON",
    "PUBLIC", "PUZZLE", "PYTHON", "QUARTZ", "QUIVER", "RADIAL", "RADIUS",
    "RANDOM", "RANGER", "RATHER", "RATING", "REACTOR", "READER", "REALLY",
    "REASON", "RECALL", "RECENT", "RECORD", "REDUCE", "REFORM", "REFUGE",
    "REGARD", "REGION", "RELATE", "RELIEF", "REMAIN", "REMOTE", "REMOVE",
    "RENDER", "REPAIR", "REPEAT", "REPORT", "RESCUE", "RESORT", "RESULT",
    "RETAIL", "RETAIN", "RETURN", "REVEAL", "REVIEW", "REWARD", "RHYTHM",
    "RIBBON", "RIDDLE", "RIPPLE", "ROCKET", "ROUTER", "RUBBER", "RUNNER",
    "SACRED", "SAFETY", "SALARY", "SAMPLE", "SAVING", "SCALAR", "SCHEME",
    "SCHOOL", "SCREEN", "SCRIPT", "SEARCH", "SEASON", "SECOND", "SECRET",
    "SECTOR", "SECURE", "SELECT", "SENIOR", "SENSOR", "SERIES", "SERVER",
    "SETTLE", "SEVERE", "SHADOW", "SHIELD", "SIGNAL", "SILENT", "SILVER",
    "SIMPLE", "SIMPLY", "SINGER", "SINGLE", "SISTER", "SKETCH", "SLIGHT",
    "SMOOTH", "SOCCER", "SOCIAL", "SOCKET", "SODIUM", "SOURCE", "SPIRIT",
    "SPREAD", "SPRING", "SPRINT", "SQUARE", "STABLE", "STATUS", "STEADY",
    "STREAM", "STREET", "STRESS", "STRICT", "STRIKE", "STRING", "STRONG",
    "STUDIO", "SUBMIT", "SUBTLE", "SUDDEN", "SUMMER", "SUMMIT", "SUPPLY",
    "SURELY", "SURVEY", "SWITCH", "SYMBOL", "SYSTEM", "TABLET", "TACTIC",
    "TALENT", "TARGET", "TEMPLE", "TENDER", "TENNIS", "THEORY", "THIRTY",
    "THREAT", "THRONE", "TIMBER", "TISSUE", "TOWARD", "TRADER", "TRAVEL",
    "TREATY", "TRIPLE", "TROPHY", "TUNNEL", "TURTLE", "TWELVE", "UNIQUE",
    "UNLOCK", "UPDATE", "UPLOAD", "VALLEY", "VECTOR", "VELVET", "VENDOR",
    "VESSEL", "VICTIM", "VISION", "VISUAL", "VOLUME", "WALKER", "WEALTH",
    "WEAPON", "WEIGHT", "WINDOW", "WINNER", "WINTER", "WISDOM", "WIZARD",
    "WONDER", "WORKER", "WRITER", "YELLOW", "ZENITH", "ZIRCON",
)

DICTIONARY: frozenset[str] = frozenset(WORD_BANK)

# Weighted letter pools that keep boards consistently playable and fun.
VOWEL_POOL = "AAAEEEIIIOOOU"
CONSONANT_POOL = "BBCCDDDFFGGHHJKLLMMNNNNPPQRRRSSSSTTTTWWXYZ"

LETTER_POINTS: dict[str, int] = {
    "A": 2, "E": 2, "I": 2, "O": 2, "U": 3,
    "L": 2, "N": 2, "R": 2, "S": 2, "T": 2,
    "D": 3, "G": 3, "B": 4, "C": 4, "M": 4, "P": 4,
    "F": 5, "H": 5, "V": 5, "W": 5, "Y": 5,
    "K": 6, "J": 8, "X": 8, "Q": 10, "Z": 10,
}

MAX_TURNS = 6
TARGET_SCORE = 150
MAX_SWAPS = 2
MAX_VENTS = 1
MAX_CHARGE = 3
SURGE_BONUS_STEP = 5


@dataclass
class ReactorSlot:
    """Represents one slot in the 8-slot Letter Reactor."""

    letter: str
    next_letter: str
    charge: int = 0

    @property
    def kind(self) -> str:
        return "V" if self.letter in VOWELS else "C"


@dataclass
class TurnRecord:
    """Stores summary details for the post-game breakdown."""

    turn: int
    word: str
    points: int
    overloaded: int
    multiplier: int
    surge_bonus: int = 0


def draw_letter(rng: random.Random, want_vowel: bool) -> str:
    pool = VOWEL_POOL if want_vowel else CONSONANT_POOL
    return rng.choice(pool)


def build_initial_slots(rng: random.Random) -> list[ReactorSlot]:
    """Create 8 balanced slots (3 vowels, 5 consonants) with visible next tiles."""
    pattern = [False, True, False, False, True, False, True, False]
    rng.shuffle(pattern)
    slots: list[ReactorSlot] = []
    for is_vowel in pattern:
        cur = draw_letter(rng, is_vowel)
        nxt = draw_letter(rng, not is_vowel if rng.random() < 0.35 else is_vowel)
        slots.append(ReactorSlot(letter=cur, next_letter=nxt, charge=0))
    return slots


def find_slot_assignment(word: str, slots: list[ReactorSlot]) -> list[int] | None:
    """Assign each character of word to a distinct reactor slot, preferring higher charge.

    When duplicate letters exist on the reactor, picking the highest-charge slot
    first maximizes overload multiplier potential on that turn.
    """
    used: set[int] = set()
    chosen: list[int] = []
    for ch in word:
        candidates = [
            idx for idx, s in enumerate(slots)
            if idx not in used and s.letter == ch
        ]
        if not candidates:
            return None
        candidates.sort(key=lambda i: (-slots[i].charge, i))
        pick = candidates[0]
        used.add(pick)
        chosen.append(pick)
    return chosen


def score_word_preview(word: str, indices: list[int], slots: list[ReactorSlot]) -> tuple[int, int, int]:
    """Return (total_points, overloaded_count, multiplier) for a candidate assignment."""
    base = sum(LETTER_POINTS[slots[i].letter] + slots[i].charge * 3 for i in indices)
    length_bonus = max(0, len(word) - 3) * 4
    overloaded = sum(1 for i in indices if slots[i].charge >= 2)
    multiplier = 1 if overloaded < 2 else min(overloaded, 3)
    total = (base + length_bonus) * multiplier
    return total, overloaded, multiplier


def best_hints(slots: list[ReactorSlot], top_n: int = 5) -> list[tuple[int, str, int, int]]:
    """Find top tactical words currently playable on the reactor."""
    results: list[tuple[int, str, int, int]] = []
    for word in DICTIONARY:
        indices = find_slot_assignment(word, slots)
        if indices is None:
            continue
        pts, overloaded, mult = score_word_preview(word, indices, slots)
        results.append((pts, word, overloaded, mult))
    results.sort(key=lambda item: (-item[0], -len(item[1]), item[1]))
    return results[:top_n]


def render_board(
    slots: list[ReactorSlot],
    turn: int,
    score: int,
    swaps_left: int,
    vents_left: int,
    surge_streak: int,
) -> str:
    """Render an aligned ASCII reactor console showing tiles, charge, and previews."""
    width = 68
    header = (
        f"TURN {turn}/{MAX_TURNS} | SCORE {score:3d}/{TARGET_SCORE} "
        f"| SWAPS {swaps_left} | VENT {vents_left} | SURGE x{surge_streak}"
    )
    slot_ids = "  ".join(f" [{i + 1}]  " for i in range(len(slots)))
    letters = "  ".join(
        f"  {s.letter}{'*' if s.charge >= 2 else ' '}  " for s in slots
    )
    charges = "  ".join(
        f" {'#' * s.charge + '.' * (MAX_CHARGE - s.charge):^4s} " for s in slots
    )
    next_tiles = "  ".join(f" ->{s.next_letter}  " for s in slots)

    lines = [
        f"+{'=' * (width - 2)}+",
        f"| {header:<{width - 4}s} |",
        f"+{'-' * (width - 2)}+",
        f"|  {slot_ids:<{width - 6}s}  |",
        f"|  {letters:<{width - 6}s}  |",
        f"|  {charges:<{width - 6}s}  |",
        f"|  {next_tiles:<{width - 6}s}  |",
        f"+{'=' * (width - 2)}+",
    ]
    return "\n".join(lines)


def apply_word_play(
    word: str,
    indices: list[int],
    slots: list[ReactorSlot],
    rng: random.Random,
    surge_streak: int,
) -> tuple[int, int, int, list[int], int, int]:
    """Execute a word play: score it, update surge streak, mutate used slots, and resonate neighbors."""
    base_pts, overloaded, mult = score_word_preview(word, indices, slots)
    # Four-letter or longer words sustain the Surge Streak; 3-letter words vent heat and reset it.
    if len(word) >= 4:
        new_streak = surge_streak + 1
        surge_bonus = max(0, new_streak - 1) * SURGE_BONUS_STEP
    else:
        new_streak = 0
        surge_bonus = 0
    total_pts = base_pts + surge_bonus

    used_set = set(indices)
    # Neighbor Resonance: any unused slot touching a fired slot absorbs +1 Charge.
    resonated: set[int] = set()
    for idx in used_set:
        for neighbor in (idx - 1, idx + 1):
            if 0 <= neighbor < len(slots) and neighbor not in used_set:
                resonated.add(neighbor)

    for idx in used_set:
        slot = slots[idx]
        slot.letter = slot.next_letter
        want_vowel = slot.letter not in VOWELS and rng.random() < 0.45
        slot.next_letter = draw_letter(rng, want_vowel)
        slot.charge = 0

    for idx in sorted(resonated):
        slots[idx].charge = min(MAX_CHARGE, slots[idx].charge + 1)

    return total_pts, overloaded, mult, sorted(resonated), new_streak, surge_bonus


def vent_slots(slots: list[ReactorSlot], indices: list[int], rng: random.Random) -> None:
    """Advance selected jammed slots directly to their previewed next tiles."""
    for idx in indices:
        slot = slots[idx]
        slot.letter = slot.next_letter
        want_vowel = slot.letter not in VOWELS and rng.random() < 0.50
        slot.next_letter = draw_letter(rng, want_vowel)
        slot.charge = 0


def print_rules() -> None:
    print(
        "\n=== HOW TO PLAY LETTER REACTOR ===\n"
        "1. Form any 3-to-8 letter English word from the 8 Reactor Slots (each slot once/turn).\n"
        "2. Used slots cycle to their `->X` next tile and reset Charge to 0.\n"
        "3. NEIGHBOR RESONANCE: Unused slots adjacent to used slots gain +1 Charge (max `###`).\n"
        "4. OVERLOAD MULTIPLIER: Each `#` adds +3 pts. Using >=2 Overcharged (`##.`/`###`, marked `*`)\n"
        "   slots in one word triggers x2 (or x3 for 3+ slots) CHAIN OVERLOAD!\n"
        "5. SURGE STREAK: Consecutive 4+ letter words earn +5/+10/+15... Surge Bonus.\n"
        "6. Commands: `<WORD>` | `swap A B` (2/run) | `vent A [B C]` (1/run) | `hint` | `rules` | `quit`\n"
    )


def run_demo() -> int:
    """Play a deterministic 6-turn showcase game demonstrating swaps, surges, and overloads."""
    print("LETTER REACTOR :: DETERMINISTIC DEMO MODE (seed=202612)")
    rng = random.Random(202612)
    slots = build_initial_slots(rng)
    score = 0
    swaps_left = MAX_SWAPS
    vents_left = MAX_VENTS
    surge_streak = 0
    history: list[TurnRecord] = []

    print_rules()

    for turn in range(1, MAX_TURNS + 1):
        print(render_board(slots, turn, score, swaps_left, vents_left, surge_streak))

        # Turn 4 showcase: use a mag-swap to bring the two highest-charge slots together or clear a dead edge.
        if turn == 4 and swaps_left > 0:
            slots[0], slots[7] = slots[7], slots[0]
            swaps_left -= 1
            print(">> DEMO ACTION: swap 1 8  (repositioning maxed ### slot into the center flow)")
            print(render_board(slots, turn, score, swaps_left, vents_left, surge_streak))

        candidates = best_hints(slots, top_n=8)
        if not candidates:
            print(">> No valid words on reactor! Emergency venting...")
            break

        # Prefer a Chain Overload word if available, otherwise pick a 4+ letter word to build Surge.
        overload_picks = [c for c in candidates if c[3] > 1]
        if overload_picks:
            _, chosen_word, _, _ = overload_picks[0]
        else:
            surge_picks = [c for c in candidates if len(c[1]) >= 4]
            _, chosen_word, _, _ = (surge_picks[0] if surge_picks else candidates[0])

        indices = find_slot_assignment(chosen_word, slots)
        assert indices is not None
        pts, overloaded, mult, resonated, surge_streak, surge_bonus = apply_word_play(
            chosen_word, indices, slots, rng, surge_streak
        )
        score += pts
        history.append(TurnRecord(turn, chosen_word, pts, overloaded, mult, surge_bonus))
        res_label = ",".join(str(i + 1) for i in resonated) or "none"
        notes: list[str] = []
        if mult > 1:
            notes.append(f"CHAIN OVERLOAD x{mult}!")
        if surge_bonus > 0:
            notes.append(f"SURGE +{surge_bonus}")
        note_str = f" | {' & '.join(notes)}" if notes else ""
        print(f">> PLAYED: {chosen_word} (+{pts} pts{note_str}) | Resonated: [{res_label}]\n")

    print_summary(score, history)
    return 0


def print_summary(score: int, history: list[TurnRecord]) -> None:
    """Print post-game tactical breakdown, peak stats, and final reactor rank."""
    if score >= 210:
        verdict = "CRITICAL GENIUS!!"
    elif score >= TARGET_SCORE:
        verdict = "REACTOR MASTER!"
    elif score >= 110:
        verdict = "REACTOR ENGINEER"
    else:
        verdict = "CORE STABILIZED"

    overload_count = sum(1 for rec in history if rec.multiplier > 1)
    best_turn = max(history, key=lambda r: r.points, default=None)
    total_letters = sum(len(rec.word) for rec in history)

    print("=" * 68)
    print(f"FINAL OUTPUT: {score} pts  |  TARGET: {TARGET_SCORE} pts  |  RANK: {verdict}")
    print("-" * 68)
    for rec in history:
        tags: list[str] = []
        if rec.multiplier > 1:
            tags.append(f"x{rec.multiplier} OVERLOAD")
        if rec.surge_bonus > 0:
            tags.append(f"+{rec.surge_bonus} SURGE")
        tag_str = f" [{' | '.join(tags)}]" if tags else ""
        print(f"  Turn {rec.turn}: {rec.word:<8s} -> +{rec.points:3d} pts{tag_str}")
    print("-" * 68)
    best_label = f"{best_turn.word} (+{best_turn.points} pts, Turn {best_turn.turn})" if best_turn else "N/A"
    print(
        f"STATS: {len(history)} turns | {total_letters} tiles fired | "
        f"{overload_count} Chain Overloads | Best: {best_label}"
    )
    print("=" * 68)


def run_interactive(seed: int | None) -> int:
    rng = random.Random(seed)
    slots = build_initial_slots(rng)
    score = 0
    swaps_left = MAX_SWAPS
    vents_left = MAX_VENTS
    surge_streak = 0
    history: list[TurnRecord] = []

    print(f"LETTER REACTOR :: 6-TURN CHALLENGE (seed={seed if seed is not None else 'random'})")
    print_rules()

    turn = 1
    while turn <= MAX_TURNS:
        print(render_board(slots, turn, score, swaps_left, vents_left, surge_streak))
        try:
            raw = input(f"Turn {turn} > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nShutting down reactor...")
            break

        if not raw:
            continue

        normalized = raw.replace(",", " ")
        parts = normalized.lower().split()
        cmd = parts[0]

        if cmd in ("quit", "exit", "q"):
            break
        if cmd in ("help", "rules", "?"):
            print_rules()
            continue
        if cmd == "hint":
            hints = best_hints(slots, top_n=5)
            if not hints:
                print("No dictionary words available! Try `swap A B` or `vent A [B C]`.")
            else:
                print("Top Tactical Plays:")
                for pts, w, _ov, mult in hints:
                    m_txt = f" [x{mult} OVERLOAD!]" if mult > 1 else ""
                    s_txt = f" (+{surge_streak * SURGE_BONUS_STEP} surge)" if len(w) >= 4 and surge_streak > 0 else ""
                    print(f"  - {w:<8s} : {pts:3d} pts{m_txt}{s_txt}")
            continue
        if cmd == "swap":
            if swaps_left <= 0:
                print("No Mag-Swaps remaining this run!")
                continue
            if len(parts) != 3 or not (parts[1].isdigit() and parts[2].isdigit()):
                print("Usage: swap <slotA> <slotB> (e.g. `swap 2 5`)")
                continue
            a, b = int(parts[1]) - 1, int(parts[2]) - 1
            if not (0 <= a < 8 and 0 <= b < 8) or a == b:
                print("Slots must be two distinct numbers between 1 and 8.")
                continue
            slots[a], slots[b] = slots[b], slots[a]
            swaps_left -= 1
            print(f"Swapped slot {a + 1} and slot {b + 1}! ({swaps_left} swaps left)")
            continue
        if cmd == "vent":
            if vents_left <= 0:
                print("No Emergency Vents remaining this run!")
                continue
            if not (2 <= len(parts) <= 4) or not all(p.isdigit() for p in parts[1:]):
                print("Usage: vent <slot1> [slot2] [slot3] (1-3 distinct slots from 1-8)")
                continue
            targets = [int(p) - 1 for p in parts[1:]]
            if len(set(targets)) != len(targets) or any(not (0 <= t < 8) for t in targets):
                print("Vent targets must be 1 to 3 distinct slot numbers between 1 and 8.")
                continue
            vent_slots(slots, targets, rng)
            vents_left -= 1
            label = ",".join(str(t + 1) for t in targets)
            print(f"Vented slots [{label}] to their next tiles! ({vents_left} vents left)")
            continue

        word = raw.upper()
        if not word.isalpha() or not (3 <= len(word) <= 8):
            print("Enter a 3-to-8 letter word, or a command (`hint`, `swap A B`, `vent A`, `rules`, `quit`).")
            continue
        if word not in DICTIONARY:
            print(f"'{word}' is not in the reactor dictionary.")
            continue

        indices = find_slot_assignment(word, slots)
        if indices is None:
            print(f"Cannot form '{word}' from the currently active reactor letters.")
            continue

        pts, overloaded, mult, resonated, surge_streak, surge_bonus = apply_word_play(
            word, indices, slots, rng, surge_streak
        )
        score += pts
        history.append(TurnRecord(turn, word, pts, overloaded, mult, surge_bonus))
        res_label = ",".join(str(i + 1) for i in resonated) or "none"
        notes: list[str] = []
        if mult > 1:
            notes.append(f"CHAIN OVERLOAD x{mult}!")
        if surge_bonus > 0:
            notes.append(f"SURGE +{surge_bonus}")
        note_str = f" | {' & '.join(notes)}" if notes else ""
        print(f"FORGED {word}! +{pts} pts{note_str} | Resonated slots: [{res_label}]\n")
        turn += 1

    print_summary(score, history)
    return 0


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="main.py",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            "LETTER REACTOR — A 6-turn tactical resonance word game.\n"
            "Build words on an 8-slot reactor where unused neighbors absorb Charge,\n"
            "enabling x2/x3 Chain Overloads and 4+ letter Surge Streaks."
        ),
        epilog=(
            "Examples:\n"
            "  python3 main.py            Play an interactive 6-turn match\n"
            "  python3 main.py --seed 42  Play with a reproducible board seed\n"
            "  python3 main.py --demo     Run a deterministic 6-turn showcase match\n"
        ),
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a deterministic 6-turn automated showcase game.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional integer seed for reproducible interactive boards.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main() -> int:
    args = parse_args()
    if args.demo:
        return run_demo()
    return run_interactive(args.seed)


if __name__ == "__main__":
    sys.exit(main())
