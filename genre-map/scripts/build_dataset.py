#!/usr/bin/env python3
"""Build the unified genre-map dataset.

Combines three real data sources plus one curated table:
  1. Music-Graph (regorxxx/Music-Graph, AGPL) -> genre similarity links +
     4-level hierarchy (supercluster > cluster > supergenre > style).
     Extracted to data/musicgraph.json by scripts/extract_musicgraph.js.
  2. Every Noise at Once map positions (scraped snapshot from
     ben-tanen/spotify-genre-map, data by Glenn McDonald / Spotify) ->
     data/enao-genres.csv (genre, color, top, left, font_size).
  3. Curated evolutionary table (below): origin year, place, and parent
     genres for the ~50 test genres. Mainstream music-history consensus
     (cross-checked against musicmap.info and Wikipedia genre articles);
     every entry carries a human-readable note.

Output: data/dataset.json (consumed by viz/index.html and bake_layout.js).
"""
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')

# --------------------------------------------------------------------------
# Test set. Fields:
#   id, label, family, year (approx origin), place, parents (ids),
#   note (one-line history), enao (name aliases in ENAO), mg (name aliases
#   in Music-Graph; first match wins; '_supergenre' hubs allowed).
# --------------------------------------------------------------------------
TEST_GENRES = [
    # -- Blues, jazz & American roots ------------------------------------
    dict(id='blues', label='Blues', family='roots', year=1903, place='Mississippi Delta, USA',
         parents=[], note='Grew out of African-American work songs, field hollers and spirituals in the Deep South; first published blues ~1912.',
         enao=['blues'], mg=['Delta Blues', 'Blues_supergenre']),
    dict(id='gospel', label='Gospel', family='roots', year=1930, place='Chicago, USA',
         parents=['blues'], note='Thomas A. Dorsey fused blues piano with sacred song in 1930s Chicago churches.',
         enao=['gospel'], mg=['Traditional Gospel', 'Gospel_supergenre']),
    dict(id='jazz', label='Jazz', family='roots', year=1915, place='New Orleans, USA',
         parents=['blues'], note='Blues + ragtime + brass-band tradition in New Orleans; spread via Chicago and New York.',
         enao=['jazz'], mg=['New Orleans Jazz', 'Jazz_supergenre']),
    dict(id='bebop', label='Bebop', family='roots', year=1944, place='New York, USA',
         parents=['jazz'], note='Fast, virtuosic small-group jazz — Parker, Gillespie, Monk at Minton\'s Playhouse.',
         enao=['bebop'], mg=['Bebop']),
    dict(id='rnb', label='Rhythm & Blues', family='roots', year=1948, place='USA',
         parents=['blues', 'jazz', 'gospel'], note='Electric, urban dance blues; the term replaced "race records" in 1948 Billboard.',
         enao=['rhythm and blues', 'r&b'], mg=['R&B', 'R&B_supergenre']),
    dict(id='soul', label='Soul', family='roots', year=1958, place='Detroit / Memphis, USA',
         parents=['gospel', 'rnb'], note='Gospel fervour + R&B groove — Ray Charles, Sam Cooke, then Motown and Stax.',
         enao=['soul'], mg=['Soul']),
    dict(id='funk', label='Funk', family='roots', year=1966, place='USA',
         parents=['soul', 'rnb'], note='James Brown put everything "on the one"; rhythm displaced melody as the lead voice.',
         enao=['funk'], mg=['Funk']),
    dict(id='disco', label='Disco', family='roots', year=1972, place='New York / Philadelphia, USA',
         parents=['soul', 'funk'], note='Four-on-the-floor soul built for the dancefloor in NYC\'s underground club scene.',
         enao=['disco'], mg=['Disco']),
    dict(id='acid-jazz', label='Acid Jazz', family='roots', year=1988, place='London, UK',
         parents=['jazz', 'funk'], note='London club scene looping jazz-funk grooves; Gilles Peterson coined the name.',
         enao=['acid jazz'], mg=['Acid Jazz']),
    dict(id='afrobeat', label='Afrobeat', family='roots', year=1968, place='Lagos, Nigeria / Accra, Ghana',
         parents=['funk'], note='Fela Kuti fused highlife and Yoruba rhythm with American funk and jazz.',
         enao=['afrobeat'], mg=['Afrobeat']),
    # -- Jamaican lineage -------------------------------------------------
    dict(id='ska', label='Ska', family='jamaican', year=1959, place='Kingston, Jamaica',
         parents=['rnb'], note='Jamaican take on American R&B with the afterbeat accented — Skatalites, Prince Buster.',
         enao=['ska'], mg=['Ska']),
    dict(id='reggae', label='Reggae', family='jamaican', year=1968, place='Kingston, Jamaica',
         parents=['ska'], note='Ska slowed through rocksteady into reggae\'s one-drop; named by Toots & the Maytals.',
         enao=['reggae'], mg=['Reggae']),
    dict(id='dub', label='Dub', family='jamaican', year=1972, place='Kingston, Jamaica',
         parents=['reggae'], note='King Tubby and Lee Perry remixed reggae into echo-drenched instrumentals — the first remix culture.',
         enao=['dub'], mg=['Dub']),
    dict(id='dancehall', label='Dancehall', family='jamaican', year=1979, place='Kingston, Jamaica',
         parents=['reggae'], note='Sparser, DJ-led digital reggae; went fully electronic with 1985\'s "Under Mi Sleng Teng".',
         enao=['dancehall'], mg=['Dancehall']),
    # -- Hip hop ----------------------------------------------------------
    dict(id='hip-hop', label='Hip Hop', family='hiphop', year=1973, place='Bronx, New York, USA',
         parents=['funk', 'disco', 'dub'], note='DJ Kool Herc\'s breakbeat parties; Jamaican soundsystem practice + funk breaks + MCing.',
         enao=['hip hop'], mg=['Golden Age', 'Rap_supergenre']),
    dict(id='trap', label='Trap', family='hiphop', year=2003, place='Atlanta, USA',
         parents=['hip-hop'], note='Southern hip hop built on 808 subs, rapid hi-hats and half-time bounce; T.I., Gucci Mane, Lex Luger.',
         enao=['trap'], mg=['Trap']),
    # -- Rock lineage -----------------------------------------------------
    dict(id='rock-n-roll', label='Rock & Roll', family='rock', year=1954, place='Memphis, USA',
         parents=['rnb', 'country'], note='R&B energy + country twang at Sun Studio — Elvis, Chuck Berry, Little Richard.',
         enao=['rock-and-roll'], mg=['Rock & Roll', 'Rock & Roll_supergenre']),
    dict(id='rock', label='Rock', family='rock', year=1964, place='UK / USA',
         parents=['rock-n-roll'], note='The British Invasion turned rock & roll into album-oriented "rock".',
         enao=['rock'], mg=['Classic Rock', 'Classic Rock_supergenre']),
    dict(id='psychedelic-rock', label='Psychedelic Rock', family='rock', year=1966, place='San Francisco / London',
         parents=['rock'], note='Rock refracted through psychedelia — extended jams, studio experiments, modal drones.',
         enao=['psychedelic rock'], mg=['Psychedelic Rock']),
    dict(id='heavy-metal', label='Heavy Metal', family='rock', year=1970, place='Birmingham, UK',
         parents=['psychedelic-rock', 'blues'], note='Black Sabbath detuned blues rock into something heavier, darker, louder.',
         enao=['metal', 'heavy metal'], mg=['Heavy Metal', 'Classic Metal', 'Metal_supergenre']),
    dict(id='punk', label='Punk', family='rock', year=1976, place='New York / London',
         parents=['rock'], note='Three chords and no virtuosity — Ramones, Sex Pistols, The Clash stripped rock to the frame.',
         enao=['punk'], mg=['Punk Rock', 'Punk Rock_supergenre']),
    dict(id='post-punk', label='Post-Punk', family='rock', year=1978, place='UK',
         parents=['punk'], note='Punk\'s energy pointed at texture and rhythm instead of speed — Joy Division, Wire, PiL.',
         enao=['post-punk'], mg=['Post-Punk']),
    dict(id='new-wave', label='New Wave', family='rock', year=1978, place='UK / USA',
         parents=['punk'], note='Punk\'s pop-facing sibling: angular, synth-friendly, radio-ready.',
         enao=['new wave'], mg=['New Wave']),
    dict(id='indie-rock', label='Indie Rock', family='rock', year=1982, place='UK / USA',
         parents=['post-punk'], note='DIY guitar music on independent labels — from C86 and college rock onward.',
         enao=['indie rock'], mg=['Indie Rock', 'Indie']),
    dict(id='shoegaze', label='Shoegaze', family='rock', year=1988, place='UK',
         parents=['indie-rock', 'post-punk'], note='Walls of blurred guitar and buried vocals — My Bloody Valentine, Slowdive.',
         enao=['shoegaze'], mg=['Shoegaze']),
    dict(id='grunge', label='Grunge', family='rock', year=1988, place='Seattle, USA',
         parents=['punk', 'heavy-metal'], note='Punk and metal sludged together in the Pacific Northwest.',
         enao=['grunge'], mg=['Grunge']),
    # -- Synth & industrial -----------------------------------------------
    dict(id='industrial', label='Industrial', family='synth', year=1976, place='UK',
         parents=[], note='Throbbing Gristle\'s "industrial music for industrial people"; musique concrète tactics, transgressive art roots.',
         enao=['industrial'], mg=['Industrial Rock', 'Industrial_supergenre']),
    dict(id='synthpop', label='Synthpop', family='synth', year=1979, place='UK',
         parents=['new-wave'], note='Kraftwerk\'s blueprint turned into pop songs — Human League, Depeche Mode, Gary Numan.',
         enao=['synthpop', 'new wave pop'], mg=['Synth-Pop', 'Synthpop', 'Electropop']),
    dict(id='ebm', label='EBM', family='synth', year=1984, place='Belgium / Germany',
         parents=['industrial', 'synthpop'], note='Electronic body music: industrial\'s grit at danceable tempos — Front 242, DAF, Nitzer Ebb.',
         enao=['ebm'], mg=['Electronic Body Music']),
    dict(id='electro', label='Electro', family='synth', year=1982, place='New York / Detroit, USA',
         parents=['funk', 'hip-hop'], note='"Planet Rock" put Kraftwerk\'s machine-funk under hip hop — the 808 electro blueprint.',
         enao=['electro'], mg=['Electro']),
    dict(id='electroclash', label='Electroclash', family='synth', year=2000, place='New York / Berlin',
         parents=['synthpop', 'techno'], note='Trashy revival of early-80s synth aesthetics with club production — Miss Kittin, Fischerspooner.',
         enao=['electroclash'], mg=['Electroclash']),
    # -- House & techno ---------------------------------------------------
    dict(id='house', label='House', family='housetechno', year=1983, place='Chicago, USA',
         parents=['disco', 'electro'], note='Frankie Knuckles at the Warehouse: disco extended with drum machines; Jesse Saunders\' "On and On" (1984).',
         enao=['house'], mg=['Chicago House', 'House_supergenre']),
    dict(id='deep-house', label='Deep House', family='housetechno', year=1986, place='Chicago / New Jersey, USA',
         parents=['house'], note='House warmed with jazz chords and gospel vocals — Larry Heard\'s "Can You Feel It".',
         enao=['deep house'], mg=['Deep House']),
    dict(id='acid-house', label='Acid House', family='housetechno', year=1987, place='Chicago, USA',
         parents=['house'], note='Phuture\'s "Acid Tracks": the misused TB-303 squelch that ignited UK rave culture.',
         enao=['acid house'], mg=['Acid House']),
    dict(id='techno', label='Techno', family='housetechno', year=1986, place='Detroit, USA',
         parents=['electro', 'house'], note='The Belleville Three (Atkins, May, Saunderson): machine soul — "Kraftwerk and George Clinton stuck in an elevator".',
         enao=['techno', 'detroit techno'], mg=['Detroit Techno', 'Techno_supergenre']),
    dict(id='acid-techno', label='Acid Techno', family='housetechno', year=1991, place='UK / Europe',
         parents=['techno', 'acid-house'], note='The 303 pushed into harder, faster techno — London squat-party sound.',
         enao=['acid techno'], mg=['Acid Techno']),
    dict(id='minimal-techno', label='Minimal Techno', family='housetechno', year=1994, place='Detroit / Berlin',
         parents=['techno'], note='Techno reduced to essentials — Robert Hood\'s "Minimal Nation", then Berlin\'s clicks-and-cuts decade.',
         enao=['minimal techno'], mg=['Minimal Techno']),
    dict(id='trance', label='Trance', family='housetechno', year=1992, place='Frankfurt, Germany / Goa, India',
         parents=['techno', 'house'], note='Hypnotic arpeggios and supersaw builds — Klaus Schulze\'s word, Frankfurt\'s sound, Goa\'s parties.',
         enao=['trance'], mg=['Classic Trance', 'Trance_supergenre']),
    # -- Breaks & UK bass -------------------------------------------------
    dict(id='breakbeat', label='Breakbeat Hardcore', family='bass', year=1989, place='UK',
         parents=['hip-hop', 'acid-house'], note='UK rave sped hip-hop breaks up under acid house energy — the hardcore continuum begins.',
         enao=['breakbeat', 'hardcore breaks'], mg=['Breakbeat', 'Breakbeat_supergenre']),
    dict(id='jungle', label='Jungle', family='bass', year=1992, place='London, UK',
         parents=['breakbeat', 'dub'], note='Chopped Amen breaks over dub basslines and ragga vocals — soundsystem culture at 160 BPM.',
         enao=['jungle'], mg=['Old School Jungle']),
    dict(id='dnb', label='Drum & Bass', family='bass', year=1995, place='UK',
         parents=['jungle'], note='Jungle streamlined: rolling two-step breaks, techstep, liquid — Goldie, Photek, LTJ Bukem.',
         enao=['drum and bass'], mg=['Drum & Bass_supergenre', 'Techstep']),
    dict(id='uk-garage', label='UK Garage', family='bass', year=1995, place='London, UK',
         parents=['house', 'jungle'], note='US garage house skipped and swung for London — 2-step\'s shuffled kicks.',
         enao=['uk garage'], mg=['UK Garage']),
    dict(id='dubstep', label='Dubstep', family='bass', year=2000, place='Croydon, London, UK',
         parents=['uk-garage', 'dub'], note='Dark garage instrumentals at 140 with dub space and sub bass — Big Apple Records, DMZ, Skream.',
         enao=['dubstep'], mg=['Dubstep']),
    dict(id='grime', label='Grime', family='bass', year=2002, place='East London, UK',
         parents=['uk-garage', 'dancehall'], note='UK garage stripped raw for MCs — Wiley, Dizzee Rascal, 8-bar square waves.',
         enao=['grime'], mg=['Grime']),
    dict(id='big-beat', label='Big Beat', family='bass', year=1995, place='Brighton / London, UK',
         parents=['breakbeat', 'hip-hop'], note='Chemical Brothers / Fatboy Slim: rock-sized breakbeats with acid and pop hooks.',
         enao=['big beat'], mg=['Big Beat']),
    # -- Ambient & downtempo ----------------------------------------------
    dict(id='ambient', label='Ambient', family='ambient', year=1975, place='UK',
         parents=[], note='Eno\'s "as ignorable as it is interesting" — from Satie\'s furniture music through krautrock to Music for Airports.',
         enao=['ambient'], mg=['Ambient']),
    dict(id='idm', label='IDM', family='ambient', year=1992, place='UK',
         parents=['techno', 'ambient'], note='"Electronic listening music" around Warp\'s Artificial Intelligence — Aphex Twin, Autechre.',
         enao=['intelligent dance music', 'idm'], mg=['IDM']),
    dict(id='trip-hop', label='Trip Hop', family='ambient', year=1993, place='Bristol, UK',
         parents=['hip-hop', 'dub'], note='Slow, smoky hip-hop instrumentals with soul and soundtrack colours — Massive Attack, Portishead, Tricky.',
         enao=['trip hop'], mg=['Trip Hop']),
    dict(id='downtempo', label='Downtempo', family='ambient', year=1990, place='Ibiza / UK',
         parents=['ambient'], note='Chill-out rooms and Café del Mar sunsets; the beach end of club culture.',
         enao=['downtempo', 'chill-out'], mg=['Chill-Out Downtempo', 'Downtempo_supergenre']),
    # -- Song traditions --------------------------------------------------
    dict(id='folk', label='Folk', family='tradition', year=1940, place='USA / UK (revival)',
         parents=[], note='Traditional song revived as a modern performing genre — Guthrie, Seeger, then the 60s revival.',
         enao=['folk'], mg=['Contemporary Folk', 'Modern Folk_supergenre']),
    dict(id='country', label='Country', family='tradition', year=1927, place='Bristol, Tennessee, USA',
         parents=['folk'], note='Appalachian folk + blues on record: the Bristol sessions, Carter Family, Jimmie Rodgers.',
         enao=['country'], mg=['Hillbilly', 'Country_supergenre']),
    dict(id='pop', label='Pop', family='tradition', year=1955, place='USA / UK',
         parents=['rock-n-roll'], note='The chart mainstream descended from Tin Pan Alley craft plus rock & roll rhythm.',
         enao=['pop'], mg=['Classic Pop', 'Pop_supergenre']),
    dict(id='classical', label='Classical (contemporary)', family='tradition', year=1900, place='Europe',
         parents=[], note='The living end of the European concert tradition; here as a reference point for the maps.',
         enao=['classical'], mg=['Contemporary Classical', 'Classical Modernist Era_supergenre']),
]

