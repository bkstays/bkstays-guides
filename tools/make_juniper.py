"""Build content/guides/juniper-ridge.json from the shared Blue Ridge sections (Sky High Lodge)
plus Juniper Ridge's own listing details. Unknowns are highlighted with <mark class="ask"> and
collected in QUESTIONS (written to site-src/juniper_questions.json for the homeowner list)."""
import json, copy, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sky = json.load(open(os.path.join(ROOT, 'content/guides/sky-high-lodge.json')))
S = sky['sections']
QUESTIONS = []   # (section, question)


def ask(section, q, shown=None):
    QUESTIONS.append((section, q))
    return ''   # unknowns are left out of the live guidebook (tracked in the owner questions doc)


def item(title, html, photo=None, hidden=None, video=None):
    it = {'title': title, 'html': html}
    if photo: it['photo'] = photo
    if hidden: it['photoHidden'] = hidden
    if video: it['video'] = video
    return it


def sec(sid, title, icon, items):
    return {'id': sid, 'title': title, 'icon': icon, 'groups': [{'title': '', 'items': items}]}


def p(*xs):
    return ''.join(f'<p>{x.strip()}</p>' for x in xs if x and x.strip())


IMG = lambda k: f'juniper-ridge-{k}.jpg'
sections = {}

# ---------- Your Stay (shared BK Stays content) ----------
sections['add-to-phone'] = copy.deepcopy(S['add-to-phone'])
sections['cancellation-policy'] = copy.deepcopy(S['cancellation-policy'])   # already Fannin County
sections['contact-us'] = copy.deepcopy(S['contact-us'])

w = copy.deepcopy(S['welcome'])
w['groups'][0]['items'][0]['title'] = 'Welcome to Juniper Ridge!'
w['groups'][0]['items'][0]['html'] = w['groups'][0]['items'][0]['html'].replace('Welcome to the Sky High Lodge!', 'Welcome to Juniper Ridge!')
w['groups'][0]['items'][0]['photo'] = IMG('welcome')
sections['welcome'] = w

ci = copy.deepcopy(S['check-in-arrival'])
early = ci['groups'][0]['items'][2:]          # 4:00 PM Check-in + Half Day Stay option
ci['groups'][0]['items'] = [
    item('Driving Directions', p(
        '<strong>Address</strong>: 81 Whisper Creek Lane, Blue Ridge, GA 30513',
        'Juniper Ridge is in <strong>River Ridge on the Toccoa</strong>, a private gated community about 4 miles from downtown Blue Ridge. '
        'Some map apps send guests to the wrong neighborhood. Use the full address above, and if you end up anywhere other than the River Ridge gate, call or text us at <a href="tel:+17752578297">775-257-8297</a>.',
        ask('Directions', 'Turn-by-turn directions from downtown Blue Ridge (or GA-515) to the River Ridge gate, then from the gate to 81 Whisper Creek Lane, including any landmarks or wrong turns map apps make.',
            'turn-by-turn directions from Blue Ridge to the gate and from the gate to the house'),
        'Roads inside the community are gravel. Please drive slowly.'), IMG('gate')),
    item('Gate Code', p(
        'River Ridge is a gated community. Your gate code is:',
        '<strong>655229</strong>',
        ask('Gate', 'Gate code for River Ridge on the Toccoa, how the keypad works (enter code then #?), and whether it ever changes.', 'gate code + how the keypad works'),
        'Please do not share the gate code outside your group.')),
    item('Access Codes / Instructions', p(
        'Juniper Ridge has self check-in through the <strong>smart lock</strong> on the front door. Your door code is:',
        '<strong>1552</strong>',
        ask('Door', 'Front door smart lock brand/model, whether Hospitable can manage it, and how to lock it from outside (button or keypad).', 'front door lock model + how to lock it'),
        'Please make sure all exterior doors are locked whenever you leave.',
        '* If for some reason the code doesn\'t work please call us at <a href="tel:+17752578297">775-257-8297 (775-BKSTAYS)</a>. '
        + ask('Door', 'Is there a backup lockbox / spare key at the home? Where, and what is the code?', 'backup lockbox or spare key location + code')), IMG('entry')),
    item('Parking + EV Charger', p(
        'The driveway fits up to <strong>4 vehicles</strong>, right at the front entry. Please don\'t park on the street or on community roads.',
        'There is an <strong>EV charger</strong> in the driveway for guest use. '
        + ask('Parking', 'EV charger type (Level 2? Tesla or J1772 plug?), where it is, any app/account needed, and is charging free for guests?', 'EV charger type, plug, location + any app needed')), IMG('driveway')),
] + early
sections['check-in-arrival'] = ci

