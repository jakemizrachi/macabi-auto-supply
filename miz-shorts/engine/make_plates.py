"""Paints every background locally with FLUX.2-klein-4B (Apache-2.0, OpenVINO int8). ~100 s per plate on 4 CPU cores."""
import sys, os, time, numpy as np
from PIL import Image
S = "2D cartoon animation background painting, clean dark ink outlines, soft painterly shading, "
N = ", dark blue night, warm yellow light, cinematic lighting, atmospheric depth, empty scene, no people, no text"
Dy = ", bright cheerful colors, soft daylight, atmospheric depth, empty scene, no people, no text"
I = ", warm interior lighting, detailed, empty scene, no people, no text, wide open empty floor in the lower third"
PL = {
 'street_night': (S+"city sidewalk at night in one-point perspective, wide empty paved sidewalk slabs filling the lower half, low brick wall with iron fence and dark leafy trees on the left, empty road on the right, tall black street lamps glowing warm yellow receding into the distance, bright full moon and scattered stars, distant skyscrapers with lit yellow windows, pools of lamplight on the pavement"+N, 1),
 'facade_night': (S+"flat straight-on front view of the upper floors of an old red brick apartment building at night, one very large rectangular window with a cream wooden frame and stone sill exactly in the center, window glass dark and empty, smaller dark windows above and below, ivy, drain pipe, moonlit"+N, 3),
 'rooftops_night': (S+"view from high above the rooftops of a city at night, brick apartment rooftops with water towers and antennas in the lower third, small glowing streets far below, tall skyscrapers with lit windows in the distance, huge open starry sky in the upper half, wispy clouds"+N, 4),
 'towers_night': (S+"high altitude view at the level of skyscraper tops at night, several art deco skyscraper spires with lit yellow windows left and right edges, open sky in the center, low clouds drifting between towers, large bright moon, stars"+N, 5),
 'clouds_night': (S+"above a sea of fluffy moonlit clouds at night, only two tiny skyscraper antenna tips poking out of the clouds in the lower part, huge deep blue starry sky, big glowing full moon in the upper right"+N, 6),
 'citywide_night': (S+"very wide distant view of an entire city skyline at night seen from a street level park, thin flat empty paved plaza along the bottom edge, rows of small apartment buildings then skyscrapers with lit windows reaching only one third of the picture height, enormous starry blue night sky filling the upper two thirds, moon"+N, 7),
 'moon': (S+"surface of the moon, gray craters and dusty rocks in the lower half, black outer space with many stars, big beautiful blue planet Earth in the upper left, dramatic rim lighting, no people, no text", 8),
 'space': (S+"outer space seen from orbit, curved glowing blue edge of planet Earth at the bottom with city lights, deep black starry space above, soft nebula, no people, no text", 9),
 'office': (S+"modern corporate office interior seen straight on, big window with city view, gray cubicles, potted plant, water cooler, wall clock, filing cabinet"+I, 10),
 'deskmacro': (S+"giant macro view across the top of an office desk, enormous computer keyboard on the left, colossal pencils and sticky notes, huge blurry office in the background, wide empty wooden desk surface in the lower half, no people, no text", 11),
 'floormacro': (S+"extreme low angle worm's eye view, camera lying on a soft blue office carpet, giant wooden desk legs and huge swivel chair wheels towering overhead in the background, colorful blurry office far away, warm ceiling lights, wide empty blue carpet filling the lower half, completely empty scene, no people, no animals, no insects, no text", 12),
 'gym': (S+"gym interior seen straight on, weight bench with a loaded barbell on the left, dumbbell rack, mirrors, punching bag, big windows with daylight, high ceiling"+I, 13),
 'street_day': (S+"sunny city sidewalk in one-point perspective, wide empty paved sidewalk slabs filling the lower half, low brick wall and green leafy trees on the left, empty road on the right, shops with striped awnings, blue sky with fluffy white clouds"+Dy, 14),
 'sky_day': (S+"high blue sky with big fluffy white cumulus clouds, tiny city rooftops far below at the bottom edge"+Dy, 15),
 'facade_day': (S+"flat straight-on front view of the upper floors of an old red brick apartment building on a sunny day, one very large rectangular window with a cream wooden frame and stone sill exactly in the center, window glass dark and empty, flower box, ivy"+Dy, 3),
 'interview': (S+"small job interview meeting room seen straight on, long wooden desk across the lower middle, framed certificate, big window with blinds, bookshelf, potted plant"+I, 17),
 'livingroom': (S+"cozy but extremely messy living room seen straight on, old green couch, tall pile of dirty dishes on a table, pizza boxes, laundry piles, lamp, television"+I, 18),
 'kitchen': (S+"kitchen interior seen straight on, sink full of a towering stack of dirty dishes in the middle, window above the sink, wooden cabinets, fridge"+I, 19),
 'porch': (S+"front porch of a suburban house seen straight on, closed red front door in the center, porch light, doormat, potted plants, stone path in the lower third"+Dy, 20),
 'restaurant': (S+"romantic fancy italian restaurant interior at night seen straight on, candle lit tables in the background, brick arches, hanging string lights, wine shelves, big window with night city"+I, 21),
 'bedroom': (S+"bedroom interior in the morning seen straight on, big window with sunrise light, blue curtains, posters, wooden nightstand on the right, plain wall, wooden floor, no bed"+I, 22),
 'bedroom_old': (S+"abandoned dusty bedroom interior seen straight on, big window with torn curtains, thick cobwebs in the corners, cracked wall, peeling wallpaper, vines growing inside, wooden nightstand on the right, wooden floor, no bed, dim dusty light, no people, no text", 22),
 'bedroom_future': (S+"futuristic bedroom interior in the year 3000 seen straight on, huge round window with flying cars and neon mega city, glowing cyan and purple light strips, holographic panels, white curved walls, smooth floor, no bed, no people, no text", 23),
 'wasteland': (S+"ruined bedroom with no roof in a post apocalyptic desert, broken walls, orange sky with two suns, giant dinosaur silhouette in the distance, sand dunes covering the floor, no people, no text", 24),
 'plaza_day': (S+"city hall plaza on a sunny day, wide stone plaza in the lower half, grand city hall building with columns and steps in the background, flags, trees, blue sky with clouds"+Dy, 25),
 'citywide_day': (S+"very wide distant view of an entire city skyline in daytime seen from a street level park, thin flat empty paved plaza along the bottom edge, small apartment buildings then skyscrapers reaching only one third of the picture height, enormous blue sky with clouds filling the upper two thirds"+Dy, 7),
 'fountain': (S+"old stone wishing fountain with glowing turquoise water in the middle of a magical city park at night, stone pavement in the lower third, big dark trees, string of street lamps, city skyline behind, fireflies, moon"+N, 27),
 'hallway': (S+"apartment building corridor interior seen in one-point perspective, two wooden apartment doors facing each other on left and right, patterned carpet, wall lamps"+I, 28),
 # ── The Elevator With Infinite Floors ──
 'lift_in': (S+"interior of an old luxurious art deco elevator cabin seen perfectly straight on and symmetrical, large closed brass double doors exactly in the center, dark wood panel side walls with handrails, small round ceiling lamp, checkered floor filling the lower third, warm light, empty scene, no people, no text", 40),
 'brass': (S+"flat straight-on macro view of a blank brushed brass metal panel with a screw in each corner, mounted on dark polished wood, soft warm reflections, completely empty panel, no buttons, no text", 41),
 'shaft': (S+"endless vertical elevator shaft seen straight on from the side, dark steel beams and thick cables, hundreds of tiny glowing doorways of different colors stacked above and below into infinity, deep blue darkness, mysterious light, no people, no text", 42),
 'lobby': (S+"lobby of an old hotel seen straight on, plain empty wood paneled back wall in the center, potted palms, chandelier, marble columns left and right, reception desk far left, patterned marble floor"+I, 43),
 'market': (S+"abandoned supermarket at night seen straight on, checkout counters and tall shelves of groceries, broken flickering ceiling lights, eerie green light, scattered cans and boxes at the sides, fog, wide open empty floor in the lower third, no people, no text", 44),
 'market_aisle': (S+"supermarket aisle in one-point perspective at night, tall shelves full of colorful cereal boxes left and right, eerie green flickering light, wide empty shiny floor in the lower half, fog at the far end, no people, no text", 45),
 'vault': (S+"giant treasure vault hall seen straight on, mountains of gold coins and gold bars and jewels left and right, huge round vault door in the background, golden glowing light rays, wide empty polished gold floor in the lower third, no people, no text", 46),
 'kidroom': (S+"extreme low angle worm's eye view from the floor of a child's bedroom, colossal toy blocks and crayons, a giant teddy bear and an enormous bed towering overhead like a mountain, giant window with sunlight, soft colorful carpet filling the lower half, everything huge, no people, no text", 47),
 'dollhouse': (S+"inside a pink toy dollhouse dining room seen straight on, plastic toy furniture, pink wallpaper with hearts, tiny chandelier, toy window, pastel colors, wide empty pink floor in the lower third, no people, no text", 48),
 'backtown': (S+"dreamy town street seen in one-point perspective, pastel violet and peach sky with spiral clouds, cafe with striped awning, clock tower, crooked lamp posts, wide empty paved street filling the lower half, surreal soft light, no people, no text", 49),
 'mirrors': (S+"mysterious silver blue hall of mirrors corridor in one-point perspective, tall ornate framed mirrors on the left and right walls, plain closed wall at the far end, shiny reflective floor filling the lower half, cold blue light, thin fog, no people, no text", 50),
 'nightmare': (S+"spooky endless hotel corridor in one-point perspective, crooked wooden doors on the left and right, flickering purple and red light, twisted shadows on the walls, cracked wallpaper, fog on the floor, dark patterned carpet in the lower half, no people, no text", 51),
 'classroom': (S+"creepy empty school classroom at night seen straight on, blank green chalkboard, crooked desks at the sides, purple light through tall windows, spider webs, wide open empty wooden floor in the lower third, no people, no text", 52),
 'security': (S+"dark security control room seen straight on, plain dark wall in the center, desk with old switches and tape recorders along the bottom, cables, dim teal light, dusty air, no screens, no people, no text", 53),
 'workshop': (S+"cluttered inventor workshop in the 1980s seen straight on, wooden workbench, blueprints of a tower on the wall, tools, gears, half built brass elevator machine parts, hanging lamp"+I, 54),
 'control': (S+"enormous fantastic control room of a machine seen straight on, giant brass gears, pipes, levers and glowing dials, huge round window in the center with an endless tower of glowing floors behind it, warm golden and teal light, wide empty metal floor in the lower third, no people, no text", 55),
 'rooftop_day': (S+"rooftop terrace of a city apartment building in golden afternoon, low brick wall across the middle, potted plants, string lights, city skyline behind, huge warm sunset sky in the upper half, wide empty wooden deck in the lower third, no people, no text", 56),
 'liftcity': (S+"inside of a gigantic elevator cabin as big as the sky, enormous closed steel double doors towering in the background, huge round ceiling lamp shining like a sun, an entire miniature city with skyscrapers and streets built on the elevator floor in the lower third, thin clouds, epic scale, no people, no text", 57),
}
if __name__ == '__main__':
    import openvino_genai as g
    out = sys.argv[1]; names = sys.argv[2:] or list(PL); p = g.Text2ImagePipeline(os.environ.get('MIZ_MODELS', 'models')+'/kov', 'CPU')
    done = 0
    for n in names:
        if done == 3: os.execv(sys.executable, [sys.executable]+sys.argv)     # restart to give memory back
        n, _, sd = n.partition(':')
        if os.path.exists(f'{out}/{n}.png') and not sd: continue
        t = time.time(); pr, s = PL[n]
        Image.fromarray(p.generate(pr, width=768, height=1344, num_inference_steps=4, guidance_scale=1.0, rng_seed=int(sd or s)).data[0]).save(f'{out}/{n}{"_"+sd if sd else ""}.png'); print(n, round(time.time()-t), flush=True); done += 1
