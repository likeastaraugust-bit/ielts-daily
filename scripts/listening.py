"""Original, fictional English listening drills. These are not official recordings.

The marked details in each script determine the ten answers in listening order.
A host may read A/B lines with separate voices or display the plain transcript.
"""
from __future__ import annotations

import random
import re
from datetime import date
from textwrap import dedent


def _pick(rng, words):
    return rng.choice(words.split())


def _finish(title, text, questions):
    script = dedent(text).strip()
    answers = re.findall(r'\[([^\]]+)\]', script)
    script = script.replace('[', '').replace(']', '')
    if len(answers) != 10 or len(questions) != 10:
        raise ValueError("A listening drill needs ten details")
    return dict(title=title, script=script, items=[list(row) for row in zip(questions, answers)])


# Workshop, project, item supplied by the tutor, item brought by the learner.
_COURSES = [
    ('pottery', 'bowl', 'clay', 'apron'),
    ('photography', 'portrait', 'tripods', 'camera'),
    ('gardening', 'terrarium', 'compost', 'container'),
    ('embroidery', 'bookmark', 'thread', 'scissors'),
    ('painting', 'landscape', 'brushes', 'palette'),
    ('carpentry', 'stool', 'timber', 'pencil'),
    ('baking', 'loaf', 'flour', 'tin'),
    ('printmaking', 'poster', 'ink', 'sketchbook'),
    ('weaving', 'scarf', 'yarn', 'comb'),
    ('calligraphy', 'invitation', 'paper', 'pen'),
    ('sculpture', 'figure', 'plaster', 'apron'),
    ('sewing', 'cushion', 'needles', 'fabric'),
    ('drawing', 'portrait', 'charcoal', 'eraser'),
    ('leatherwork', 'wallet', 'tools', 'ruler'),
    ('woodcarving', 'spoon', 'wood', 'apron'),
    ('knitting', 'hat', 'wool', 'notebook'),
]