co = copy.deepcopy(S['check-out-departure'])
for it in co['groups'][0]['items']:
    if it['title'] == 'Check-out Process':
        it['html'] = it['html'].replace(
            '<li>Lock-Up - Ensure all 3 doors are locked (front, back, and lower level)</li>',
            '<li>Hot Tub - Put the cover back on and latch it</li><li>Fireplaces + Fire Pits - Make sure all 3 gas fireplaces are off and both fire pits are fully out</li>'
            '<li>Lock-Up - Ensure all exterior doors are locked. '
            + ask('Checkout', 'How many exterior doors are there (front, main deck sliders, lower deck sliders, any others) and which ones lock how?', 'list of exterior doors + how each locks') + '</li>')
        it['html'] = it['html'].replace('place in the black can(s) outside. Please Lock It ',
                                        'place in the outdoor trash can(s). ' + ask('Trash', 'Where are the outdoor trash cans and are they bear-proof/locking?', 'where the trash cans are'))
sections['check-out-departure'] = co

# ---------- Rules ----------
rules = copy.deepcopy(S['rules'])
new = []
for it in rules['groups'][0]['items']:
    t = it['title']
    if t.startswith('Occupancy'):
        it['title'] = 'Occupancy - Max 14 Person(s)'
        it['html'] = it['html'].replace('12 person(s)', '14 person(s)').replace('no more than 12', 'no more than 14')
    elif t.startswith('Pet Policy'):
        it['html'] = it['html'].replace('If you bring an undisclosed pet you are subject to a $500 fine. ',
                                        'An undisclosed pet <strong>will result in the loss of your security deposit</strong>.')
    elif t == 'Security Camera':
        it['html'] = p('There is <strong>one exterior camera</strong> at the front of the home. It records the front entry, the driveway and the front fire pit area. '
                       'There are no cameras inside the home.',
                       'The camera is a safety and security measure only. It is not meant to infringe on your privacy.')
    elif t == 'Septic and Plumbing':
        it['html'] = it['html'] + p(ask('Plumbing', 'Is the home on septic or county sewer?', 'septic or sewer?'))
    elif t == 'Garbage Disposal':
        ask('Kitchen', 'Is there a garbage disposal in the kitchen sink? (If not, we\'ll use our standard "liquids only" rule.)')
        continue
    elif t == 'Trash':
        it['html'] = p('Please bag all trash and break down any cardboard before it goes in the outdoor bins. <strong>No loose trash</strong>, please.',
                       'Bears live in these mountains, so never leave trash or food outside, and keep the bin lids closed.',
                       'Un-bagged trash left anywhere could result in an additional cleaning fee.')
    new.append(it)
new += [
    item('River Lot + Railroad Safety', p(
        'The river lot is across the <strong>Blue Ridge Scenic Railway</strong> tracks. Trains run on a schedule, so please stop, look and listen before crossing, '
        'and keep children close to you near the tracks and the river at all times.',
        'Never walk, sit or play on the tracks or the railroad bridge. The Toccoa is cold and the current can be stronger than it looks, '
        'especially after rain or when TVA is releasing water from the dam. There is no lifeguard, so swim, wade and tube at your own risk.')),
    item('Community Rules (River Ridge)', p(
        'River Ridge on the Toccoa is a private community. Please be respectful of our neighbors, keep noise down outdoors, and drive slowly on the gravel roads.',
        ask('HOA', 'River Ridge HOA rules guests must follow (quiet hours, speed limit, river park hours, golf carts/ATVs, fireworks, fishing rules, anything else).', 'River Ridge HOA rules for guests'))),
    item('Quiet Hours', p('Quiet hours are <strong>10:00 PM to 8:00 AM</strong>. Please keep outdoor noise and music low, especially on the decks, at the fire pits and at the river.')),
]
new.append(item('Parking Rules', p('The driveway fits up to <strong>4 vehicles</strong>. Please park only in the driveway. Parking on the street or on community roads is not permitted, and please never block neighbors, mailboxes or roadways.')))
new.sort(key=lambda x: x['title'].lower())
rules['groups'][0]['items'] = new
sections['rules'] = rules

