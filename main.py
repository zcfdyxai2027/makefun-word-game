"""WORD ANVIL — A tactical 6-turn terminal word-forging game.

Every letter you play is hammered on the anvil and mutates in place instead of
being discarded:
  - Consonants advance to the next consonant (B -> C -> D -> F ... -> Z -> B)
  - Vowels cycle forward (A -> E -> I -> O -> U -> A)
  - Reusing a heated slot builds Heat: (cold) -> * -> ** -> TEMPER BURST (+15)!
  - Unused slots cool down by 1 heat each turn.

Run interactively:  python3 main.py
Run deterministic:  python3 main.py --demo
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import random
import sys
from typing import List, Sequence, Tuple

TOTAL_TURNS = 6
TRAY_SIZE = 8
TARGET_SCORE = 120
TEMPER_BURST_BONUS = 15

VOWELS = "AEIOU"
CONSONANTS = "BCDFGHJKLMNPQRSTVWXYZ"

NEXT_CHAR: dict[str, str] = {
    **{VOWELS[i]: VOWELS[(i + 1) % len(VOWELS)] for i in range(len(VOWELS))},
    **{CONSONANTS[i]: CONSONANTS[(i + 1) % len(CONSONANTS)] for i in range(len(CONSONANTS))},
}

LETTER_VALUE: dict[str, int] = {
    **{c: 2 for c in "AEIOU"},
    **{c: 3 for c in "DGLNRST"},
    **{c: 4 for c in "BCFHMPVWY"},
    **{c: 6 for c in "JKQXZ"},
}

LENGTH_BONUS: dict[int, int] = {
    3: 0,
    4: 5,
    5: 12,
    6: 24,
    7: 38,
    8: 55,
}

# Self-contained offline dictionary of common English words (3-7 letters)
WORDS_DATA = (
    # 3-letter words
    "ace act add age ago aid aim air ale all and ant ape arc are ark arm art ash ask ate awe "
    "bad bag ban bar bat bay bed bee beg bet bid big bin bit boa bob bog bow box boy bud bug bun bus but buy "
    "cab cam can cap car cat cob cod cog cop cot cow cry cub cud cue cup cur cut "
    "dab dad dam day den dew dig dim din dip doc doe dog don dot dry dub due dug duo dye "
    "ear eat ebb eel egg ego elf elk elm end era eve eye "
    "fad fan far fat fed fee fen few fib fig fin fir fit fix flu fly foe fog for fox fry fun fur "
    "gab gal gam gap gas gel gem get gig gin gob god got gum gun gut guy gym "
    "had hag ham has hat hay hem hen her hew hex hid him hip his hit hob hod hoe hog hop hot how hub hue hug hum hut "
    "ice icy ilk ill imp ink inn ion ire irk ivy "
    "jab jag jam jar jaw jay jet jib jig job jog jot joy jug jut "
    "keg ken key kid kin kit "
    "lab lad lag lap law lay lea led leg let lid lie lip lit lob log lop lot low lug "
    "mad man map mar mat maw max may men met mew mid mix mob mod mom mop mow mud mug mum "
    "nab nag nap net new nib nil nip nit nod nor not now nub nun nut "
    "oak oar oat odd ode off oft ohm oil old one opt orb ore our out ova owe owl own "
    "pad pal pan par pat paw pay pea peg pen pep per pet pew pie pig pin pit ply pod pop pot pow pro pry pub pug pun pup put "
    "rag ram ran rap rat raw ray red ref rib rid rig rim rip rob rod roe rot row rub rue rug rum run rut rye "
    "sad sag sap sat saw sax say sea set sew shy sin sip sir sit six ski sky sly sob sod son sop sot sow soy spa spy sty sub sue sum sun sup "
    "tab tad tag tan tap tar tat tax tea ten the thy tic tie tin tip toe ton too top tot tow toy try tub tug tun two "
    "urn use van vat vet vex via vie vow "
    "wad wag wan war was wax way web wed wee wet who why wig win wit woe wok won woo wow wry "
    "yak yam yap yaw yea yen yes yet yew yin you zap zed zen zip zit zoo "
    # 4-letter words
    "able ache acid acre aged aide akin also alto amid anew apex arch area aria army arts atom aunt aura auto avid away "
    "back bail bait bake bald bale ball balm band bane bang bank bare bark barn base bash bask bass bath bead beak beam bean bear beat beck beef been beer beet bell belt bend bent berg best beta bias bide bike bile bill bind bird bite bled blew blob bloc blot blow blue blur boar boat bode body boil bold bolt bomb bond bone book boom boon boot bore born boss both bout bowl brad brag bran brat brew brim brow buck buff bulb bulk bull bump bunk buoy burn burp bury bush busy buzz "
    "cafe cage cake calf call calm came camp cane cape card care carp cart case cash cask cast cave cell cent chap char chat chef chew chic chin chip chop chow cite city clad clam clan clap claw clay clef clip clod clog clot club clue coal coat coax cock code coil coin coke cold cole colt comb come cone cook cool coop cope copy cord core cork corn cost cosy coup cove cowl crab crag cram crew crib crop crow crux cube cuff cult curb curd cure curl cusp cute "
    "daft dale dame damp dare dark darn dart dash data date dawn days dead deaf deal dean dear debt deck deed deem deep deer deft defy deli dell demo dent deny desk dial dice diet dime dine ding dint dire dirt disc dish disk dive dock dole doll dome done doom door dope dose dote dour dove down doze drab drag dram draw drew drip drop drug drum dual duck duct dude duel duet duke dull duly dumb dump dune dung dunk dusk dust duty "
    "each earl earn ease east easy echo eddy edge edit else emir emit envy epic ergo etch euro even ever evil exam exec exit expo "
    "face fact fade fail fain fair fake fall fame fang fare farm fast fate fawn faze fear feat feed feel feet fell felt fend fern fest feud fiat fief fife file fill film find fine fire firm fish fist five fizz flag flak flap flat flaw flax flay flea fled flee flew flex flip flit flog flop flow flue flux foal foam foil fold folk fond font food fool foot ford fore fork form fort foul four fowl fray free fret frog from fuel full fume fund funk furl fury fuse fuss fuzz "
    "gait gala gale gall game gang gape garb gash gasp gate gave gawk gaze gear geek geld gene gent germ gift gild gill gilt girl gist give glad glee glen glib glob gloom glow glue glum glut gnat gnaw goad goal goat gold golf gone gong good goof gore gosh gout grab grad gram gray grew grey grid grim grin grip grit grow grub gulf gull gulp guru gush gust gyro "
    "hack hail hair hale half hall halo halt hand hang hard hare hark harm harp hart hash hasp hate haul have hawk haze hazy head heal heap hear heat heed heel heft heir held hell helm help hemp herb herd here hero hide high hike hill hilt hind hint hire hiss hive hoax hock hold hole holy home hone hood hoof hook hoop hoot hope horn hose host hour howl huck huff huge hulk hull hump hung hunk hunt hurl hurt hush husk hymn hype "
    "ibex ibis iced icon idea idle idol imam inch info into iris iron isle itch item "
    "jack jade jail jamb jape jaws jazz jean jeep jeer jell jerk jest jibe jilt jinx jive jock join joke jolt judo jump june junk jury just jute "
    "kale keen keep kelp kept kerb kern kick kids kill kiln kilo kilt kind king kink kiss kite knee knew knit knob knot know koan "
    "lace lack lacy lade lady lair lake lamb lame lamp land lane lank lard lark lash lass last late lath laud lava lave lawn lazy lead leaf leak lean leap left lend lens lent less lest levy liar lice lick lied lien lieu life lift like lilt lily limb lime limp line ling link lint lion lips lisp list live load loaf loam loan lobe lock lode loft logo loin lone long look loom loop loot lope lord lore lose loss lost lots loud lout love luau lube luck lull lump lung lure lurk lush lust lute lynx lyre "
    "mace made mage magi maid mail maim main make male mall malt mama mane many mare mark marl mars mart mash mask mass mast mate math maul mayo maze mead meal mean meat meek meet meld melt memo mend menu mere mesa mesh mess meta mete mica mice midi mien mild mile milk mill mime mind mine mini mink mint mire mirk miss mist mite mitt moan moat mock mode mold mole moll molt monk mono mood moon moor moot mope more morn moss most mote moth move mown much muck muff mule mull muse mush musk must mute mutt myth "
    "nail name nape narc nave navy near neat neck need neon nerd nest news newt next nibs nice nick nigh nine node noir none nook noon norm nose nosy note noun nova nude nuke null numb "
    "oath obey odds odor ogle ogre oily okay okra omen omit once ones onto onus ooze opal open oral orca oryx oust oval oven over "
    "pace pack pact page paid pail pain pair pale pall palm pane pang pant papa pare park part pass past pate path pave pawl pawn peak peal pear peat peck peek peel peep peer pelt pend pent peon perk perm pert peso pest pica pick pied pier pike pile pill pine ping pink pint pipe pita pith pity pixy plan play plea pled plod plop plot plow ploy plug plum plus pock poem poet poke poky pole poll polo pomp pond pone pony pool poor pope pore pork port pose posh post posy pour pout pram pray prep prey prod prom prop prow puck puff puke pull pulp puma pump punk punt puny pupa pure purl purr push putt pyre "
    "quad quay quid quip quit quiz "
    "race rack racy raft raga rage raid rail rain rake ramp rang rank rant rapt rare rash rasp rate rave raze read real ream reap rear redo reed reef reek reel rein rely rend rent repo rest rice rich rick ride rife riff rift rile rill rime rind ring rink riot ripe rise risk rite road roam roan roar robe rock rode role roll romp rood roof rook room root rope rosy rote rout rove rude rued ruff ruin rule rump rune rung runt ruse rush rusk rust ruth "
    "sack safe saga sage sago said sail sake sale salt same sand sane sang sank sari sash sate save sawn scab scad scam scan scar scat scot scow scud scum seal seam sear seat sect seed seek seem seen seep seer self sell semi send sent sept serf sham shed shim shin ship shod shoe shoo shop shot show shun shut sick side sift sigh sign silk sill silo silt sine sing sink sire site size skew skid skim skin skip skit slab slag slam slap slat slaw slay sled slew slid slim slip slit slob sloe slog slop slot slow slub slue slug slum slur smog snap snag snip snit snob snot snow snub snug soak soap soar sobs sock soda sofa soft soil sold sole solo some song soon soot sore sort soul soup sour sown spam span spar spat spay spec sped spew spin spit spot spry spud spun spur stab stag star stat stay stem step stew stir stop stow stub stud stun stye such suck suds suet suit sulk sump sung sunk sure surf swab swag swam swan swap swat sway swig swim swob swum sync "
    "tabs tack tact tail take talc tale talk tall tame tamp tang tank tape tare tarn taro tarp tart task taut taxi teak teal team tear tech teem teen tell temp tend tent term tern test text than that thaw thee them then they thin this thou thud thug thus tick tide tidy tied tier tiff tile till tilt time tine ting tint tiny tire toad tody toga toil told toll tomb tome tone tong took tool toot tope tore torn tort toss tote tour tout town tram trap tray tree trek trim trio trip trod trot trow troy true tsar tuba tube tuck tuft tuna tune turf turn tush tusk tutu twig twin twit type typo "
    "ugly ulna undo unit unto upon urea urge uric user "
    "vail vain vale vamp vane vary vase vast veal veer veil vein vend vent verb very vest veto vial vice vide view vile vine visa vise void volt vote vowe "
    "wade wadi waft wage wail wain wait wake wale walk wall wand wane want ward ware warm warn warp wart wary wash wasp watt wave wavy waxy weak weal wean wear weed week ween weep weir weld well welt wend went wept were west what whee when whet whey whim whip whir whit whiz whom wick wide wife wild wile will wilt wily wimp wind wine wing wink wipe wire wiry wise wish wisp with woad woke wold wolf womb wont wood woof wool word wore work worm worn wort wove wrap wren writ "
    "yack yams yank yard yarn yawl yawn year yell yelp yeti yoga yogi yoke yolk yore your yowl yule "
    "zany zeal zero zest zinc zing zone zoom "
    # 5-letter & 6-letter thematic and high-value words
    "amber anvil armor arrow ashes forge flame flare flash flint steel spark smelt smith sword "
    "blade blaze blast bloom board boast brace braid brain brake brand brass brave bread break "
    "brick bride brief bring brisk broad broke brook broom brown brush build built bunch burst "
    "cabin cable camel candy canoe cargo carve catch cause cedar chain chair chalk champ chant "
    "charm chart chase cheap cheat check cheek cheer chess chest chick chief child chili chill "
    "chime china chirp chord chore chose cider cigar cinch circa civic civil claim clamp clang "
    "clank clash clasp class clean clear cleft clerk click cliff climb cling clink cloak clock "
    "clone close cloth cloud clout clove clown clubs clump clung coach coast cobra cocoa comet "
    "comic coral couch cough could count court cover covet crack craft cramp crane crank crash "
    "crate crave crawl craze crazy creak cream creed creek creep crest crick cried crime crimp "
    "crisp croak crock crone crook croon crops cross crowd crown crude cruel cruet crumb crush "
    "crust crypt cubic cumin cupid curio curly curry curse curve curvy cycle "
    "daily dairy daisy dance dandy datum dealt death debit debug debut decal decay decor decoy "
    "decry defer deity delay delta delve demon denim dense depot depth derby deter detox deuce "
    "devil diary dicey digit diner dingo dingy diode dirge dirty disco ditch ditto ditty diver "
    "dizzy dodge dodgy dogma doing dolly donor donut dopey doubt dough dowdy dowel dower downs "
    "dozen draft drain drake drama drank drape drawl drawn dread dream dress dried drier drift "
    "drill drink drive droit droll drone drool droop dross drove drown druid drunk dryer dryly "
    "eager eagle early earth easel eaten eater ebony edict edify eerie egret eight eject elate "
    "elbow elder elect elegy elfin elide elite elope elude elves email embed ember emcee empty "
    "enact endow enema enemy enjoy ennui ensue enter entry envoy epoch epoxy equal equip erase "
    "erect erode error erupt essay ester ether ethic ethos evade event every evict evoke exact "
    "exalt excel exert exile exist expel extol extra exult "
    "fable facet faint fairy faith false fancy fanny farce fatal fatty fault fauna favor feast "
    "fecal feign fella felon femme femur fence feral ferry fetal fetch fetid fetus fever fewer "
    "fiber fibre ficus field fiend fiery fifth fifty fight filer filet filly filmy filth final "
    "finch finer first fishy fixer fizzy fjord flack flail flair flake flaky flank flavor fleet "
    "flesh flick flier fling float flock flood floor flora floss flour flout flown fluff fluid "
    "fluke flume flung flunk flush flute flyer foamy focal focus foggy foist folio folly foray "
    "force foyer frail frame frank fraud freak freed freer fresh friar fried frill frisk fritz "
    "frock frond front frost froth frown froze fruit fudge fugue fully fungi funky funny furor "
    "furry fussy fuzzy "
    "gaffe gaily gamer gamma gamut gassy gaudy gauge gaunt gauze gavel gawky gayer gayly gazer "
    "gecko geeky geese genie genre ghost ghoul giant giddy gipsy girly girth given giver glade "
    "gland glare glass glaze gleam glean glide glint gloat globe gloom glory gloss glove glyph "
    "gnash gnome godly going golem golly gonad goner goody gooey goofy goose gorge gouge gourd "
    "grace grade graft grail grain grand grant grape graph grasp grass grate grave gravy graze "
    "great greed green greet grief grill grime grimy grind gripe groan groin groom grope gross "
    "group grout grove growl grown gruel gruff grunt guard guava guess guest guide guild guile "
    "guilt guise gulch gully gumbo gummy guppy gusto gusty gypsy "
    "habit hairy halve handy happy hardy harem harpy harry harsh haste hasty hatch hater haunt "
    "haute haven havoc hazel heady heard heart heath heave heavy hedge hefty heist helix hello "
    "hence heron hilly hinge hippo hippy hitch hoard hobby hoist holly homer honey honor horde "
    "horny horse hotel hotly hound house hovel hover howdy human humid humor humph humus hunch "
    "hunky hurry husky hussy hutch hydro hyena hymen hyper "
    "icily icing ideal idiom idiot idler idyll igloo iliad image imbue impel imply inane inbox "
    "incur index inept inert infer ingot inlay inlet inner input inter intro ionic irate irony "
    "islet issue itchy ivory "
    "jaunt jazzy jelly jerky jetty jewel jiffy joint joist joker jolly joust judge juice juicy "
    "jumbo jumpy junta junto juror "
    "kappa karma kayak kebab khaki kinky kiosk kitty knack knave knead kneed kneel knelt knife "
    "knock knoll known koala krill "
    "label labor laden ladle lager lance lanky lapel lapse large larva lasso latch later lathe "
    "latte laugh layer leach leafy leaky leant leapt learn lease leash least leave ledge leech "
    "leery lefty legal leggy lemon lemur leper level lever libel liege light liken lilac limbo "
    "limit linen liner lingo lipid lithe liver livid llama loamy loath lobby local locus lodge "
    "lofty logic login loopy loose lorry loser louse lousy lover lower lowly loyal lucid lucky "
    "lumen lumpy lunar lunch lunge lupus lurch lurid lusty lying lymph lynch lyric "
    "macaw macho macro madam madly mafia magic magma maize major maker mambo mamma mammy manga "
    "mange mango mangy mania manic manly manor maple march marry marsh mason masse match matey "
    "mauve maxim maybe mayor mealy meant meaty mecca medal media medic melee melon mercy merge "
    "merit merry metal meter metro micro midge midst might milky mimic mince miner minim minor "
    "minty minus mirth miser missy mocha modal model modem mogul moist molar moldy money month "
    "moody moose moral moron morph mossy motel motif motor motto moult mound mount mourn mouse "
    "mouth mover movie mower mucky mucus muddy mulch mummy munch mural murky mushy music musky "
    "musty myrrh "
    "nadir naive nanny nasal nasty natal naval navel needy neigh nerdy nerve never newer newly "
    "nicer niche niece night ninja ninny ninth noble nobly noise noisy nomad noose north nosey "
    "notch novel nudge nurse nutty nylon nymph "
    "oaken obese occur ocean octal octet odder oddly offal offer often olden older olive ombre "
    "omega onion onset opera opine opium optic orbit order organ other otter ought ounce outdo "
    "outer outgo ovary ovate overt ovine ovoid owing owner oxide ozone "
    "paddy pagan paint paler palsy panel panic pansy papal paper parer parka parry parse party "
    "pasta paste pasty patch patio patsy patty pause payee payer peace peach pearl pecan pedal "
    "penal pence penne penny perch peril perky pesky pesto petal petty phase phone phony photo "
    "piano picky piece piety piggy pilot pinch piney pinky pinto piper pique pitch pithy pivot "
    "pixel pixie pizza place plaid plain plait plane plank plant plate plaza plead pleat plied "
    "plier pluck plumb plume plump plunk plush poesy point poise poker polar polka polyp pooch "
    "poppy porch poser posit posse pouch pound pouty power prank prawn preen press price prick "
    "pride pried prime primo print prior prism privy prize probe prone prong proof prose proud "
    "prove prowl proxy prude prune psalm pubic pudgy puffy pulpy pulse punch pupal pupil puppy "
    "puree purer purge purse pushy putty pygmy "
    "quack quail quake qualm quark quart quash quasi queen queer quell query quest queue quick "
    "quiet quill quilt quirk quite quota quote quoth "
    "rabbi rabid racer radar radii radio rainy raise rajah rally ralph ramen ranch randy range "
    "rapid rarer raspy ratio ratty raven rayon razor reach react ready realm rearm rebar rebel "
    "rebus rebut recap recur recut reedy refer refit regal rehab reign relax relay relic remit "
    "renal renew repay repel reply rerun reset resin retch retro retry reuse revel revue rhino "
    "rhyme rider ridge rifle right rigid rigor rinse ripen riper risen riser risky rival river "
    "rivet roach roast robin robot rocky rodeo roger rogue roomy roost rotor rouge rough round "
    "rouse route rover rowdy rower royal ruddy ruder rugby ruler rumba rumor rupee rural rusty "
    "sadly safer saint salad sally salon salsa salty salve salvo sandy saner sappy sassy satin "
    "satyr sauce saucy sauna saute savor savoy savvy scald scale scalp scaly scamp scant scare "
    "scarf scary scene scent scion scoff scold scone scoop scope score scorn scour scout scowl "
    "scram scrap scree screw scrub scrum scuba sedan seedy segue seize semen sense sepia serif "
    "serum serve setup seven sever sewer shack shade shady shaft shake shaky shale shall shalt "
    "shame shank shape shard share shark sharp shave shawl shear sheen sheep sheer sheet sheik "
    "shelf shell shied shift shine shiny shire shirk shirt shoal shock shone shook shoot shore "
    "shorn short shout shove shown showy shrew shrub shrug shuck shunt shush shyly siege sieve "
    "sight sigma silky silly since sinew singe siren sissy sixth sixty skate skier skiff skill "
    "skimp skirt skulk skull skunk slack slain slang slant slash slate slave sleek sleep sleet "
    "slept slice slick slide slime slimy sling slink sloop slope slosh sloth slump slung slunk "
    "slurp slush slyly smack small smart smash smear smell smelt smile smirk smite smith smock "
    "smoke smoky smote snack snail snake snaky snare snarl sneak sneer snide sniff snipe snoop "
    "snore snort snout snowy snuck snuff soapy sober soggy solar solid solve sonar sonic sooth "
    "sooty sorry sound south sower space spade spank spare spark spasm spawn speak spear speck "
    "speed spell spelt spend spent sperm spice spicy spied spiel spike spiky spill spilt spine "
    "spiny spire spite splat split spoil spoke spoof spook spool spoon spore sport spout spray "
    "spree sprig spunk spurn spurt squad squat squib stack staff stage staid stain stair stake "
    "stale stalk stall stamp stand stank stare stark start stash state stave stead steak steal "
    "steam steed steel steep steer stein stern stick stiff still stilt sting stink stint stock "
    "stoic stoke stole stomp stone stony stood stool stoop store stork storm story stout stove "
    "strap straw stray strip strut stuck study stuff stump stung stunk stunt style suave sugar "
    "suing suite sulky sully sumac sunny super surer surge surly sushi swami swamp swarm swash "
    "swath swear sweat sweep sweet swell swept swift swill swine swing swirl swish swoon swoop "
    "sword swore sworn swung synod syrup "
    "tabby table taboo tacit tacky taffy taint taken taker tally talon tamer tango tangy taper "
    "tapir tardy tarot taste tasty tatty taunt tawny teach teary tease teddy teeth tempo tenet "
    "tenor tense tenth tepee tepid terra terse testy thank theft their theme there these theta "
    "thick thief thigh thing think third thong thorn those three threw throb throw thrum thumb "
    "thump thyme tiara tibia tidal tiger tight tilde timer timid tipsy titan tithe title toast "
    "today toddy token tonal tonga tonic tooth topaz topic torch torso torus total totem touch "
    "tough towel tower toxic toxin trace track tract trade trail train trait tramp trash trawl "
    "tread treat trend triad trial tribe trice trick tried tripe trite troll troop trope trout "
    "trove truce truck truer truly trump trunk truss trust truth tryst tubal tuber tulip tulle "
    "tumor tunic turbo tutor twang tweak tweed tweet twice twine twirl twist twixt tying "
    "udder ulcer ultra umbra uncle uncut under undid undue unfed unfit unify union unite unity "
    "unlit unmet unset untie until unwed unzip upper upset urban urine usage usher using usual "
    "usurp utile utter "
    "vague valet valid valor value valve vapid vapor vault vaunt vegan venom venue verge verse "
    "verso verve vicar video vigil vigor villa vinyl viola viper viral virus visit visor vista "
    "vital vivid vixen vocal vodka vogue voice voila vomit voter vouch vowel vying "
    "wacky wafer wager wagon waist waive waltz warty waste watch water waver waxen weary weave "
    "wedge weedy weigh weird welch welsh wench whack whale wharf wheat wheel whelp where which "
    "whiff while whine whiny whirl whisk white whole whoop whose widen wider widow width wield "
    "wight willy wimpy wince winch windy wiser wispy witch witty woken woman women woody wooer "
    "wooly woozy wordy world worry worse worst worth would wound woven wrack wrath wreak wreck "
    "wrest wring wrist write wrong wrote wrung wryly "
    "yacht yearn yeast yield young youth zebra zesty zonal "
    # 6-letter bonus words
    "forged hammer temper embers molten cinder sparks bronze silver ironed anvilx "
    "beacon bridge bright castle cavern chalice cipher clover cobalt copper crater dagger dragon "
    "falcon forest galaxy garden garnet glacier goblin hammer harbor hearth helmet horizon island "
    "jungle knight lantern laurel legend magnet marble market meadow meteor mirror mortar nectar "
    "nebula nickel oracle orchid palace pebble pepper phoenix pillar pirate planet pocket polish "
    "portal potion powder prismy quartz quiver rabbit ransom ravenx ribbon riddle rocket rubble "
    "saddle saffron salmon sample scepter scroll shadow shield shimmer shrine signal silver simple "
    "singer sketch skillet sledge sleeve slender sliver socket solder sonnet sorrow source spider "
    "spiral spirit sponge spring sprint sprout square stable statue steady stoker stolon strand "
    "stream street stride strike string stripe stroke strong studio summit sunset supply switch "
    "symbol system tablet tailor talent target tavern temple tender tennis tether theory thirst "
    "throne timber tinder toggle tomato tongue tooler topple torque totems toward towers tracer "
    "tracks trades trails trains traits tramps trance travel treads treats treble tremor trench "
    "trends trials tribes tricks trifle triple tripod trivia trophy trough trowel truant trucks "
    "trunks trusts truths tumble tumult tundra tunnel turban turkey turnip turret turtle tuxedo "
    "twinge twists umpire unbind unborn unboxy uncoil undone unfold unfurl unglue unhook unions "
    "unique unison united unknot unlink unlock unpack unpaid unplug unreal unroll unruly unsafe "
    "unseal unseen unsent untold untrue unused unveil unwind unwise unwrap upbeat update uphold "
    "upkeep upland uplift upload uproar uproot upsets upshot upside uptake uptown upward urchin "
    "urgent usable useful ustion utmost utopia vacate vacuum valley valour valued values valves "
    "vandal vanish vanity vapors varied varies vastly vaults vector velour velvet vendor veneer "
    "venoms vented venues verbal verify vermin versed verses versus vertex vessel vested vetoes "
    "viable vibrant vicars victim victor videos viewed viewer vigils vigors viking villas violet "
    "violin vipers virile virtue visual vitals vivids vixens vocals vodkas vogues voices voiced "
    "voider volley volume volute vomits voters voting vouchy vowels voyage vulcan vulgar wafers "
    "waffle wagers wagons waists waited waiter waived waives wakens walker wallet wallop wallow "
    "walnut walrus wander waning wanted wanton warded warden warder warmer warmth warned warper "
    "warren washer washes wasted waster waters watery wattle waived wavers waving waxier waxing "
    "weaken weaker wealth weapon wearer weasel weaved weaver webber wedded wedged wedges weekly "
    "weevil weighs weight weirdo welder welkin welled welted wended wenzel whacks whaler whales "
    "wharfs wheats wheels whelks whelps whence wherry whetsw whiffs whilst whimsy whined whiner "
    "whines whinny whirls whirrs whisks whisky whists whiten whiter whites whizzy wholed wholly "
    "whoops whoosh whored whorls wicked wicker wicket widely widens widers widows widths wields "
    "wienie wiggled wiggle wigwag wilder wildly willed willow wilily wilted wimple winced winces "
    "window windup winery winged winker winkle winner winnow winter wintry wipers wiping wirier "
    "wirily wiring wisdom wisely wisest wished wisher wishes wispier wisteria witchy withal wither "
    "within wizard wobble wobbly woeful wolfed wolves womans wombat wonder wonted wooded wooden "
    "wooers woofed woofer wooing woolen woolly woozier worded wordie worked worker worlds wormed "
    "worris worsen worser worsts worths worthy woulds wounds wovens wracks wraith wraths wreaks "
    "wreath wrecks wrench wrests wretch wrings wrists writer writes writhe wrongs wroths wryest "
    "yachts yacked yanked yarded yarned yawled yawned yawped yearly yearns yeasts yeasty yelled "
    "yellow yelped yeoman yeomen yessed yields yipped yodels yogins yogurt yokels yoking yonder "
    "youngs youths yowled yuccas yulelo zanies zapped zapper zealot zebras zenith zephyr zeroed "
    "zeroes zested zestyx zigzag zinced zinged zinger zipped zipper zircons zither zodiac zombie "
    "zoning zoomed zygote"
)

DICTIONARY: set[str] = {
    w.upper() for w in WORDS_DATA.split() if w.isalpha() and 3 <= len(w) <= 7 and not w.endswith("x")
}


@dataclass
class Tile:
    letter: str
    heat: int = 0  # 0=cold, 1=*, 2=**, 3 triggers TEMPER BURST (+15) & resets to 0


@dataclass
class TurnResult:
    word: str
    used_indices: List[int]
    base_score: int
    length_bonus: int
    burst_count: int
    burst_bonus: int
    total_gain: int
    mutations: List[Tuple[int, str, str, bool]]  # (slot_1based, old, new, bursted)


class WordAnvilGame:
    def __init__(self, seed: int = 20261203) -> None:
        self.rng = random.Random(seed)
        self.turn = 1
        self.score = 0
        self.total_bursts = 0
        self.history: List[TurnResult] = []
        self.played_words: set[str] = set()
        self.tray: List[Tile] = self._deal_initial_tray()

    def _deal_initial_tray(self) -> List[Tile]:
        vowel_pool = list("AAEEIIOOU")
        cons_pool = list("BCCDDFGGHJKLMNNPPRRSSTTTVWZ")
        v_pick = self.rng.sample(vowel_pool, 3)
        c_pick = self.rng.sample(cons_pool, TRAY_SIZE - 3)
        letters = v_pick + c_pick
        self.rng.shuffle(letters)
        return [Tile(letter=ch, heat=0) for ch in letters]

    def can_form(self, word: str) -> List[int] | None:
        """Return slot indices to play `word`, prioritizing the hottest matching tiles."""
        w = word.strip().upper()
        if len(w) < 3 or w not in DICTIONARY or w in self.played_words:
            return None
        available = list(range(len(self.tray)))
        chosen: List[int] = []
        for ch in w:
            matches = [i for i in available if self.tray[i].letter == ch]
            if not matches:
                return None
            # Prefer highest heat so players naturally trigger Temper Bursts!
            matches.sort(key=lambda i: (-self.tray[i].heat, i))
            pick = matches[0]
            chosen.append(pick)
            available.remove(pick)
        return chosen

    def valid_moves(self) -> List[Tuple[str, List[int], int, int]]:
        """Return list of (word, indices, projected_score, burst_count) sorted best-first."""
        tray_counts = Counter(t.letter for t in self.tray)
        moves: List[Tuple[str, List[int], int, int]] = []
        for w in DICTIONARY:
            if w in self.played_words or len(w) > len(self.tray):
                continue
            wc = Counter(w)
            if all(tray_counts[c] >= n for c, n in wc.items()):
                idxs = self.can_form(w)
                if idxs is not None:
                    base = sum(LETTER_VALUE[self.tray[i].letter] for i in idxs)
                    lbon = LENGTH_BONUS.get(len(w), 55)
                    bursts = sum(1 for i in idxs if self.tray[i].heat + 1 >= 3)
                    heat_val = sum(self.tray[i].heat for i in idxs)
                    total = base + lbon + bursts * TEMPER_BURST_BONUS
                    moves.append((w, idxs, total, bursts * 100 + heat_val))
        moves.sort(key=lambda x: (-x[2], -x[3], -len(x[0]), x[0]))
        return moves

    def play_word(self, word: str) -> TurnResult | str:
        w = word.strip().upper()
        if not w.isalpha() or len(w) < 3:
            return "Word must be at least 3 letters (A-Z)."
        if w in self.played_words:
            return f"'{w}' was already forged this game — pick a new word."
        if w not in DICTIONARY:
            return f"'{w}' is not in the offline forge dictionary (type 'hint' for ideas)."
        idxs = self.can_form(w)
        if idxs is None:
            return f"Cannot form '{w}' from the current 8 anvil slots."

        used_set = set(idxs)
        base_score = sum(LETTER_VALUE[self.tray[i].letter] for i in idxs)
        length_bonus = LENGTH_BONUS.get(len(w), 55)
        burst_count = 0
        mutations: List[Tuple[int, str, str, bool]] = []

        # Forge used slots (heat up + mutate letter) and cool unused slots
        for i, tile in enumerate(self.tray):
            if i in used_set:
                old_ch = tile.letter
                new_ch = NEXT_CHAR[old_ch]
                tile.letter = new_ch
                tile.heat += 1
                bursted = False
                if tile.heat >= 3:
                    bursted = True
                    burst_count += 1
                    tile.heat = 0
                mutations.append((i + 1, old_ch, new_ch, bursted))
            else:
                if tile.heat > 0:
                    tile.heat -= 1

        burst_bonus = burst_count * TEMPER_BURST_BONUS
        total_gain = base_score + length_bonus + burst_bonus
        self.score += total_gain
        self.total_bursts += burst_count
        self.played_words.add(w)
        res = TurnResult(
            word=w,
            used_indices=idxs,
            base_score=base_score,
            length_bonus=length_bonus,
            burst_count=burst_count,
            burst_bonus=burst_bonus,
            total_gain=total_gain,
            mutations=mutations,
        )
        self.history.append(res)
        self.turn += 1
        return res

    def rank_title(self) -> str:
        if self.score >= 200:
            return "LEGENDARY FORGEMASTER"
        if self.score >= 160:
            return "MASTER BLACKSMITH"
        if self.score >= TARGET_SCORE:
            return "JOURNEYMAN SMITH (TARGET CLEARED!)"
        return "APPRENTICE (SHORT OF TARGET)"


def heat_badge(heat: int) -> str:
    if heat == 0:
        return " . "
    if heat == 1:
        return " * "
    return "***" if heat >= 3 else "* *"


def render_banner() -> str:
    return "\n".join([
        "================================================================",
        "   WORD ANVIL  —  6-Turn Tactical Letter-Forging Word Game",
        "================================================================",
        "RULES:",
        "  1. Forge a 3-8 letter English word from the 8 anvil slots.",
        "  2. Used letters are NOT discarded — they MUTATE IN PLACE:",
        "       Vowels cycle: A->E->I->O->U->A | Consonants: B->C->D->F...",
        "  3. Reusing hot slots builds Heat:  .  ->  *  ->  * * -> BURST!",
        "     Hitting Heat 3 triggers TEMPER BURST (+15 bonus, then cools).",
        "  4. Unused slots cool down by 1 heat each turn.",
        f"  5. Beat {TARGET_SCORE} points in {TOTAL_TURNS} turns to master the anvil!",
        "----------------------------------------------------------------",
    ])


def render_tray(game: WordAnvilGame) -> str:
    top = "  +" + "+".join(["-----"] * TRAY_SIZE) + "+"
    idx_row = "  |" + "|".join(f"  {i+1}  " for i in range(TRAY_SIZE)) + "|"
    let_row = "  |" + "|".join(f"  {t.letter}  " for t in game.tray) + "|"
    heat_row = "  |" + "|".join(f" {heat_badge(t.heat)} " for t in game.tray) + "|"
    nxt_row = "  |" + "|".join(f" >{NEXT_CHAR[t.letter]}  " for t in game.tray) + "|"
    lines = [
        f"\nTURN {min(game.turn, TOTAL_TURNS)}/{TOTAL_TURNS}   |   SCORE: {game.score}/{TARGET_SCORE}   |   TEMPER BURSTS: {game.total_bursts}",
        top,
        idx_row + "   (Slot)",
        let_row + "   (Letter)",
        heat_row + "   (Heat: .=0, *=1, * *=2 -> next hit BURSTS!)",
        nxt_row + "   (Next letter after hammering)",
        top,
    ]
    return "\n".join(lines)


def render_turn_result(res: TurnResult) -> str:
    mut_parts = [
        f"#{slot}:{old}->{new}{'[BURST!]' if b else ''}"
        for slot, old, new, b in res.mutations
    ]
    burst_txt = f" + {res.burst_bonus} ({res.burst_count}x TEMPER BURST!)" if res.burst_count else ""
    lines = [
        f"  >> FORGED: {res.word}  (+{res.total_gain} pts = {res.base_score} base + {res.length_bonus} length{burst_txt})",
        "  >> ANVIL MUTATIONS: " + ", ".join(mut_parts),
    ]
    return "\n".join(lines)


def render_summary(game: WordAnvilGame) -> str:
    lines = [
        "\n================================================================",
        f"  FINAL SCORE: {game.score} pts  |  BURSTS: {game.total_bursts}  |  RANK: {game.rank_title()}",
        "================================================================",
        "  FORGE LOG:",
    ]
    for i, r in enumerate(game.history, 1):
        b_tag = f"  [{r.burst_count}x BURST!]" if r.burst_count else ""
        lines.append(f"    Turn {i}: {r.word:<8} -> +{r.total_gain:>3} pts{b_tag}")
    lines.append("================================================================")
    return "\n".join(lines)


def choose_demo_move(game: WordAnvilGame) -> str | None:
    """Tactical deterministic bot: balances immediate score with chaining heat for bursts."""
    moves = game.valid_moves()
    if not moves:
        return None
    turns_left = TOTAL_TURNS - game.turn + 1
    best_word = moves[0][0]
    best_val = -10**9
    for w, idxs, proj_score, _ in moves[:40]:
        # Reward heating already-warm tiles when turns remain so we trigger Temper Bursts!
        warm_keep = sum(1 for i in idxs if game.tray[i].heat == 1)
        hot_burst = sum(1 for i in idxs if game.tray[i].heat == 2)
        future_heat = (warm_keep * 8) if turns_left > 1 else 0
        val = proj_score + hot_burst * 12 + future_heat
        if val > best_val or (val == best_val and w < best_word):
            best_val = val
            best_word = w
    return best_word


def run_demo() -> int:
    game = WordAnvilGame(seed=20261203)
    print(render_banner())
    print("MODE: Deterministic Auto-Demo (--demo, seed=20261203)")
    while game.turn <= TOTAL_TURNS:
        print(render_tray(game))
        move = choose_demo_move(game)
        if not move:
            print("  No valid moves left on the anvil!")
            break
        print(f"  [DEMO PLAYS] > {move}")
        res = game.play_word(move)
        if isinstance(res, TurnResult):
            print(render_turn_result(res))
        else:
            print(f"  Error: {res}")
            break
    print(render_summary(game))
    return 0


def run_interactive() -> int:
    game = WordAnvilGame(seed=20261203)
    print(render_banner())
    print("Commands: type a word to forge | 'hint' for top ideas | 'rules' | 'quit'")
    while game.turn <= TOTAL_TURNS:
        print(render_tray(game))
        if not game.valid_moves():
            print("  No valid words remain on this anvil! Ending early.")
            break
        try:
            raw = input("Forge word > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nLeaving the forge.")
            break
        cmd = raw.lower()
        if cmd in ("quit", "exit", "q"):
            print("Leaving the forge.")
            break
        if cmd in ("rules", "help", "?"):
            print(render_banner())
            continue
        if cmd == "hint":
            top = game.valid_moves()[:5]
            hints = ", ".join(f"{w} (+{pts}pts)" for w, _, pts, _ in top)
            print(f"  Top forged words right now: {hints}")
            continue
        res = game.play_word(raw)
        if isinstance(res, str):
            print(f"  [!] {res}")
        else:
            print(render_turn_result(res))
    print(render_summary(game))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--demo" in args:
        return run_demo()
    return run_interactive()


if __name__ == "__main__":
    raise SystemExit(main())