def _booking(n, rng):
    subject, project, supplied, bring = _COURSES[n % len(_COURSES)]
    name = _pick(rng, 'Wilson Sutton Parker Green Miller Martin Taylor Bennett Cooper Walker')
    weekday = _pick(rng, 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday')
    place = _pick(rng, 'chapel theatre bakery library courthouse market cinema station pharmacy')
    lunch = _pick(rng, 'soup sandwiches salad pasta fruit noodles')
    payment = _pick(rng, 'cash card cheque')
    transport = _pick(rng, 'minibus coach taxi shuttle')
    script = f"""
        A: Good morning, Riverside Adult Education Centre. How can I help?
        B: I saw your programme in a shop window. Could I book a place on the beginners' [{subject}] course?
        A: Certainly. The advanced group is full, but we still have a few spaces for new learners. Can I take your surname?
        B: Yes, it's [{name}]. I can only come in the morning because I start work at two. Are there any early classes?
        A: The evening sessions are probably no good to you, then. We could offer you a place on [{weekday}] at half past nine.
        B: That sounds ideal. Is it still at the sports hall?
        A: No, the roof is being repaired. We're using the building opposite the [{place}] this term. Take the door on the left.
        B: What will we actually make in the first session?
        A: Everyone starts with a simple [{project}]. You'll have time to finish it, even if you've never tried this before.
        B: I haven't got any equipment yet. Do I need to go shopping?
        A: We provide the [{supplied}], so there's no need to buy any. Do remember to bring your own [{bring}], though.
        B: The leaflet mentions a break for lunch. Is food included?
        A: Yes. There used to be a choice, but now we only serve [{lunch}]. Drinks cost extra.
        B: That's fine. Do I pay online when I get the confirmation?
        A: Please pay by [{payment}] at reception when you arrive. We don't take payment in advance.
        B: One last thing. How do I get there from the main square?
        A: We've arranged a free [{transport}] from the fountain. It leaves at nine sharp.
        B: Brilliant, thanks for your help.
    """
    return _finish('Booking a workshop · ' + subject.title(), script, [
        'Subject of the beginners’ course ___',
        'Family name on the booking ___',
        'Day of the morning class ___',
        'The temporary teaching space faces the ___.',
        'First project for each participant ___.',
        'Material or equipment supplied by the centre ___',
        'Students must bring their own ___.',
        'The only lunch option included in the fee is ___.',
        'At reception, the learner should pay by ___.',
        'A free ___ leaves the fountain before the class.',
    ])


# Indoor attractions on the community open-day programme.
_VENUES = [
    ('Maritime Museum', 'navigation', 'compasses', 'sailors', 'knots'),
    ('Transport Collection', 'railways', 'lanterns', 'drivers', 'engines'),
    ('Local History Centre', 'migration', 'suitcases', 'families', 'maps'),
    ('Design Gallery', 'fashion', 'dresses', 'designers', 'textiles'),
    ('Science Centre', 'electricity', 'batteries', 'inventors', 'circuits'),
    ('Heritage Farm', 'harvesting', 'baskets', 'farmers', 'seeds'),
    ('Craft Museum', 'ceramics', 'vases', 'potters', 'glazes'),
    ('Forest Centre', 'conservation', 'nests', 'rangers', 'tracks'),
    ('Music Hall', 'rhythm', 'drums', 'musicians', 'beats'),
    ('City Archive', 'communication', 'telephones', 'operators', 'codes'),
    ('Coastal Observatory', 'weather', 'barometers', 'forecasters', 'clouds'),
    ('Natural History Centre', 'evolution', 'fossils', 'biologists', 'bones'),
    ('Heritage Cinema', 'animation', 'puppets', 'artists', 'lighting'),
    ('National Theatre', 'comedy', 'masks', 'actors', 'costumes'),
    ('Architecture Studio', 'construction', 'models', 'architects', 'bridges'),
    ('Sports Museum', 'cycling', 'bicycles', 'athletes', 'gears'),
    ('City Planetarium', 'astronomy', 'telescopes', 'astronauts', 'planets'),
]


def _visit(n, rng):
    venue, focus, objects, people, lesson = _VENUES[n % len(_VENUES)]
    meet = _pick(rng, 'clock sculpture fountain mural staircase aquarium')
    marker = _pick(rng, 'orange silver purple yellow green blue')
    upstairs = _pick(rng, 'balcony terrace courtyard garden')
    closed = _pick(rng, 'café restaurant shop auditorium')
    purchase = _pick(rng, 'postcards calendars prints notebooks puzzles')
    final = _pick(rng, 'posters photographs drawings paintings')
    script = f"""
        Welcome to the {venue}. I'm Alex, one of the volunteer guides. We've changed the order of today's visit, so please listen carefully before you set off. If you get separated, come back to the main entrance. The meeting point is under the large [{meet}] rather than by the information desk.

        Adults have a printed guide, but children can follow a trail instead. The red arrows on the floor are for school groups. On this open day, please follow the [{marker}] arrows. They'll take you through the double doors to our new exhibition on [{focus}].

        The first room features working examples from several periods. Look out for the collection of [{objects}] on loan from a private owner. These are only here until the end of the month. Just beyond them, you'll find headphones where you can listen to interviews with [{people}]. Short written summaries are available too.

        Our practical session this afternoon is all about [{lesson}]. Children under twelve must bring an adult along. You don't need to book, but arrive early as there are only twelve places.

        If you brought a packed lunch, please eat it outside on the [{upstairs}]. The benches in the lobby are for visitors waiting for tours. Remember that the [{closed}] is closed for repairs today, although the rest of the building is open as usual.

        At the desk near the exit we're selling [{purchase}] to support our education programme. Finally, the judges of our annual competition are displaying the winning [{final}] in the corridor. Do take a look on your way out.
    """
    return _finish('Visitor briefing · ' + venue, script, [
        'Separated visitors should wait under the large ___.',
        'Colour of the arrows for open-day visitors ___',
        'Main theme of the new exhibition ___',
        'Items borrowed temporarily from a private collector ___',
        'The recorded interviews feature ___.',
        'Topic of the hands-on activity ___',
        'Visitors may eat their own food on the ___.',
        'The ___ is unavailable due to repairs.',
        'Sales of ___ help fund educational activities.',
        'The competition winners’ ___ are displayed in the corridor.',
    ])


_PROJECTS = [
    ('public transport', 'commuters', 'terminal', 'delays', 'timetables'),
    ('food shopping', 'shoppers', 'market', 'prices', 'discounts'),
    ('rental housing', 'tenants', 'agency', 'repairs', 'contracts'),
    ('adult education', 'learners', 'college', 'fees', 'qualifications'),
    ('volunteer programmes', 'volunteers', 'centre', 'training', 'motivation'),
    ('campus cycling', 'cyclists', 'junction', 'safety', 'parking'),
    ('outdoor recreation', 'walkers', 'park', 'access', 'signposts'),
    ('local tourism', 'tourists', 'castle', 'transport', 'accommodation'),
    ('health services', 'patients', 'clinic', 'appointments', 'privacy'),
    ('sports facilities', 'swimmers', 'pool', 'cleanliness', 'coaching'),
    ('live entertainment', 'spectators', 'stadium', 'security', 'tickets'),
    ('independent retail', 'shopkeepers', 'arcade', 'rent', 'advertising'),
    ('childcare provision', 'parents', 'nursery', 'flexibility', 'staffing'),
    ('campus dining', 'students', 'canteen', 'nutrition', 'portions'),
    ('workplace wellbeing', 'employees', 'office', 'stress', 'breaks'),
    ('local journalism', 'readers', 'newsagent', 'accuracy', 'subscriptions'),
    ('urban gardens', 'gardeners', 'allotment', 'water', 'equipment'),
]


def _discussion(n, rng):
    topic, participants, site, variable, second = _PROJECTS[n % len(_PROJECTS)]
    tool = _pick(rng, 'interviews questionnaires surveys')
    gap = _pick(rng, 'teenagers pensioners newcomers')
    comparison = _pick(rng, 'Bristol Cardiff Liverpool Oxford Glasgow Edinburgh Brighton')
    limit = _pick(rng, 'budget deadline workload')
    chart = _pick(rng, 'graph table diagram')
    person = _pick(rng, 'Sam Lucy Alice David Martin')
    script = f"""
        A: Shall we go through the tutor's comments on our project about {topic}? I thought she wanted us to change the entire design.
        B: Not quite. She liked the proposal, but she thought our target population was too broad. We should concentrate on [{participants}] rather than the general public.
        A: That makes sense. We could find people outside the [{site}]. It would be easy to approach them there without getting in anyone's way.
        B: And for the main investigation, are you still thinking of running focus groups?
        A: Actually, I'd prefer to use individual [{tool}]. That should stop the more confident people from dominating the conversation.
        B: Fair enough. Our pilot suggested that most people were particularly concerned about [{variable}]. I think that deserves a whole section.
        A: Agreed. I'd also like to explore [{second}], which hardly came up in the pilot. Perhaps our wording discouraged people from mentioning it.
        B: Another thing I noticed is that our sample hardly included any [{gap}]. We'll need to make a special effort to reach them this time.
        A: What about comparing our findings with the project carried out in [{comparison}] last year? It used almost exactly the same method.
        B: Good idea. I was going to suggest a second field trip, but our [{limit}] rules that out. Published findings should be enough for the comparison.
        A: For the presentation, I don't think we need a slide for every question. Let's summarise the main results in a single [{chart}].
        B: Absolutely. Why don't I explain the methods while you introduce the topic?
        A: Fine. I'll ask [{person}] to finish the presentation by explaining the limitations.
    """
    return _finish('Research tutorial · ' + topic.title(), script, [
        'The team will narrow its target population to ___.',
        'They intend to recruit people outside the ___.',
        'They prefer individual ___ to group sessions.',
        'The most prominent concern in the pilot was ___.',
        'An issue that received little attention in the pilot was ___.',
        'The original sample contained very few ___.',
        'City where an earlier, comparable project took place ___',
        'The main obstacle to another field trip is their ___.',
        'A single ___ will present the principal findings.',
        'The presenter responsible for the limitations is ___.',
    ])

# Habitat, focal species, an environmental factor and a second covariate.
_ECOLOGY = [
    ('wetlands', 'frogs', 'humidity', 'rainfall'),
    ('woodlands', 'owls', 'moonlight', 'wind'),
    ('grasslands', 'butterflies', 'sunshine', 'temperature'),
    ('estuaries', 'crabs', 'salinity', 'depth'),
    ('orchards', 'bees', 'temperature', 'wind'),
    ('streams', 'trout', 'oxygen', 'depth'),
    ('beaches', 'turtles', 'lighting', 'noise'),
    ('gardens', 'hedgehogs', 'noise', 'lighting'),
    ('mountains', 'eagles', 'altitude', 'temperature'),
    ('islands', 'seals', 'disturbance', 'rainfall'),
    ('parks', 'squirrels', 'noise', 'humidity'),
    ('ponds', 'dragonflies', 'sunlight', 'temperature'),
    ('rivers', 'otters', 'pollution', 'depth'),
    ('deserts', 'lizards', 'shade', 'temperature'),
    ('caves', 'bats', 'humidity', 'lighting'),
    ('lakes', 'ducks', 'depth', 'wind'),
    ('forests', 'deer', 'rainfall', 'sunlight'),
]


def _lecture(n, rng):
    habitat, animal, main, extra = _ECOLOGY[n % len(_ECOLOGY)]
    season = _pick(rng, 'spring autumn summer')
    divide = _pick(rng, 'size vegetation accessibility')
    record = _pick(rng, 'tablets notebooks forms')
    issue = _pick(rng, 'fog storms flooding')
    color = _pick(rng, 'blue orange red purple')
    partner = _pick(rng, 'universities museums charities')
    script = f"""
        Today we'll consider how to design a wildlife survey. Our example is a hypothetical investigation of [{animal}] in a region with several areas of suitable habitat. For this exercise, the team will concentrate on [{habitat}]. The aim is to establish whether sightings vary with [{main}], rather than simply to compile a list of local species.

        The first decision concerns timing. A single visit may give a misleading impression of abundance. Our researchers will start in [{season}] and return to the same locations every fortnight for a year. This allows them to distinguish short-lived events from a seasonal pattern.

        Choosing locations is equally important. Before selecting places at random, the researchers will divide the possible sites into groups according to their [{divide}]. Each group needs to be represented. Otherwise, the results could tell us more about the places chosen than about the animals themselves.

        In the field, observers will use [{record}] to log each encounter. To allow for an alternative explanation, they will also measure [{extra}] during every visit. Think about what happens if bad weather prevents anyone from going out. In this region, [{issue}] is the most likely cause of cancellation.

        On the final map, a [{color}] symbol will distinguish a cancelled visit from a completed survey in which nothing was seen. This distinction matters because missing observations cannot reasonably be treated as evidence of absence.

        Finally, the team will share the data with local [{partner}] for independent analysis. Even if a pattern emerges, remember that an association alone cannot establish cause and effect.
    """
    return _finish('Field methods · ' + animal.title(), script, [
        'The survey focuses on a population of ___.',
        'The type of habitat selected is ___.',
        'The main factor investigated in relation to sightings is ___.',
        'The first visits are planned for ___.',
        'Sites are grouped by ___ before random selection.',
        'Observers record encounters using ___.',
        'A second environmental measurement concerns ___.',
        'The most likely reason for cancelling a visit is ___.',
        'A cancelled visit is marked with a ___ symbol.',
        'Local ___ will independently analyse the data.',
    ])


def make_listening(day):
    """Return four fictional gap-fill drills. Each key occurs exactly once."""
    offset = date.fromisoformat(day).toordinal()
    rng = random.Random('listening-' + day)
    return [builder(offset, rng) for builder in (_booking, _visit, _discussion, _lecture)]