# ---------- The Home ----------
ask('Wi-Fi', 'Wi-Fi network name(s) and password(s). Is there a separate network for the TVs/devices that guests should not use?')
sections['wifi'] = sec('wifi', 'WiFi / Internet Details', 'wifi', [item('Wi-Fi / Internet Details', p(
    'There is free 1 Gig Wi-Fi throughout the home, with extenders in the great room and the upper primary bedroom. The details are:',
    'Wi-Fi Name: <strong>Juniper Ridge</strong><br>Password: <strong>Teetimeblueridge23</strong>',
    'The service is provided for your enjoyment but you are responsible for safe and appropriate use and complying with all laws. If there is any loss of service please contact us.'))])

sections['accessibility'] = sec('accessibility', 'Accessibility', 'accessibility', [item('Accessible Main Level', p(
    'The main level is wheelchair accessible, with a <strong>step-free entry</strong> from the driveway and accessible parking right at the front door.',
    'Bedroom 4 (main level primary) has an accessible en suite with a <strong>zero-entry roll-in shower</strong>, built-in bench, grab bars, handheld shower and a <strong>roll-under vanity</strong>.',
    'The kitchen, great room, half bath and laundry are all on the main level. The upper and lower levels are reached by stairs.',
    ask('Accessibility', 'Is the main deck reachable step-free from the great room? Door widths? Is there a shower chair? Anything else an accessibility guest should know?', 'step-free to the main deck? shower chair? anything else')), IMG('bath3'))])

sections['bbq-grill'] = sec('bbq-grill', 'BBQ Grill + Propane', 'flame', [
    item('Propane Grill (Main Deck)', p(
        'There is a gas grill on the covered <strong>main deck</strong>, next to the outdoor dining table for 8. '
        'Please turn it off completely when you\'re done, and clean the grates after each use.',
        ask('Grill', 'Grill brand/model, how to light it (igniter or match), and where the propane tank is (on the grill or a spare stored somewhere?). Is it natural gas or a tank?', 'grill model, how to light it, tank or natural gas, spare tank location')), IMG('deckdining')),
])

sections['fireplace-firepit'] = sec('fireplace-firepit', 'Fireplaces + Fire Pits', 'flame-kindling', [
    item('Great Room Gas Fireplace', p(
        'The 25-ft marble gas fireplace in the great room is propane. No wood or matches needed.',
        ask('Fireplaces', 'Great room fireplace: how to turn it on/off (remote, wall switch or app), where the remote lives, and any seasonal months it is available.', 'how to turn it on/off + where the remote is'),
        'Please turn it off before bed and whenever you leave the home.'), IMG('fireplace')),
    item('Deck Gas Fireplaces (Main + Lower Deck)', p(
        'Both covered decks have a stacked stone gas fireplace with a 75" Smart TV.',
        ask('Fireplaces', 'Main deck + lower deck fireplaces: how to turn each on/off, any timer, and should guests turn them off when they go inside?', 'how to turn the deck fireplaces on/off'),
        'Please turn the deck fireplaces off when you go inside or leave the home.'), IMG('deckfireplace')),
    item('Front Fire Pit', p(
        'Out front, the brick fire pit is ringed by 8 Adirondack chairs. Perfect for s\'mores and late nights under the stars.',
        '<strong>Firewood is not provided</strong>, so please bring your own or pick some up in town.',
        'Please follow any burn bans, keep fires small, never leave a fire unattended, and make sure it is fully out before bed and before you leave.'), IMG('firepit')),
    item('River Lot Fire Pit', p(
        'Down at the river lot there is a second, <strong>guests-only fire pit</strong> with seating right on the Toccoa. See the <a href="#/info/river-access">River Access</a> section for how to get there.',
        'Firewood is not provided, so please bring your own down to the river.',
        ask('Fire pits', 'River lot fire pit: is firewood kept there or do guests bring it down? Any community rules about fires at the river?', 'firewood at the river lot + any fire rules there')), IMG('riverlot')),
])

