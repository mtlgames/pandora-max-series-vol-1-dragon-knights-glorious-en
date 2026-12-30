# Synopsis

Source: Japanese Wikipedia (plot, endings) and the extracted script. The script decides the wording.
`scripts:` lines feed `batches.py chapters` (globs under script/, story order).

## Who is who
- **[Daik] Thompson** (m, 15): hero, foundling raised by Cliff in Boheim Village. Hears Bamul's voice, as Prince Horus did.
- **Prill** (f): brash dragon fairy who visits his dreams; most people can't see her. Consoles him after bad endings.
- **Chico Navant** (m, 16): slum brawler from Dilco, Kansai speech; took the blame for a gang fight. Joins the Earth Corps.
- **Pat Duquesne** = **Patricia** (f, 17): raised in a travelling theatre, poses as a man because dragons are said to refuse
  women. LATE REVEAL (end of chapter 3): before it, everyone, the narration included, treats Pat as "he".
- **Bobo Gentatsu** (m, 36): ex-fisherman chasing his dead son's dream. Afraid of heights, joins the Sky Corps.
- **Lilith Lambardi** (f, 15): spoiled, ravenous, last year's tournament champion. Wears a 30 kg iron ball in field exams.
- **Billy Schwantz** (m): Michael's brother, rich rival. A lie of his during the wyvern attack gets Bamul killed.
- **Michael Schwantz** (m): Sky Corps ace, elitist; **Ramsey** and **Gabello** are his followers.
- **Tartos Demicom** (m): merciless training instructor, ex Sky Corps; softens at the final exam.
- **Glicken Backfire** (Earth, 37), **Rubengartz Hathaway** (Sky, 31), **Guilty Jad** (Sea, 26): the three captains.
- **Bernard Carney**, **Cygnus Brighton** (m): Earth Corps member and ace.
- **Porche Patrange** (f, 15): gentle waitress who runs the Blue Grass; descends from the great witch Vivi.
- **Tina Carat** (f): haughty daughter of the Red Shark's owner **North Carat**.
- **Marian Cartino** (f): tomboy daughter of a seafood merchant.
- **Cliff** (m): foster father, secretly a former Earth Corps captain.
- **Gooriko Dobakinton** (m): Boheim bully. **Madigan Crow** (m): boss of the slums.
- **Cynthia Falsetto** (f), **Joseph Lautrec**, **Gonzales Komedawara** (m): poets at Poetry Heart. **Charanpo Raan** (f): fan club.
- **Bamul** (f): Kaiser Dragon who has lived 1000 years. **Horus Sarashtan**: third prince, founded the Dragon Knights with her.
- Before they are introduced, labels hide them: Young Man = Chico, Fiery Man = Bobo, Quiet Youth = Pat, Pretty Girl =
  Lilith, Girl = Porche (tavern) or Marian (street).

## Shared scenes, system and debug
scripts: MAIN.DAT.tsv FUNC.DAT.tsv 06_00.DAT.tsv PUZZLE.DAT.tsv STAFF.DAT.tsv SHOP.DAT.tsv TITLE.TXT.tsv SLPS_023.91.tsv *.BIN.tsv EVENT0?.DAT.tsv
Menus, items, skills, battle text, chapter and ending titles, credits, unused events.

## Chapter 1 part 1
scripts: 01_00.DAT.tsv 01_01.DAT.tsv
Prill quizzes the sleeping hero to set his stats. He wakes in a jail cell with a Young Man, a Fiery Man and a Quiet
Youth, and tells how he got there. Two weeks earlier he left Boheim Village; Cliff gave him a parting gift; Gooriko
bullied him and dared him to enter the Sahagin Cave.

## Chapter 1 part 2
scripts: 01_02.DAT.tsv 01_03.DAT.tsv
The Sahagin Cave, Gooriko and the Pretty Girl on the road; the walk to the capital.

## Chapter 2 part 1
scripts: 02_00.DAT.tsv 02_01.DAT.tsv
The capital Harkilias: full hotels, the exam desk (500 gold), odd jobs at the Blue Grass, first meetings with the girls,
the painter, the poets, the fan club, the dragon stables.

## Chapter 2 part 2
scripts: 02_02.DAT.tsv 02_03.DAT.tsv 02_04.DAT.tsv
The Red Shark and its casino, the tavern brawl, the jail with the four strangers, the way out; slum endings.

## Chapter 3 part 1
scripts: 03_00.DAT.tsv 03_01.DAT.tsv
Two months of training as roommates: if one drops out, all fail. Written exams alternate with field exams.

## Chapter 3 part 2
scripts: 03_02.DAT.tsv 03_03.DAT.tsv
Dates and errands in the capital between exams; the punks and Madigan's street fights.

## Chapter 3 part 3
scripts: 03_04.DAT.tsv 03_05.DAT.tsv 03_06.DAT.tsv
More dates, the maze and other games, Christmas Eve gifts, field exam aftermath.

## Chapter 3 part 4
scripts: 03_07.DAT.tsv 03_08.DAT.tsv
Endings and turning points of chapter 3; neglected studies break the team; Pat's secret comes out.

## Final chapter part 1
scripts: 04_00.DAT.tsv 04_01.DAT.tsv
The final exam at the Dragon Sanctuary on Mount Carbex: examinees fight in caves, then dragons choose their riders.

## Final chapter part 2
scripts: 04_02.DAT.tsv 04_03.DAT.tsv
Bamul speaks to the hero: may women fight? Wyverns attack; Billy's lie; Bamul's death and her young one; farewells.

## Epilogue and endings
scripts: 05_00.DAT.tsv
Endings by route: with the team (true), with Porche and Prill, each girl's ending, failures, dreams that end badly.

## Entrance and written exams
scripts: SHIKEN0?.DAT.tsv
Quiz answers, one per line. Trivia of the game's world and jokes.

## Dungeons and maps
scripts: D0_?.DAT.tsv MF0??.DAT.tsv 2DENEMY.DAT.tsv WORLDMAP.DAT.tsv HARUKI_?.DAT.tsv *.WDT.tsv
Field exam dungeons, town map labels, treasure.

## Minigames and part-time jobs
scripts: ARBEIT.DAT.tsv SAKABA.DAT.tsv EKAKI.DAT.tsv TAKARA.DAT.tsv
Waiting tables, guard duty, portrait posing, treasure chests, orders.

## Bonus episodes
scripts: TI02_00.DAT.tsv RUB_Y.DAT.tsv SISYA_Y.DAT.tsv
Gocha Chiru: Chill decorates a Christmas tree in Gocha Village with Butch and Keroppa. Trailers for a horror game and
a comedy about recruiting a hero.