FAMILIES = {
    'roots':      'Blues, Jazz & Soul',
    'jamaican':   'Jamaican',
    'hiphop':     'Hip Hop',
    'rock':       'Rock',
    'synth':      'Synth & Industrial',
    'housetechno':'House & Techno',
    'bass':       'Breaks & UK Bass',
    'ambient':    'Ambient & Downtempo',
    'tradition':  'Song Traditions',
}


def load_enao():
    out = {}
    px = lambda s: int(re.sub(r'[^0-9-]', '', s) or 0)
    with open(os.path.join(DATA, 'enao-genres.csv')) as f:
        for r in csv.DictReader(f):
            out[r['genre']] = {
                'x': px(r['left']), 'y': px(r['top']),
                'color': r['color'],
                'size': float(re.sub(r'[^0-9.]', '', r['font_size']) or 100),
            }
    return out


def main():
    mg = json.load(open(os.path.join(DATA, 'musicgraph.json')))
    enao = load_enao()

    mg_nodes = set()
    for key in ['style_supergenre', 'style_cluster', 'style_primary_origin',
                'style_secondary_origin', 'style_supergenre_cluster',
                'style_supergenre_supercluster']:
        for entry in mg[key]:
            parent, children = entry[0], (entry[1] or [])
            mg_nodes.add(parent)
            mg_nodes.update(children)

    # Resolve aliases; loudly report anything that does not match.
    problems = []
    genres = []
    for g in TEST_GENRES:
        enao_name = next((a for a in g['enao'] if a in enao), None)
        mg_name = next((a for a in g['mg'] if a in mg_nodes), None)
        if not enao_name:
            problems.append(f"ENAO miss: {g['id']} tried {g['enao']}")
        if not mg_name:
            problems.append(f"Music-Graph miss: {g['id']} tried {g['mg']}")
        genres.append({
            'id': g['id'], 'label': g['label'], 'family': g['family'],
            'year': g['year'], 'place': g['place'], 'parents': g['parents'],
            'note': g['note'],
            'enao': ({'name': enao_name, **enao[enao_name]} if enao_name else None),
            'mg': mg_name,
        })

    # Parent references must exist.
    ids = {g['id'] for g in genres}
    for g in genres:
        for p in g['parents']:
            if p not in ids:
                problems.append(f"unknown parent '{p}' on {g['id']}")

    if problems:
        print('PROBLEMS:')
        for p in problems:
            print(' -', p)
        raise SystemExit(1)

    # Background layer for the spatial map (every ENAO genre, trimmed).
    enao_bg = [[name, v['x'], v['y'], v['color'], v['size']]
               for name, v in enao.items()]

    dataset = {
        'meta': {
            'built_from': {
                'music_graph': 'regorxxx/Music-Graph (graph links, hierarchy)',
                'enao': 'Every Noise at Once positions via ben-tanen/spotify-genre-map (snapshot 2023)',
                'evolution': 'curated (see scripts/build_dataset.py TEST_GENRES)',
            },
        },
        'families': FAMILIES,
        'genres': genres,
        'enao_bg': enao_bg,
        'musicgraph': {
            'style_supergenre_supercluster': mg['style_supergenre_supercluster'],
            'style_supergenre_cluster': mg['style_supergenre_cluster'],
            'style_supergenre': mg['style_supergenre'],
            'style_cluster': mg['style_cluster'],
            'style_primary_origin': mg['style_primary_origin'],
            'style_secondary_origin': mg['style_secondary_origin'],
            'weights': mg['weights'],
        },
    }

    out_path = os.path.join(DATA, 'dataset.json')
    with open(out_path, 'w') as f:
        json.dump(dataset, f)
    print(f"OK: {len(genres)} test genres, {len(enao_bg)} ENAO background genres")
    print(f"wrote {out_path} ({os.path.getsize(out_path)//1024} KB)")


if __name__ == '__main__':
    main()