sections['hot-tub'] = sec('hot-tub', 'Hot Tub / Jacuzzi', 'bath', [item('Hot Tub (Lower Deck)', p(
    'The private <strong>7-person hot tub</strong> is on the covered lower deck, right outside the game room sliders. It is open 24/7 all year and is cleaned between stays.',
    'Please be patient with the controls. Pressing too many buttons at once can put the hot tub into sleep mode, and it will not heat. '
    'When you arrive it may need a little time to come up to temperature. We recommend 101°F.',
    ask('Hot tub', 'Hot tub brand/model, how to change the temperature + turn on jets/lights, how the cover comes off (lifter?), and any steps on the deck to get in.', 'hot tub model, controls, lights + how the cover comes off'),
    'Always put the cover back on when you\'re done. No bubbles, soaps or oils, and please do not raise the temperature above 102°F.'), IMG('hottub'))])

sections['indoor-games-fun'] = sec('indoor-games-fun', 'Indoor Games + Fun', 'gamepad-2', [
    item('Game Room Fun!', p(
        'The lower level game room has a <strong>pool table</strong>, a <strong>Ms. Pac-Man/Galaga</strong> arcade, a <strong>Golden Tee</strong> golf arcade, a wet bar with a beverage fridge, '
        'and a leather sofa around a 75" Smart TV. The sliders open right onto the hot tub deck.',
        ask('Game room', 'How to turn the arcades on (power switch location), are they free play, and where are the pool cues/balls/chalk kept?', 'how to turn the arcades on + where the pool cues are'),
        'If anything is missing or broken, please let us know right away so we can order replacements.'), IMG('gameroom')),
    item('Arcades', p('Ms. Pac-Man/Galaga (Class of 1981) and Golden Tee golf. Settle the score from the course across the river without leaving the house!'), IMG('arcade')),
    copy.deepcopy(S['indoor-games-fun']['groups'][0]['items'][0]),
])

sections['kitchen'] = sec('kitchen', 'Kitchen, Supplies + Appliances', 'cooking-pot', [
    copy.deepcopy(S['kitchen']['groups'][0]['items'][0]),
    item('Range + Oven', p(
        'The kitchen has a <strong>6-burner gas range</strong> with a dual fuel oven, a KitchenAid fridge with ice maker and water, a dual-zone wine/beverage fridge, a built-in microwave and a dishwasher.',
        ask('Kitchen', 'Range/oven brand + model (any tricks to the oven controls?), and where the dishwasher pods are kept.', 'range/oven model + any tricks to using it')), IMG('kitchen')),
    item('Coffee Bar', p(
        'The coffee bar has a <strong>Keurig</strong> and a <strong>drip coffee maker</strong>, with a starter supply of coffee, pods, sugar and creamer. Bring basket filters if you\'re a big coffee crew.'), IMG('coffee')),
    item('Babies + Kids', p('A <strong>Pack \'n Play</strong> and a <strong>high chair</strong> are provided. '
                            + ask('Kitchen', 'Where are the Pack \'n Play and high chair stored?', 'where the Pack \'n Play + high chair are stored'))),
])

sections['laundry'] = sec('laundry', 'Laundry', 'washing-machine', [item('Laundry', p(
    'The laundry room is on the <strong>main level</strong>, with a full-size front-load washer and dryer, a starter supply of detergent pods, and an iron and ironing board. '
    'To operate the machines, simply select the program you want, add a detergent pod, close the door, and hit start.'), IMG('laundry'))])

sections['river-access'] = sec('river-access', 'River Access + River Park', 'waves', [
    item('Getting to the River Lot', p(
        'Juniper Ridge comes with access to a <strong>river lot on the Toccoa River</strong>, about a <strong>1/4 mile</strong> from the house, across the Blue Ridge Scenic Railway tracks. You can drive down, or walk it for a little workout.',
        'Down by the water there is a level play area with a swing and a pergola.',
        ask('River', 'Exact directions from the house to the river lot (walk or drive?), where to park at the river, and how to spot which lot is ours (sign/number).', 'directions to the river lot, walk or drive, where to park + how to find our lot'),
        'Please stop, look and listen before crossing the railroad tracks, and keep kids close.'), IMG('riverlot')),
    item('Guests-Only Fire Pit', p(
        'The river lot has a <strong>private fire pit</strong> with 8 chairs, just for Juniper Ridge guests.',
        ask('River', 'What games/chairs are kept at the river lot, and is anything locked up (storage box + code)?', 'what games/chairs are at the river lot + any storage box code'))),
    item('Community Pavilion, Gazebo + Lawn', p(
        'Next to our lot, River Ridge has a covered <strong>picnic pavilion</strong>, an octagon <strong>gazebo with a swing</strong> and an open lawn. '
        'These are shared with the community, so please leave them clean for our neighbors.',
        ask('River', 'River park hours, any reservation needed for the pavilion, and is there a restroom or trash can at the river?', 'river park hours, pavilion rules, restroom/trash at the river?')), IMG('pavilion')),
    item('Fishing, Wading + Tubing', p(
        'The Toccoa is clear and shallow here, great for wading, trout fishing and tubing in summer. A Georgia fishing license is required for anyone 16 and older.',
        'Water levels change when TVA releases water from Blue Ridge Dam. Check the release schedule before you go, and never go in alone.',
        'Tube rentals and shuttles are available from local outfitters. See <strong>Water Activities</strong> in Explore the Area.',
        ask('River', 'Do you provide any tubes, life jackets, fishing gear or river shoes? Where do tubers usually put in/take out near the lot?', 'any tubes, life jackets or fishing gear provided? best put-in/take-out')), IMG('river')),
    item('Blue Ridge Scenic Railway', p('The vintage train rolls right past along the river below the home. Wave from the river lot or the deck! Kids and grown-ups love it.'), IMG('railway')),
])

sections['outdoor-games-fun'] = sec('outdoor-games-fun', 'Decks + Outdoor Spaces', 'trees', [
    item('Main Deck', p(
        'The covered main deck has cushioned outdoor sofas, a stacked stone gas fireplace with a 75" Smart TV, a teak dining table for 8 and the gas grill. '
        'Views stretch over Old Toccoa Farm golf course and the river valley.'), IMG('deckdining')),
    item('Lower Deck', p(
        'The covered lower deck has the 7-person hot tub, a second stone gas fireplace with a 75" Smart TV, wicker loveseats and rockers, a wall heater, an oversized ceiling fan and string lights.',
        ask('Decks', 'How do the lower deck wall heater, ceiling fan and string lights turn on (switch locations)?', 'switches for the deck heater, fan + string lights')), IMG('lowerdeck')),
])
ask('Decks', 'What outdoor games are at the home (cornhole, giant Jenga, etc.) and where are they stored?')

sections['trash'] = sec('trash', 'Trash + Recycling', 'trash-2', [item('Trash', p(
    'Trash is collected after each guest checks out.',
    ask('Trash', 'Where do guests put trash (cans at the house? community dumpster?), are the cans bear-proof/locking, is there a pickup day guests need to know about, and is there recycling?', 'where trash goes, bear-proof cans?, pickup day, recycling'),
    'Bears live in these mountains. Please never leave trash outside the cans, and keep the lids closed.',
    'The trash must be in a bag and in the can. Un-bagged trash left anywhere could result in an additional cleaning fee.'))])

sections['tv-streaming'] = sec('tv-streaming', 'TVs + Streaming + Sonos', 'tv', [item('TVs + Streaming', p(
    'Every TV is a Smart TV, including the 75" TVs in the great room, game room and on both decks. The great room and game room TVs also have cable. For everything else, log in to your own streaming accounts. Please log out before you leave.',
    'The great room has a <strong>Sonos</strong> soundbar. ' + ask('TV', 'How do guests play music on the Sonos (Sonos app, AirPlay, Spotify Connect?) and which TVs have cable vs streaming only?', 'how to play music on the Sonos + which TVs have cable')), IMG('tv'))])

sections['thermostat'] = sec('thermostat', 'Thermostat', 'thermometer', [item('Heating / Cooling', p(
    'The home has heat pump heating and cooling, with a <strong>Nest thermostat on each level</strong> (3 total). When you arrive, the thermostat should be set somewhere between 70-74°F, but you can adjust if you need. '
    'Please keep windows and outside doors closed while the heat or A/C is running. We recommend about 72°F.',
    ask('Thermostat', 'Any lock-out range or schedule set on the Nest thermostats?'))),
    item('Safety', p('There is a <strong>fire extinguisher on every floor</strong>, and the smoke alarms also detect carbon monoxide.', 'The breaker panel is in the lower level, off the bunk room. If anything trips or stops working, please contact us.'))])

sections['bedrooms'] = sec('bedrooms', 'Bedrooms + Bathrooms', 'bed-double', [
    item('Bedrooms', '<ul>'
         '<li><strong>Bedroom 1 (Upper Primary)</strong> - King bed, vaulted pine ceiling, 55" Smart TV, private en suite (Bath 1)</li>'
         '<li><strong>Bedroom 2 (Upper)</strong> - King bed, 42" Smart TV, shares Bath 2</li>'
         '<li><strong>Bedroom 3 (Upper)</strong> - Queen bed, shares Bath 2</li>'
         '<li><strong>Bedroom 4 (Main Level Primary)</strong> - King bed, accessible, 55" Smart TV, walk-in closet, private en suite (Bath 3)</li>'
         '<li><strong>Bedroom 5 (Lower)</strong> - King bed, 55" Smart TV, shares Bath 4</li>'
         '<li><strong>Bedroom 6 (Lower Bunk Room)</strong> - 2 twin-over-twin bunks (sleeps 4), 42" Smart TV, shares Bath 4</li></ul>'
         + '', IMG('bed1')),
    item('Bathrooms', '<ul>'
         '<li><strong>Bath 1 (Upper, Bedroom 1 en suite)</strong> - soaking tub, walk-in shower, towel warmer</li>'
         '<li><strong>Bath 2 (Upper, Bedrooms 2 + 3)</strong> - tub/shower combo</li>'
         '<li><strong>Bath 3 (Main, Bedroom 4 en suite)</strong> - roll-in shower, grab bars, towel warmer</li>'
         '<li><strong>Bath 4 (Lower, Bedrooms 5 + 6 + game room)</strong> - walk-in shower</li>'
         '<li><strong>Half Bath (Main)</strong> - near the kitchen</li></ul>'
         + p('Every bathroom has a lighted mirror, towels, a hair dryer, shampoo, conditioner and body wash.'), IMG('bunks')),
])

guide = {
    'slug': 'juniper-ridge', 'name': 'Juniper Ridge', 'shortName': 'Juniper Ridge', 'welcome': 'Welcome!',
    'hostedBy': 'Hosted By Brandon & Katharina', 'address': '81 Whisper Creek Lane, Blue Ridge, GA 30513',
    'location': [34.917041, -84.324273], 'cover': IMG('view'), 'coverDesktop': IMG('view'), 'background': IMG('view'),
    'contact': sky['contact'], 'gate': True, 'library': 'north-georgia', 'oldLinks': [],
    'layout': [
        {'heading': 'Your Stay', 'sections': ['add-to-phone', 'welcome', 'check-in-arrival', 'check-out-departure', 'rules', 'cancellation-policy', 'bk:about-us', 'contact-us']},
        {'heading': 'The Home', 'sort': 'az', 'sections': ['wifi', 'accessibility', 'bbq-grill', 'fireplace-firepit', 'hot-tub', 'indoor-games-fun', 'kitchen', 'laundry',
                                                         'outdoor-games-fun', 'river-access', 'trash', 'tv-streaming', 'thermostat', 'bedrooms']},
        copy.deepcopy(sky['layout'][2]),
    ],
    'sections': sections,
}
json.dump(guide, open(os.path.join(ROOT, 'content/guides/juniper-ridge.json'), 'w'), indent=1, ensure_ascii=False)
json.dump(QUESTIONS, open('/home/claude/site-src/juniper_questions.json', 'w'), indent=1)
print(len(QUESTIONS), 'questions')
