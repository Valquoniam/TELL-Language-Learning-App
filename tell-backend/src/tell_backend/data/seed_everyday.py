"""Everyday German: the words of a normal day (home, food, body, clothes, town, work, health, shopping, weather,
feelings), the verbs that go with them, common adjectives with their opposites, the small words without an article
(adverbs, prepositions, question words, conjunctions, particles) and the phrases people say all the time.

Same line formats as seed.py, plus WORDS for words without an article:
    WORDS        lvl | word | English | French | note | example sentence
seed.py reads these blocks after seed_more's.
"""

NOUNS = """A1|der|Arm|Arme|arm|bras|Er hat sich den Arm gebrochen.
A1|der|Rücken|Rücken|back|dos|Mir tut der Rücken weh.
A1|das|Ohr|Ohren|ear|oreille|Ich höre auf dem linken Ohr schlecht.
A1|die|Nase|Nasen|nose|nez|Meine Nase läuft.
A1|das|Haar|Haare|hair|cheveu|Sie hat lange, blonde Haare.
A2|der|Finger|Finger|finger|doigt|Ich habe mir in den Finger geschnitten.
A2|der|Bauch|Bäuche|belly, stomach|ventre|Nach dem Essen tut mir der Bauch weh.
A2|das|Herz|Herzen|heart|cœur|Mein Herz schlägt schnell.
A2|das|Knie|Knie|knee|genou|Beim Fußball hat er sich am Knie verletzt.
A2|die|Schulter|Schultern|shoulder|épaule|Sie trägt die Tasche über der Schulter.
A2|der|Hals|Hälse|neck, throat|cou, gorge|Ich habe Halsschmerzen.
A2|die|Haut|Häute|skin|peau|Im Sommer braucht die Haut Sonnencreme.
B1|das|Blut||blood|sang|Er kann kein Blut sehen.
B1|der|Magen|Mägen|stomach|estomac|Mit leerem Magen kann ich nicht arbeiten.
A1|der|Tee|Tees|tea|thé|Möchtest du einen Tee?
A1|das|Brötchen|Brötchen|bread roll|petit pain|Sonntags hole ich frische Brötchen.
A1|die|Butter||butter|beurre|Kannst du mir bitte die Butter geben?
A1|die|Kartoffel|Kartoffeln|potato|pomme de terre|Heute gibt es Kartoffeln mit Gemüse.
A1|der|Reis||rice|riz|Der Reis ist in zwanzig Minuten fertig.
A1|die|Nudel|Nudeln|noodle, pasta|pâte, nouille|Die Kinder essen am liebsten Nudeln.
A1|die|Suppe|Suppen|soup|soupe|Die Suppe ist noch zu heiß.
A1|der|Salat|Salate|salad; lettuce|salade|Ich nehme einen grünen Salat.
A1|die|Banane|Bananen|banana|banane|Die Bananen sind noch grün.
A1|die|Tomate|Tomaten|tomato|tomate|Wir haben Tomaten im Garten.
A1|das|Hähnchen|Hähnchen|chicken (to eat)|poulet|Heute Abend gibt es Hähnchen mit Reis.
A1|die|Wurst|Würste|sausage|saucisse|Auf dem Markt kaufen wir eine Wurst.
A1|das|Salz||salt|sel|Die Suppe braucht noch etwas Salz.
A1|die|Schokolade|Schokoladen|chocolate|chocolat|Sie isst jeden Abend ein Stück Schokolade.
A2|der|Pfeffer||pepper|poivre|Salz und Pfeffer stehen auf dem Tisch.
A2|das|Eis||ice; ice cream|glace|Im Sommer essen wir jeden Tag ein Eis.
A2|die|Sahne||cream|crème|Möchtest du Sahne zum Kuchen?
A2|der|Joghurt|Joghurts|yoghurt|yaourt|Zum Frühstück esse ich Joghurt mit Obst.
A2|das|Mehl||flour|farine|Für den Kuchen brauchen wir 500 Gramm Mehl.
A2|das|Öl|Öle|oil|huile|Gib etwas Öl in die Pfanne.
A2|die|Zwiebel|Zwiebeln|onion|oignon|Beim Zwiebelschneiden muss ich weinen.
A2|die|Karotte|Karotten|carrot|carotte|Das Kaninchen frisst eine Karotte.
A2|die|Erdbeere|Erdbeeren|strawberry|fraise|Im Juni gibt es frische Erdbeeren.
A2|die|Zitrone|Zitronen|lemon|citron|Ich trinke Tee mit Zitrone.
A2|die|Gurke|Gurken|cucumber|concombre|Für den Salat brauchen wir eine Gurke.
A2|der|Knoblauch||garlic|ail|In die Soße kommt viel Knoblauch.
A2|der|Nachtisch|Nachtische|dessert|dessert|Was gibt es zum Nachtisch?
A2|die|Speisekarte|Speisekarten|menu|carte, menu|Könnten wir bitte die Speisekarte haben?
A2|das|Gericht|Gerichte|dish; court|plat; tribunal|Das ist mein Lieblingsgericht.
A2|die|Mahlzeit|Mahlzeiten|meal|repas|Das Frühstück ist die wichtigste Mahlzeit.
A2|der|Teller|Teller|plate|assiette|Stell die Teller bitte auf den Tisch.
A2|die|Gabel|Gabeln|fork|fourchette|Mir fehlt eine Gabel.
A2|das|Messer|Messer|knife|couteau|Vorsicht, das Messer ist scharf!
A2|der|Löffel|Löffel|spoon|cuillère|Suppe isst man mit dem Löffel.
A2|die|Schüssel|Schüsseln|bowl|bol, saladier|Der Salat ist in der großen Schüssel.
A2|der|Topf|Töpfe|pot, pan|casserole|Das Wasser im Topf kocht.
A2|die|Pfanne|Pfannen|frying pan|poêle|Er brät die Eier in der Pfanne.
A2|der|Kellner|Kellner|waiter|serveur|Der Kellner bringt die Rechnung.
A2|die|Bäckerei|Bäckereien|bakery|boulangerie|Die Bäckerei öffnet um sechs Uhr.
A1|das|Restaurant|Restaurants|restaurant|restaurant|Wir gehen heute ins Restaurant.
A2|das|Getränk|Getränke|drink|boisson|Die Getränke stehen im Kühlschrank.
A2|die|Dose|Dosen|can, tin|boîte, canette|Eine Dose Tomaten, bitte.
A2|die|Packung|Packungen|pack, packet|paquet|Ich kaufe eine Packung Nudeln.
B1|das|Trinkgeld|Trinkgelder|tip (money)|pourboire|In Deutschland gibt man etwa zehn Prozent Trinkgeld.
A1|das|Sofa|Sofas|sofa|canapé|Die Katze schläft auf dem Sofa.
A1|die|Lampe|Lampen|lamp|lampe|Mach bitte die Lampe an.
A1|der|Schrank|Schränke|cupboard, wardrobe|armoire, placard|Die Gläser sind im Schrank.
A1|die|Treppe|Treppen|stairs|escalier|Er geht die Treppe hinauf.
A1|der|Boden|Böden|floor; ground|sol|Die Kinder sitzen auf dem Boden.
A1|die|Wand|Wände|wall (inside)|mur|An der Wand hängt ein Bild.
A2|die|Decke|Decken|ceiling; blanket|plafond; couverture|Mir ist kalt, gibst du mir die Decke?
A2|der|Keller|Keller|cellar, basement|cave, sous-sol|Die Fahrräder stehen im Keller.
A2|der|Balkon|Balkone|balcony|balcon|Im Sommer frühstücken wir auf dem Balkon.
A2|das|Dach|Dächer|roof|toit|Auf dem Dach sitzt eine Katze.
A2|der|Flur|Flure|hallway|couloir, entrée|Die Schuhe bleiben im Flur.
A2|die|Dusche|Duschen|shower|douche|Die Dusche ist kaputt.
A2|die|Toilette|Toiletten|toilet|toilettes|Wo ist die Toilette, bitte?
A2|die|Badewanne|Badewannen|bathtub|baignoire|Das Kind spielt in der Badewanne.
A2|die|Heizung|Heizungen|heating; radiator|chauffage; radiateur|Kannst du die Heizung anmachen?
A2|der|Herd|Herde|stove, cooker|cuisinière|Der Topf steht auf dem Herd.
A2|der|Ofen|Öfen|oven|four|Die Pizza ist im Ofen.
A2|die|Spülmaschine|Spülmaschinen|dishwasher|lave-vaisselle|Räumst du die Spülmaschine aus?
A2|die|Waschmaschine|Waschmaschinen|washing machine|machine à laver|Die Waschmaschine ist fertig.
A2|der|Staubsauger|Staubsauger|vacuum cleaner|aspirateur|Der Staubsauger ist sehr laut.
A2|das|Kissen|Kissen|pillow, cushion|coussin, oreiller|Ich brauche noch ein Kissen.
A2|der|Teppich|Teppiche|carpet, rug|tapis|Der Teppich ist ganz weich.
A2|der|Vorhang|Vorhänge|curtain|rideau|Mach bitte die Vorhänge zu.
A2|das|Regal|Regale|shelf|étagère|Die Bücher stehen im Regal.
A2|der|Spiegel|Spiegel|mirror|miroir|Sie schaut in den Spiegel.
A2|der|Aufzug|Aufzüge|lift, elevator|ascenseur|Der Aufzug ist leider kaputt.
A2|der|Mieter|Mieter|tenant|locataire|Die Mieter haben sich beschwert.
A2|der|Strom||electricity; stream|électricité; courant|Der Strom ist schon wieder teurer geworden.
A2|das|Licht|Lichter|light|lumière|Mach bitte das Licht aus.
A2|die|Klingel|Klingeln|doorbell|sonnette|Die Klingel funktioniert nicht.
A2|das|Erdgeschoss|Erdgeschosse|ground floor|rez-de-chaussée|Wir wohnen im Erdgeschoss.
B1|die|Steckdose|Steckdosen|socket|prise (électrique)|Gibt es hier eine Steckdose?
B1|der|Hausmeister|Hausmeister|caretaker|gardien, concierge|Der Hausmeister repariert die Heizung.
B1|die|Kaution|Kautionen|deposit (rent)|caution|Die Kaution beträgt drei Monatsmieten.
A1|die|Hose|Hosen|trousers|pantalon|Die Hose ist zu lang.
A1|das|Hemd|Hemden|shirt|chemise|Er trägt ein weißes Hemd.
A1|das|Kleid|Kleider|dress|robe|Was für ein schönes Kleid!
A1|der|Rock|Röcke|skirt|jupe|Sie trägt einen kurzen Rock.
A1|der|Mantel|Mäntel|coat|manteau|Zieh deinen Mantel an, es ist kalt.
A1|der|Pullover|Pullover|jumper, sweater|pull|Der Pullover ist aus Wolle.
A2|die|Mütze|Mützen|woolly hat, cap|bonnet|Im Winter trage ich eine Mütze.
A2|der|Hut|Hüte|hat|chapeau|Mein Opa trägt immer einen Hut.
A2|der|Schal|Schals|scarf|écharpe|Vergiss deinen Schal nicht!
A2|die|Socke|Socken|sock|chaussette|Wo ist meine andere Socke?
A2|der|Stiefel|Stiefel|boot|botte|Bei Schnee trage ich Stiefel.
A2|die|Tasche|Taschen|bag; pocket|sac; poche|Das Handy ist in meiner Tasche.
A2|der|Rucksack|Rucksäcke|backpack|sac à dos|Er packt seinen Rucksack für die Wanderung.
A2|die|Brille|Brillen|glasses|lunettes|Ohne Brille sehe ich nichts.
A2|die|Größe|Größen|size; height|taille|Haben Sie die Hose eine Größe größer?
A2|der|Schmuck||jewellery|bijoux|Sie trägt keinen Schmuck.
A1|die|U-Bahn|U-Bahnen|underground, subway|métro|Ich fahre mit der U-Bahn zur Arbeit.
A1|die|Straßenbahn|Straßenbahnen|tram|tramway|Die Straßenbahn kommt alle zehn Minuten.
A1|das|Taxi|Taxis|taxi|taxi|Wir nehmen ein Taxi zum Flughafen.
A1|der|Parkplatz|Parkplätze|parking space, car park|place de parking, parking|Hier findet man nie einen Parkplatz.
A1|die|Brücke|Brücken|bridge|pont|Die Brücke führt über den Fluss.
A1|der|Platz|Plätze|square; seat; space|place|Ist dieser Platz noch frei?
A1|die|Kirche|Kirchen|church|église|Die Kirche ist sehr alt.
A1|das|Museum|Museen|museum|musée|Am Montag ist das Museum geschlossen.
A1|das|Kino|Kinos|cinema|cinéma|Gehen wir heute Abend ins Kino?
A1|das|Theater|Theater|theatre|théâtre|Wir haben Karten fürs Theater.
A1|die|Post||post office; mail|poste; courrier|Ich muss noch zur Post.
A1|der|Markt|Märkte|market|marché|Samstags kaufe ich auf dem Markt ein.
A2|die|Innenstadt|Innenstädte|town centre|centre-ville|In der Innenstadt gibt es viele Geschäfte.
A2|das|Rathaus|Rathäuser|town hall|mairie|Das Rathaus steht am Marktplatz.
A2|die|Bibliothek|Bibliotheken|library|bibliothèque|Ich lerne oft in der Bibliothek.
A2|der|Park|Parks|park|parc|Wir gehen im Park spazieren.
A2|der|Spielplatz|Spielplätze|playground|aire de jeux|Die Kinder sind auf dem Spielplatz.
A2|das|Schwimmbad|Schwimmbäder|swimming pool|piscine|Im Sommer gehen wir ins Schwimmbad.
A2|die|Tankstelle|Tankstellen|petrol station|station-service|Wir müssen noch zur Tankstelle.
A2|der|Fahrplan|Fahrpläne|timetable|horaire|Laut Fahrplan kommt der Bus um 8:10.
A2|die|Abfahrt|Abfahrten|departure|départ|Die Abfahrt ist um 9 Uhr.
A2|die|Ankunft|Ankünfte|arrival|arrivée|Die Ankunft verzögert sich um zehn Minuten.
A2|der|Bahnsteig|Bahnsteige|platform|quai|Der Zug fährt von Bahnsteig 3 ab.
A2|der|Führerschein|Führerscheine|driving licence|permis de conduire|Sie hat gerade den Führerschein gemacht.
A2|die|Autobahn|Autobahnen|motorway|autoroute|Auf der Autobahn ist Stau.
A2|der|Fußgänger|Fußgänger|pedestrian|piéton|Die Ampel ist grün für Fußgänger.
A2|das|Schiff|Schiffe|ship|bateau, navire|Das Schiff fährt nach Norwegen.
A2|der|Hafen|Häfen|port, harbour|port|Hamburg hat einen großen Hafen.
A2|der|Koffer|Koffer|suitcase|valise|Mein Koffer ist zu schwer.
A2|der|Reisepass|Reisepässe|passport|passeport|Vergiss deinen Reisepass nicht!
A2|der|Ausweis|Ausweise|ID card|carte d’identité|Kann ich bitte Ihren Ausweis sehen?
A2|das|Ticket|Tickets|ticket|billet, ticket|Ich habe die Tickets online gekauft.
A2|der|Stadtplan|Stadtpläne|town map|plan de la ville|Ohne Stadtplan finde ich mich nicht zurecht.
A2|die|Richtung|Richtungen|direction|direction|In welche Richtung müssen wir?
A2|das|Dorf|Dörfer|village|village|Meine Großeltern wohnen in einem kleinen Dorf.
B1|die|Umleitung|Umleitungen|diversion, detour|déviation|Wegen der Baustelle gibt es eine Umleitung.
B1|die|Baustelle|Baustellen|building site, roadworks|chantier|Vor unserem Haus ist eine Baustelle.
B1|der|Anschluss|Anschlüsse|connection|correspondance; raccordement|Ich habe meinen Anschluss verpasst.
B1|die|Werkstatt|Werkstätten|workshop, garage|atelier, garage|Das Auto ist in der Werkstatt.
A1|das|Büro|Büros|office|bureau|Sie ist bis fünf Uhr im Büro.
A1|der|Beruf|Berufe|job, profession|métier, profession|Was sind Sie von Beruf?
A1|der|Job|Jobs|job|job, boulot|Er sucht einen neuen Job.
A2|die|Besprechung|Besprechungen|meeting|réunion|Die Besprechung dauert eine Stunde.
A2|die|Pause|Pausen|break|pause|Lass uns eine Pause machen.
A2|der|Arbeitgeber|Arbeitgeber|employer|employeur|Mein Arbeitgeber zahlt das Ticket.
A2|der|Arbeitnehmer|Arbeitnehmer|employee|salarié|Arbeitnehmer haben ein Recht auf Urlaub.
A2|der|Kurs|Kurse|course, class|cours|Der Deutschkurs beginnt im September.
A2|die|Klasse|Klassen|class (school); grade|classe|Meine Tochter geht in die dritte Klasse.
A2|die|Note|Noten|mark, grade; note|note|Er hat eine gute Note bekommen.
A2|die|Universität|Universitäten|university|université|Sie studiert an der Universität Wien.
A2|der|Student|Studenten|student|étudiant|Viele Studenten wohnen in einer WG.
A2|das|Praktikum|Praktika|internship|stage|Ich mache ein Praktikum bei einer Bank.
A2|das|Fach|Fächer|subject; compartment|matière; compartiment|Mathe ist mein Lieblingsfach.
A2|der|Stift|Stifte|pen, pencil|stylo, crayon|Hast du einen Stift für mich?
A2|das|Heft|Hefte|exercise book|cahier|Schreibt die Wörter in euer Heft.
A2|das|Papier|Papiere|paper|papier|Ich brauche ein Blatt Papier.
A2|die|Seite|Seiten|page; side|page; côté|Öffnet das Buch auf Seite 20.
A2|die|Übung|Übungen|exercise; practice|exercice|Übung macht den Meister.
B1|die|Abteilung|Abteilungen|department|service, département|Sie arbeitet in der Abteilung Marketing.
B1|das|Unternehmen|Unternehmen|company, business|entreprise|Das Unternehmen hat 200 Mitarbeiter.
B1|die|Rente|Renten|pension|retraite|Mein Vater geht nächstes Jahr in Rente.
B1|der|Lohn|Löhne|wage, pay|salaire|Die Löhne sind gestiegen.
B1|die|Fortbildung|Fortbildungen|further training|formation continue|Die Firma bezahlt die Fortbildung.
B1|die|Frist|Fristen|deadline|délai|Die Frist endet am Freitag.
B1|das|Formular|Formulare|form|formulaire|Bitte füllen Sie dieses Formular aus.
B1|die|Unterschrift|Unterschriften|signature|signature|Hier fehlt noch Ihre Unterschrift.
B1|die|Gebühr|Gebühren|fee|frais, taxe|Die Gebühr beträgt 30 Euro.
B1|die|Quittung|Quittungen|receipt|reçu, quittance|Kann ich bitte eine Quittung haben?
A2|die|E-Mail|E-Mails|email|e-mail, courriel|Ich schicke dir die Infos per E-Mail.
A2|das|Passwort|Passwörter|password|mot de passe|Ich habe mein Passwort vergessen.
A2|der|Bildschirm|Bildschirme|screen|écran|Der Bildschirm ist zu dunkel.
A2|die|Tastatur|Tastaturen|keyboard|clavier|Auf der deutschen Tastatur sind Y und Z vertauscht.
A2|der|Drucker|Drucker|printer|imprimante|Der Drucker hat kein Papier mehr.
A2|die|Datei|Dateien|file (computer)|fichier|Ich schicke dir die Datei.
A2|die|Webseite|Webseiten|website, web page|site web, page web|Die Öffnungszeiten stehen auf der Webseite.
B1|das|Ladegerät|Ladegeräte|charger|chargeur|Kannst du mir dein Ladegerät leihen?
B1|der|Akku|Akkus|(rechargeable) battery|batterie|Mein Akku ist fast leer.
B1|das|Gerät|Geräte|device, appliance|appareil|Schalte alle Geräte aus, bevor du gehst.
A2|das|Fieber||fever|fièvre|Das Kind hat hohes Fieber.
A2|der|Husten||cough|toux|Ich habe seit einer Woche Husten.
A2|der|Schnupfen||cold (runny nose)|rhume|Bei Schnupfen trinke ich viel Tee.
A2|die|Grippe|Grippen|flu|grippe|Sie liegt mit Grippe im Bett.
A2|die|Tablette|Tabletten|tablet, pill|comprimé|Nehmen Sie zweimal täglich eine Tablette.
A2|die|Praxis|Praxen|(doctor’s) practice; practice|cabinet; pratique|Die Praxis ist mittwochs geschlossen.
A2|die|Krankenkasse|Krankenkassen|health insurance fund|caisse d’assurance maladie|Die Krankenkasse bezahlt die Behandlung.
A2|die|Verletzung|Verletzungen|injury|blessure|Die Verletzung ist nicht schlimm.
A2|der|Krankenwagen|Krankenwagen|ambulance|ambulance|Ruf sofort einen Krankenwagen!
B1|die|Wunde|Wunden|wound|plaie, blessure|Die Wunde heilt gut.
B1|die|Allergie|Allergien|allergy|allergie|Ich habe eine Allergie gegen Nüsse.
B1|die|Krankmeldung|Krankmeldungen|sick note|arrêt maladie|Ich schicke meinem Chef die Krankmeldung.
A2|die|Zahnbürste|Zahnbürsten|toothbrush|brosse à dents|Ich habe meine Zahnbürste vergessen.
A2|die|Seife|Seifen|soap|savon|Wasch dir die Hände mit Seife.
A2|das|Handtuch|Handtücher|towel|serviette (de bain)|Die Handtücher liegen im Bad.
A1|die|Eltern||parents (plural only)|parents|Meine Eltern wohnen in Köln.
A1|der|Sohn|Söhne|son|fils|Ihr Sohn ist zehn Jahre alt.
A1|die|Tochter|Töchter|daughter|fille|Unsere Tochter studiert in Berlin.
A1|der|Opa|Opas|grandpa|papi, grand-père|Mein Opa erzählt gern Geschichten.
A1|die|Oma|Omas|grandma|mamie, grand-mère|Am Sonntag besuchen wir Oma.
A1|der|Onkel|Onkel|uncle|oncle|Mein Onkel wohnt in Amerika.
A1|die|Tante|Tanten|aunt|tante|Meine Tante backt den besten Kuchen.
A1|das|Baby|Babys|baby|bébé|Das Baby schläft endlich.
A1|der|Junge|Jungen|boy|garçon|Der Junge spielt Fußball.
A1|das|Mädchen|Mädchen|girl|fille|Das Mädchen liest ein Buch.
A2|der|Enkel|Enkel|grandson; grandchild|petit-fils|Sie hat fünf Enkel.
A2|der|Ehemann|Ehemänner|husband|mari|Ihr Ehemann ist Koch.
A2|die|Ehefrau|Ehefrauen|wife|épouse, femme|Seine Ehefrau kommt aus Spanien.
A2|der|Partner|Partner|partner|partenaire, conjoint|Bringen Sie gern Ihren Partner mit.
A2|der|Gast|Gäste|guest|invité, hôte|Heute Abend kommen Gäste.
A2|die|Person|Personen|person|personne|Einen Tisch für vier Personen, bitte.
A2|der|Herr|Herren|gentleman; Mr|monsieur|Herr Müller ist gerade nicht da.
A2|das|Paar|Paare|couple; pair|couple; paire|Die beiden sind seit Jahren ein Paar.
A2|die|Freundschaft|Freundschaften|friendship|amitié|Unsere Freundschaft ist mir sehr wichtig.
B1|die|Kindheit||childhood|enfance|In meiner Kindheit haben wir auf dem Land gewohnt.
B1|die|Jugend||youth|jeunesse|In ihrer Jugend hat sie viel Sport gemacht.
B1|das|Alter||age; old age|âge; vieillesse|Im Alter möchte ich am Meer leben.
B1|der|Rentner|Rentner|pensioner|retraité|Als Rentner hat er endlich Zeit zum Reisen.
B1|die|Generation|Generationen|generation|génération|Drei Generationen wohnen in diesem Haus.
A1|der|Montag|Montage|Monday|lundi|Am Montag fange ich einen neuen Job an.
A1|der|Dienstag|Dienstage|Tuesday|mardi|Dienstags habe ich Deutschkurs.
A1|der|Mittwoch|Mittwoche|Wednesday|mercredi|Am Mittwoch ist die Praxis geschlossen.
A1|der|Donnerstag|Donnerstage|Thursday|jeudi|Wir treffen uns am Donnerstag.
A1|der|Freitag|Freitage|Friday|vendredi|Freitags arbeite ich nur bis zwölf.
A1|der|Samstag|Samstage|Saturday|samedi|Am Samstag gehen wir auf den Markt.
A1|der|Sonntag|Sonntage|Sunday|dimanche|Am Sonntag sind die Geschäfte zu.
A1|der|Frühling|Frühlinge|spring|printemps|Im Frühling blühen die Bäume.
A1|der|Sommer|Sommer|summer|été|Im Sommer fahren wir ans Meer.
A1|der|Herbst|Herbste|autumn|automne|Im Herbst werden die Blätter bunt.
A1|der|Winter|Winter|winter|hiver|Der Winter war dieses Jahr sehr kalt.
A1|die|Sekunde|Sekunden|second|seconde|Warte eine Sekunde!
A1|der|Vormittag|Vormittage|morning (before noon)|matinée|Am Vormittag bin ich im Büro.
A1|der|Nachmittag|Nachmittage|afternoon|après-midi|Am Nachmittag gehen wir spazieren.
A1|der|Mittag|Mittage|midday, noon|midi|Zu Mittag essen wir in der Kantine.
A2|die|Mitternacht||midnight|minuit|Um Mitternacht gibt es ein Feuerwerk.
A2|das|Datum|Daten|date|date|Welches Datum haben wir heute?
A2|der|Kalender|Kalender|calendar|calendrier, agenda|Ich schreibe den Termin in meinen Kalender.
A2|das|Jahrhundert|Jahrhunderte|century|siècle|Die Kirche ist aus dem 12. Jahrhundert.
A2|der|Moment|Momente|moment|moment|Einen Moment, bitte!
A2|der|Augenblick|Augenblicke|moment, instant|instant|Im Augenblick habe ich keine Zeit.
A2|die|Uhrzeit|Uhrzeiten|time (on the clock)|heure|Um welche Uhrzeit beginnt der Film?
A1|der|Mond|Monde|moon|lune|Heute Nacht ist Vollmond.
A1|der|Stern|Sterne|star|étoile|Auf dem Land sieht man viele Sterne.
A1|der|Wind|Winde|wind|vent|Der Wind ist heute sehr stark.
A1|die|Wolke|Wolken|cloud|nuage|Am Himmel ist keine Wolke.
A1|der|See|Seen|lake|lac|Im Sommer schwimmen wir im See.
A1|der|Fluss|Flüsse|river|fleuve, rivière|Der Rhein ist ein langer Fluss.
A2|der|Strand|Strände|beach|plage|Wir liegen den ganzen Tag am Strand.
A2|die|Insel|Inseln|island|île|Rügen ist die größte Insel Deutschlands.
A2|das|Feld|Felder|field|champ|Auf dem Feld wächst Weizen.
A2|die|Wiese|Wiesen|meadow|pré, prairie|Die Kühe stehen auf der Wiese.
A2|der|Stein|Steine|stone|pierre|Das Haus ist aus Stein.
A2|das|Gras|Gräser|grass|herbe|Das Gras ist noch nass.
A2|der|Vogel|Vögel|bird|oiseau|Die Vögel singen schon früh am Morgen.
A2|das|Pferd|Pferde|horse|cheval|Meine Schwester reitet gern auf Pferden.
A2|die|Kuh|Kühe|cow|vache|Die Kuh gibt Milch.
A2|die|Luft|Lüfte|air|air|Lass uns frische Luft schnappen.
A2|die|Temperatur|Temperaturen|temperature|température|Morgen steigen die Temperaturen auf 30 Grad.
A2|der|Grad|Grade|degree|degré|Draußen sind es minus fünf Grad.
A2|der|Nebel|Nebel|fog|brouillard|Bei Nebel muss man langsam fahren.
B1|die|Natur||nature|nature|Am Wochenende bin ich gern in der Natur.
B1|die|Landschaft|Landschaften|landscape|paysage|Die Landschaft in Bayern ist wunderschön.
B1|die|Pflanze|Pflanzen|plant|plante|Gießt du bitte meine Pflanzen?
B1|die|Küste|Küsten|coast|côte|Wir machen Urlaub an der Küste.
B1|der|Sturm|Stürme|storm|tempête|Der Sturm hat viele Bäume umgeworfen.
B1|die|Hitze||heat|chaleur|Bei dieser Hitze kann ich nicht schlafen.
B1|die|Kälte||cold|froid|Die Kälte macht mir nichts aus.
A1|der|Laden|Läden|shop|magasin, boutique|Der kleine Laden an der Ecke hat bis 22 Uhr auf.
A1|das|Geschäft|Geschäfte|shop; business, deal|magasin; affaire|Die Geschäfte schließen um 20 Uhr.
A1|der|Euro|Euro|euro|euro|Das kostet nur fünf Euro.
A2|das|Bargeld||cash|argent liquide|Ich habe kein Bargeld dabei.
A2|die|Kreditkarte|Kreditkarten|credit card|carte de crédit|Kann ich mit Kreditkarte zahlen?
A2|die|Karte|Karten|card; map; ticket; menu|carte; billet|Hast du schon Karten für das Konzert?
A2|das|Sonderangebot|Sonderangebote|special offer|promotion, offre spéciale|Der Käse ist im Sonderangebot.
A2|der|Rabatt|Rabatte|discount|remise, rabais|Studenten bekommen zehn Prozent Rabatt.
A2|die|Tüte|Tüten|(plastic or paper) bag|sac (plastique)|Brauchen Sie eine Tüte?
A2|der|Einkauf|Einkäufe|purchase; shopping|achat; courses|Kannst du mir mit den Einkäufen helfen?
B1|die|Ware|Waren|goods, merchandise|marchandise|Die Ware wird morgen geliefert.
B1|die|Lieferung|Lieferungen|delivery|livraison|Die Lieferung ist kostenlos.
B1|die|Bestellung|Bestellungen|order|commande|Ihre Bestellung ist unterwegs.
B1|die|Garantie|Garantien|guarantee, warranty|garantie|Das Handy hat zwei Jahre Garantie.
B1|die|Überweisung|Überweisungen|bank transfer; referral|virement; ordonnance pour un spécialiste|Die Überweisung dauert einen Tag.
B1|der|Geldautomat|Geldautomaten|cash machine|distributeur de billets|Wo ist der nächste Geldautomat?
A1|das|Telefon|Telefone|telephone|téléphone|Das Telefon klingelt.
A1|die|Musik||music|musique|Welche Musik hörst du gern?
A1|das|Lied|Lieder|song|chanson|Das Lied habe ich schon tausendmal gehört.
A1|der|Film|Filme|film|film|Der Film war wirklich spannend.
A1|das|Foto|Fotos|photo|photo|Kannst du ein Foto von uns machen?
A1|das|Bild|Bilder|picture|image, tableau|Das Bild hängt im Wohnzimmer.
A1|das|Fest|Feste|celebration, party, festival|fête|Wir feiern ein großes Fest.
A2|die|Einladung|Einladungen|invitation|invitation|Danke für die Einladung!
A2|das|Konzert|Konzerte|concert|concert|Das Konzert war ausverkauft.
A2|das|Instrument|Instrumente|instrument|instrument|Spielst du ein Instrument?
A2|die|Gitarre|Gitarren|guitar|guitare|Er spielt seit zehn Jahren Gitarre.
A2|das|Klavier|Klaviere|piano|piano|Meine Tochter lernt Klavier.
A2|der|Roman|Romane|novel|roman|Ich lese gerade einen spannenden Roman.
A2|die|Zeitschrift|Zeitschriften|magazine|magazine, revue|Beim Arzt lese ich die Zeitschriften.
A2|die|Sendung|Sendungen|programme, broadcast; shipment|émission; envoi|Die Sendung läuft jeden Sonntag.
A2|das|Programm|Programme|programme|programme|Was läuft heute im Programm?
A2|der|Witz|Witze|joke|blague|Er erzählt gern Witze.
A2|das|Gespräch|Gespräche|conversation|conversation, entretien|Wir hatten ein langes Gespräch.
B1|das|Abenteuer|Abenteuer|adventure|aventure|Die Reise war ein echtes Abenteuer.
B1|die|Erholung||rest, recovery|repos|Nach der Prüfung brauche ich Erholung.
B1|der|Spaziergang|Spaziergänge|walk|promenade|Nach dem Essen machen wir einen Spaziergang.
B1|das|Ereignis|Ereignisse|event|événement|Die Hochzeit war das Ereignis des Jahres.
B1|die|Werbung||advertising; advert|publicité|Im Fernsehen kommt zu viel Werbung.
A2|die|Freude|Freuden|joy|joie|Das Geschenk hat mir große Freude gemacht.
A2|die|Wut||anger, rage|colère, rage|Er hat vor Wut die Tür zugeknallt.
A2|die|Hoffnung|Hoffnungen|hope|espoir|Ich habe die Hoffnung noch nicht aufgegeben.
A2|die|Ruhe||quiet, calm|calme, tranquillité|Ich brauche jetzt meine Ruhe.
A2|der|Stress||stress|stress|Vor Weihnachten habe ich immer Stress.
A2|die|Laune|Launen|mood|humeur|Heute hat der Chef gute Laune.
A2|der|Mut||courage|courage|Es braucht Mut, Nein zu sagen.
A2|die|Lust||desire, wanting to|envie|Ich habe keine Lust zu kochen.
A2|die|Ahnung|Ahnungen|idea, notion; hunch|idée; pressentiment|Keine Ahnung, wo er ist.
B1|die|Enttäuschung|Enttäuschungen|disappointment|déception|Das Ergebnis war eine große Enttäuschung.
B1|die|Überraschung|Überraschungen|surprise|surprise|Was für eine Überraschung!
B1|die|Einsamkeit||loneliness|solitude|Viele alte Menschen leiden unter Einsamkeit.
B1|die|Wahrheit|Wahrheiten|truth|vérité|Sag mir bitte die Wahrheit.
B1|die|Lüge|Lügen|lie|mensonge|Das ist eine Lüge!
B1|der|Fehler|Fehler|mistake|erreur, faute|Jeder macht mal Fehler.
B1|der|Traum|Träume|dream|rêve|Mein Traum ist ein Haus am Meer.
B1|die|Erinnerung|Erinnerungen|memory; reminder|souvenir; rappel|Ich habe schöne Erinnerungen an diese Zeit.
B1|der|Gedanke|Gedanken|thought|pensée|Der Gedanke daran macht mich nervös.
B1|die|Ansicht|Ansichten|view, opinion|avis, opinion|Ich bin da anderer Ansicht.
B1|der|Rat||advice|conseil|Kannst du mir einen Rat geben?
B1|die|Bitte|Bitten|request|demande, prière|Ich habe eine Bitte an dich.
B1|das|Ding|Dinge|thing|chose|Das ist nicht mein Ding.
A2|die|Sache|Sachen|thing, matter|chose, affaire|Pack deine Sachen, wir fahren!
A2|der|Teil|Teile|part|partie|Der erste Teil des Films war besser.
A2|die|Art|Arten|kind, sort; way|sorte; manière|Das ist eine Art Suppe.
A2|die|Hälfte|Hälften|half|moitié|Die Hälfte der Klasse ist krank.
A2|die|Mitte|Mitten|middle|milieu|Der Tisch steht in der Mitte.
A2|der|Rest|Reste|rest, remainder; leftovers|reste|Den Rest essen wir morgen.
A2|die|Zahl|Zahlen|number, figure|nombre, chiffre|Die Zahlen sind besser als letztes Jahr.
A2|die|Nummer|Nummern|number (phone, house…)|numéro|Gibst du mir deine Nummer?
A2|das|Stück|Stücke|piece; play|morceau; pièce|Möchtest du noch ein Stück Kuchen?
A2|das|Mal|Male|time (occurrence)|fois|Das erste Mal war ich sehr nervös.
A2|die|Menge|Mengen|amount; crowd|quantité; foule|Er hat eine Menge Arbeit.
B1|der|Vegetarier|Vegetarier|vegetarian|végétarien|Seit einem Jahr ist er Vegetarier.
B1|die|Gewalt||violence; force|violence; force|Gewalt ist keine Lösung.
B1|der|Krieg|Kriege|war|guerre|Der Krieg dauerte sechs Jahre.
B1|der|Frieden||peace|paix|Alle wünschen sich Frieden.
B1|die|Religion|Religionen|religion|religion|In der Schule gibt es Religionsunterricht.
B1|die|Politik||politics; policy|politique|Sie interessiert sich sehr für Politik."""

VERBS = """A1|putzen||||h|to clean|nettoyer|Am Samstag putzen wir die Wohnung.
A1|duschen||||h|to shower|se doucher|Ich dusche morgens immer kalt.
A1|holen||||h|to fetch, to get|aller chercher|Ich hole schnell Brot.
A1|legen||||h|to lay, to put (flat)|poser (à plat)|Leg das Buch auf den Tisch.
A1|stellen||||h|to put, to place (upright)|poser (debout), mettre|Stell die Flasche in den Kühlschrank.
A1|hängen||||h|to hang (up)|accrocher|Ich hänge das Bild an die Wand.
A1|rennen||rannte|gerannt|s|to run, to race|courir|Er ist zum Bus gerannt.
A1|springen||sprang|gesprungen|s|to jump|sauter|Die Kinder springen ins Wasser.
A1|fallen|fällt|fiel|gefallen|s|to fall|tomber|Das Glas ist auf den Boden gefallen.
A1|malen||||h|to paint|peindre|Meine Tochter malt gern.
A1|zeichnen||||h|to draw|dessiner|Kannst du mir den Weg zeichnen?
A1|rechnen||||h|to calculate|calculer|Ich kann nicht gut im Kopf rechnen.
A1|zählen||||h|to count|compter|Das Kind zählt bis zehn.
A1|buchstabieren||||h|to spell|épeler|Können Sie Ihren Namen bitte buchstabieren?
A1|telefonieren||||h|to phone|téléphoner|Ich telefoniere jeden Sonntag mit meiner Mutter.
A1|studieren||||h|to study (at university)|faire des études|Sie studiert Medizin in Leipzig.
A1|funktionieren||||h|to work, to function|fonctionner, marcher|Das Internet funktioniert nicht.
A1|frühstücken||||h|to have breakfast|prendre le petit-déjeuner|Wir frühstücken um acht.
A1|regnen||||h|to rain|pleuvoir|Es regnet schon den ganzen Tag.
A1|schneien||||h|to snow|neiger|Im Januar hat es viel geschneit.
A1|packen||||h|to pack|faire (ses bagages), emballer|Hast du schon deinen Koffer gepackt?
A1|lächeln||||h|to smile|sourire|Sie lächelt immer so freundlich.
A1|weinen||||h|to cry|pleurer|Das Baby weint.
A1|küssen||||h|to kiss|embrasser|Er küsst sie zum Abschied.
A1|auf+machen||||h|to open|ouvrir|Mach bitte das Fenster auf.
A1|an+machen||||h|to switch on|allumer|Kannst du das Licht anmachen?
A1|aus+machen||||h|to switch off; to arrange|éteindre; convenir de|Mach bitte den Fernseher aus.
A1|mit+nehmen|nimmt|nahm|mitgenommen|h|to take along|emporter, emmener|Nimm einen Regenschirm mit!
A1|weg+gehen||ging|weggegangen|s|to go away, to leave|partir, s’en aller|Geh nicht weg, ich bin gleich zurück.
A1|an+sehen|sieht|sah|angesehen|h|to look at|regarder|Sieh mich an!
A2|ein+packen||||h|to pack, to wrap|emballer|Soll ich das Geschenk einpacken?
A2|umarmen||umarmte|umarmt|h|to hug|serrer dans ses bras|Sie umarmt ihre Mutter.
A2|sterben|stirbt|starb|gestorben|s|to die|mourir|Ihr Großvater ist letztes Jahr gestorben.
A2|aus+ziehen||zog|ausgezogen|s|to move out; to take off|déménager; enlever (vêtement)|Mein Sohn ist letzten Monat ausgezogen.
A2|ein+ziehen||zog|eingezogen|s|to move in|emménager|Wir ziehen am Ersten ein.
A2|bauen||||h|to build|construire|Sie bauen ein Haus auf dem Land.
A2|schicken||||h|to send|envoyer|Ich schicke dir eine Nachricht.
A2|schneiden||schnitt|geschnitten|h|to cut|couper|Schneidest du bitte das Brot?
A2|backen|backt|backte|gebacken|h|to bake|faire cuire au four, pâtisser|Am Wochenende backe ich einen Kuchen.
A2|braten|brät|briet|gebraten|h|to fry, to roast|faire frire, rôtir|Er brät das Fleisch in der Pfanne.
A2|mischen||||h|to mix|mélanger|Misch das Mehl mit den Eiern.
A2|probieren||||h|to try, to taste|goûter, essayer|Probier mal den Kuchen!
A2|schieben||schob|geschoben|h|to push|pousser|Er schiebt das Fahrrad den Berg hinauf.
A2|ziehen||zog|gezogen|h|to pull; to move (s)|tirer; déménager|Du musst an der Tür ziehen, nicht drücken.
A2|drücken||||h|to press, to push|appuyer, pousser|Drück auf den Knopf.
A2|heben||hob|gehoben|h|to lift|lever, soulever|Der Koffer ist zu schwer, ich kann ihn nicht heben.
A2|werfen|wirft|warf|geworfen|h|to throw|jeter, lancer|Wirf den Ball zu mir!
A2|fangen|fängt|fing|gefangen|h|to catch|attraper|Der Hund fängt den Ball.
A2|halten|hält|hielt|gehalten|h|to hold; to stop|tenir; s’arrêter|Hältst du mal kurz meine Tasche?
A2|an+halten|hält|hielt|angehalten|h|to stop|s’arrêter, arrêter|Der Bus hält hier nicht an.
A2|parken||||h|to park|se garer|Hier darf man nicht parken.
A2|tanken||||h|to fill up (with fuel)|faire le plein|Ich muss noch tanken.
A2|landen||||s|to land|atterrir|Das Flugzeug ist pünktlich gelandet.
A2|fehlen||||h|to be missing; to be absent|manquer|Mir fehlen noch zwei Euro.
A2|passen||||h|to fit; to suit|aller (bien), convenir|Die Hose passt mir nicht mehr.
A2|klingeln||||h|to ring|sonner|Es hat an der Tür geklingelt.
A2|klopfen||||h|to knock|frapper|Jemand klopft an die Tür.
A2|schreien||schrie|geschrien|h|to scream, to shout|crier|Warum schreist du so?
A2|lügen||log|gelogen|h|to lie (tell a lie)|mentir|Du lügst doch!
A2|danken||||h|to thank|remercier|Ich danke dir für deine Hilfe.
A2|gratulieren||||h|to congratulate|féliciter|Wir gratulieren dir zum Geburtstag!
A2|grüßen||||h|to greet, to say hello|saluer|Grüß deine Eltern von mir!
A2|begrüßen||begrüßte|begrüßt|h|to welcome, to greet|accueillir, saluer|Der Chef begrüßt die neuen Kollegen.
A2|sich verabschieden||verabschiedete|verabschiedet|h|to say goodbye|dire au revoir, prendre congé|Wir haben uns am Bahnhof verabschiedet.
A2|kennen+lernen||||h|to get to know, to meet|faire la connaissance de|Wo habt ihr euch kennengelernt?
A2|auf+passen||||h|to pay attention; to look after|faire attention; surveiller|Pass auf, das ist heiß!
A2|auf+wachen||||s|to wake up|se réveiller|Ich bin um fünf Uhr aufgewacht.
A2|zurück+rufen||rief|zurückgerufen|h|to call back|rappeler|Ich rufe dich später zurück.
A2|ab+waschen|wäscht|wusch|abgewaschen|h|to wash up|faire la vaisselle|Wer wäscht heute ab?
A2|ab+trocknen||||h|to dry (the dishes)|essuyer|Ich wasche ab, und du trocknest ab.
A2|auf+hängen||||h|to hang up|accrocher, étendre|Kannst du die Wäsche aufhängen?
A2|ab+schließen||schloss|abgeschlossen|h|to lock; to complete|fermer à clé; terminer|Hast du die Tür abgeschlossen?
A2|auf+schreiben||schrieb|aufgeschrieben|h|to write down|noter|Ich schreibe mir deine Adresse auf.
A2|vor+lesen|liest|las|vorgelesen|h|to read aloud|lire à haute voix|Papa liest den Kindern eine Geschichte vor.
A2|nach+schlagen|schlägt|schlug|nachgeschlagen|h|to look up|chercher (dans un livre)|Ich schlage das Wort im Wörterbuch nach.
A2|aus+leihen||lieh|ausgeliehen|h|to borrow; to lend|emprunter; prêter|Ich habe mir ein Buch ausgeliehen.
A2|zurück+geben|gibt|gab|zurückgegeben|h|to give back|rendre|Gib mir bitte mein Buch zurück.
A2|los+fahren|fährt|fuhr|losgefahren|s|to set off (driving)|partir, démarrer|Wann fahren wir los?
A2|weg+fahren|fährt|fuhr|weggefahren|s|to go away (by vehicle)|partir (en voyage)|Wir fahren über Ostern weg.
A2|vorbei+kommen||kam|vorbeigekommen|s|to drop by|passer (voir)|Komm doch heute Abend vorbei!
A2|mit+machen||||h|to join in|participer|Machst du beim Spiel mit?
A2|zu+sehen|sieht|sah|zugesehen|h|to watch|regarder, observer|Ich sehe den Kindern beim Spielen zu.
A2|dauern||||h|to last, to take (time)|durer|Wie lange dauert der Flug?
A2|sich langweilen||||h|to be bored|s’ennuyer|Im Unterricht langweilt er sich.
A2|sich erholen||erholte|erholt|h|to recover, to relax|se reposer, se remettre|Im Urlaub habe ich mich gut erholt.
A2|sich irren||||h|to be wrong|se tromper|Da irrst du dich.
A2|sich bedanken||bedankte|bedankt|h|to say thank you|remercier|Ich möchte mich für alles bedanken.
A2|sich entschuldigen||entschuldigte|entschuldigt|h|to apologise|s’excuser|Er hat sich bei mir entschuldigt.
A2|sich wundern||||h|to be surprised, to wonder|s’étonner|Ich wundere mich über gar nichts mehr.
A2|sich streiten||stritt|gestritten|h|to argue|se disputer|Die Kinder streiten sich ständig.
B1|beantragen||beantragte|beantragt|h|to apply for|demander (officiellement)|Ich habe ein Visum beantragt.
B1|bestätigen||bestätigte|bestätigt|h|to confirm|confirmer|Bitte bestätigen Sie den Termin.
B1|reservieren||||h|to reserve, to book|réserver|Ich habe einen Tisch für acht Uhr reserviert.
B1|buchen||||h|to book|réserver|Wir haben den Flug schon gebucht.
B1|stornieren||||h|to cancel (a booking)|annuler|Kann ich die Reise noch stornieren?
B1|kontrollieren||||h|to check, to inspect|contrôler|Im Zug werden die Fahrkarten kontrolliert.
B1|prüfen||||h|to check, to test|vérifier, examiner|Bitte prüfen Sie Ihre Daten.
B1|schaffen||||h|to manage, to make it|réussir, y arriver|Wir schaffen das!
B1|benötigen||benötigte|benötigt|h|to need, to require|avoir besoin de|Für den Antrag benötigen Sie einen Ausweis.
B1|besitzen||besaß|besessen|h|to own|posséder|Er besitzt zwei Häuser.
B1|gründen||||h|to found, to set up|fonder, créer|Sie hat eine eigene Firma gegründet.
B1|leiten||||h|to lead, to manage|diriger|Sie leitet das Projekt.
B1|führen||||h|to lead; to run|mener, conduire; diriger|Der Weg führt durch den Wald.
B1|retten||||h|to save, to rescue|sauver|Die Feuerwehr hat die Katze gerettet.
B1|schützen||||h|to protect|protéger|Die Creme schützt vor der Sonne.
B1|pflegen||||h|to look after, to care for|soigner, entretenir|Sie pflegt ihre kranke Mutter.
B1|behandeln||behandelte|behandelt|h|to treat|traiter, soigner|Der Arzt behandelt die Wunde.
B1|husten||||h|to cough|tousser|Er hustet die ganze Nacht.
B1|niesen||||h|to sneeze|éternuer|Gesundheit! Du hast geniest.
B1|sich verletzen||verletzte|verletzt|h|to hurt oneself|se blesser|Ich habe mich beim Sport verletzt.
B1|bluten||||h|to bleed|saigner|Deine Nase blutet!
B1|atmen||||h|to breathe|respirer|Atmen Sie tief ein.
B1|schwitzen||||h|to sweat|transpirer|Bei der Hitze schwitze ich sehr.
B1|frieren||fror|gefroren|h|to be cold, to freeze|avoir froid, geler|Ich friere, mach bitte die Heizung an.
B1|sammeln||||h|to collect|collectionner, ramasser|Er sammelt Briefmarken.
B1|ändern||||h|to change|changer, modifier|Wir müssen den Plan ändern.
B1|wechseln||||h|to change, to exchange|changer|Kannst du mir 20 Euro wechseln?
B1|tauschen||||h|to swap|échanger|Wollen wir die Plätze tauschen?
B1|teilen||||h|to share; to divide|partager; diviser|Wir teilen uns die Pizza.
B1|drucken||||h|to print|imprimer|Ich muss das Ticket noch drucken.
B1|speichern||||h|to save (data)|enregistrer|Hast du die Datei gespeichert?
B1|löschen||||h|to delete; to put out (fire)|effacer, supprimer; éteindre|Ich habe die Nachricht aus Versehen gelöscht.
B1|herunter+laden|lädt|lud|heruntergeladen|h|to download|télécharger|Die App kann man kostenlos herunterladen.
B1|hoch+laden|lädt|lud|hochgeladen|h|to upload|téléverser, mettre en ligne|Sie hat die Fotos hochgeladen.
B1|auf+laden|lädt|lud|aufgeladen|h|to charge (a battery)|recharger|Ich muss mein Handy aufladen.
B1|ein+geben|gibt|gab|eingegeben|h|to enter (data)|saisir, entrer|Geben Sie Ihre PIN ein.
B1|ein+schalten||||h|to switch on|allumer|Schalte bitte den Computer ein.
B1|aus+schalten||||h|to switch off|éteindre|Schalten Sie Ihr Handy aus.
B1|erfinden||erfand|erfunden|h|to invent|inventer|Wer hat das Telefon erfunden?
B1|entdecken||entdeckte|entdeckt|h|to discover|découvrir|Im Urlaub haben wir ein tolles Restaurant entdeckt.
B1|beobachten||beobachtete|beobachtet|h|to observe, to watch|observer|Ich beobachte gern die Vögel.
B1|bemerken||bemerkte|bemerkt|h|to notice|remarquer|Hast du etwas bemerkt?
B1|erkennen||erkannte|erkannt|h|to recognise|reconnaître|Ich habe dich fast nicht erkannt!
B1|vermuten||vermutete|vermutet|h|to suspect, to assume|supposer|Ich vermute, dass er krank ist.
B1|hoffen||||h|to hope|espérer|Ich hoffe, es geht dir gut.
B1|befürchten||befürchtete|befürchtet|h|to fear|craindre|Ich befürchte, wir kommen zu spät.
B1|loben||||h|to praise|féliciter, louer|Die Lehrerin lobt die Schüler.
B1|kritisieren||||h|to criticise|critiquer|Er kritisiert immer alles.
B1|sich wehren||||h|to defend oneself|se défendre|Du musst dich wehren!
B1|gießen||goss|gegossen|h|to water; to pour|arroser; verser|Ich gieße jeden Abend die Blumen.
B1|wiegen||wog|gewogen|h|to weigh|peser|Das Paket wiegt zwei Kilo.
B1|messen|misst|maß|gemessen|h|to measure|mesurer|Die Ärztin misst das Fieber.
B1|sich verspäten||verspätete|verspätet|h|to be late|être en retard|Der Zug hat sich um zehn Minuten verspätet.
B1|verpassen||verpasste|verpasst|h|to miss|rater, manquer|Ich habe den Bus verpasst.
B1|erwischen||erwischte|erwischt|h|to catch|attraper, choper|Wir haben den letzten Zug gerade noch erwischt.
B1|ab+biegen||bog|abgebogen|s|to turn (off)|tourner|An der Ampel biegen Sie links ab.
B1|überqueren||überquerte|überquert|h|to cross|traverser|Überqueren Sie die Straße nur bei Grün.
B1|aus+wandern||||s|to emigrate|émigrer|Ihre Großeltern sind nach Kanada ausgewandert.
B1|sich bewegen||||h|to move; to exercise|bouger|Du musst dich mehr bewegen.
B1|trainieren||||h|to train, to practise|s’entraîner|Er trainiert dreimal pro Woche.
B1|klettern||||s|to climb|grimper, escalader|Die Kinder klettern auf den Baum.
B1|fotografieren||||h|to photograph|photographier|Darf man hier fotografieren?
B1|sich verlaufen|verläuft|verlief|verlaufen|h|to get lost (on foot)|se perdre|Wir haben uns im Wald verlaufen.
B1|auf+wachsen|wächst|wuchs|aufgewachsen|s|to grow up|grandir|Ich bin auf dem Land aufgewachsen.
B1|wachsen|wächst|wuchs|gewachsen|s|to grow|pousser, grandir|Der Junge ist sehr gewachsen.
B1|schweigen||schwieg|geschwiegen|h|to be silent|se taire|Er hat die ganze Zeit geschwiegen.
B1|vertrauen||vertraute|vertraut|h|to trust|faire confiance|Ich vertraue dir.
B1|verraten|verrät|verriet|verraten|h|to give away; to betray|révéler; trahir|Verrat ihm nicht die Überraschung!
B1|sich beruhigen||beruhigte|beruhigt|h|to calm down|se calmer|Beruhig dich doch!
B1|sich auf+regen||||h|to get worked up|s’énerver|Reg dich nicht so auf!
B1|sich ab+melden||||h|to deregister, to log off|se désinscrire, se déconnecter|Vor dem Umzug muss man sich abmelden."""

ADJECTIVES = """A1|hässlich|ugly|laid, moche|Das Hemd finde ich hässlich.
A1|einfach|simple, easy|simple, facile|Die Aufgabe ist ganz einfach.
A1|schwierig|difficult|difficile|Deutsch ist nicht so schwierig.
A1|heiß|hot|chaud, brûlant|Vorsicht, der Kaffee ist heiß!
A1|frei|free; vacant|libre|Ist der Platz noch frei?
A1|offen|open|ouvert|Die Tür ist offen.
A1|geschlossen|closed|fermé|Sonntags ist die Bäckerei geschlossen.
A1|dick|thick; fat|épais; gros|Das Buch ist sehr dick.
A1|dünn|thin|mince|Die Wände sind zu dünn.
A1|hoch|high, tall|haut|Der Berg ist 3000 Meter hoch.
A1|lecker|tasty, delicious|délicieux, bon|Die Suppe ist lecker!
A1|rot|red|rouge|Sie hat ein rotes Auto.
A1|blau|blue|bleu|Der Himmel ist blau.
A1|grün|green|vert|Die Ampel ist grün.
A1|gelb|yellow|jaune|Die Bananen sind schon gelb.
A1|schwarz|black|noir|Ich trinke den Kaffee schwarz.
A1|weiß|white|blanc|Im Winter ist alles weiß.
A1|grau|grey|gris|Der Himmel ist grau.
A1|braun|brown|brun, marron|Sie hat braune Augen.
A1|lieb|kind, dear, sweet|gentil, cher|Das ist lieb von dir!
A1|kaputt|broken|cassé, en panne|Mein Handy ist kaputt.
A1|bunt|colourful|coloré|Die Kinder malen bunte Bilder.
A2|genau|exact, precise|exact, précis|Weißt du die genaue Uhrzeit?
A2|ernst|serious|sérieux|Das ist ein ernstes Problem.
A2|fröhlich|cheerful|joyeux, gai|Sie ist immer fröhlich.
A2|mutig|brave|courageux|Das war sehr mutig von dir.
A2|besetzt|taken, occupied; engaged|occupé|Die Toilette ist besetzt.
A2|schlank|slim|mince|Er ist groß und schlank.
A2|tief|deep|profond|Der See ist sehr tief.
A2|breit|wide|large|Die Straße ist sehr breit.
A2|schmal|narrow|étroit|Der Weg ist schmal.
A2|weit|far; wide|loin; large|Wie weit ist es bis zum Bahnhof?
A2|nah|near, close|proche|Die Schule ist ganz nah.
A2|eng|tight; narrow|serré, étroit|Die Jeans ist mir zu eng.
A2|rund|round|rond|Wir haben einen runden Tisch.
A2|gerade|straight; even|droit; pair|Zeichne eine gerade Linie.
A2|leise|quiet, soft|doux, bas (son)|Sprich bitte leise, das Baby schläft.
A2|still|quiet, still|calme, silencieux|Plötzlich war es ganz still.
A2|frisch|fresh|frais|Das Brot ist ganz frisch.
A2|salzig|salty|salé|Die Suppe ist zu salzig.
A2|bitter|bitter|amer|Der Kaffee ist sehr bitter.
A2|kühl|cool|frais|Abends wird es kühl.
A2|sonnig|sunny|ensoleillé|Morgen wird es sonnig.
A2|wütend|angry|furieux, en colère|Warum bist du so wütend?
A2|nervös|nervous|nerveux|Vor der Prüfung bin ich nervös.
A2|verheiratet|married|marié|Seit wann bist du verheiratet?
A2|geschieden|divorced|divorcé|Meine Eltern sind geschieden.
A2|wach|awake|éveillé, réveillé|Bist du schon wach?
A2|berühmt|famous|célèbre|Er ist ein berühmter Schauspieler.
A2|reich|rich|riche|Er ist mit seiner Firma reich geworden.
A2|arm|poor|pauvre|Die Familie ist sehr arm.
A2|stark|strong|fort|Der Kaffee ist mir zu stark.
A2|schwach|weak|faible|Nach der Grippe bin ich noch schwach.
A2|sympathisch|likeable, nice|sympathique|Dein neuer Kollege ist sehr sympathisch.
A2|praktisch|practical, handy|pratique|Die Tasche ist sehr praktisch.
A2|modern|modern|moderne|Die Küche ist ganz modern.
A2|normal|normal|normal|Das ist ganz normal.
A2|typisch|typical|typique|Das ist typisch deutsch!
A2|toll|great|super, génial|Das Konzert war toll!
A2|schrecklich|terrible|terrible, affreux|Das Wetter ist schrecklich.
A2|wunderbar|wonderful|merveilleux|Was für ein wunderbarer Tag!
A2|angenehm|pleasant|agréable|Die Temperatur ist sehr angenehm.
A2|kompliziert|complicated|compliqué|Die Anleitung ist zu kompliziert.
A2|klar|clear|clair|Ist das klar?
A2|sportlich|sporty, athletic|sportif|Sie ist sehr sportlich.
A2|gleich|same, equal|même, égal|Wir haben das gleiche Handy.
A2|halb|half|demi|Ich nehme ein halbes Kilo Tomaten.
A2|beliebt|popular|apprécié, populaire|Der Lehrer ist bei allen beliebt.
A2|beschäftigt|busy|occupé|Ich bin gerade sehr beschäftigt.
A2|dringend|urgent|urgent|Ich muss dich dringend sprechen.
A2|eilig|hurried, urgent|pressé, urgent|Ich habe es eilig.
A2|bereit|ready|prêt|Bist du bereit?
A2|allein|alone|seul|Ich wohne allein.
A2|fremd|foreign, strange; unfamiliar|étranger, inconnu|Ich bin auch fremd hier.
A2|natürlich|natural|naturel|Sie ist ganz natürlich geblieben.
A2|perfekt|perfect|parfait|Dein Deutsch ist fast perfekt.
A2|tot|dead|mort|Die Pflanze ist leider tot.
A2|lebendig|alive, lively|vivant|Die Altstadt ist sehr lebendig.
B1|gemein|mean, nasty|méchant|Das war echt gemein von dir.
B1|entspannt|relaxed|détendu|Im Urlaub bin ich ganz entspannt.
B1|gestresst|stressed|stressé|Vor den Prüfungen sind alle gestresst.
B1|aufgeregt|excited; nervous|excité; nerveux|Die Kinder sind vor Weihnachten ganz aufgeregt.
B1|verliebt|in love|amoureux|Sie ist total verliebt.
B1|schwanger|pregnant|enceinte|Sie ist im fünften Monat schwanger.
B1|frech|cheeky|insolent, effronté|Sei nicht so frech!
B1|schüchtern|shy|timide|Am Anfang war er sehr schüchtern.
B1|treu|loyal, faithful|fidèle|Der Hund ist seinem Herrn treu.
B1|intelligent|intelligent|intelligent|Sie ist sehr intelligent.
B1|kreativ|creative|créatif|Für den Job muss man kreativ sein.
B1|altmodisch|old-fashioned|démodé|Die Möbel sind ein bisschen altmodisch.
B1|seltsam|strange, odd|étrange, bizarre|Das ist ein seltsames Gefühl.
B1|echt|real, genuine|vrai, authentique|Ist das echtes Gold?
B1|künstlich|artificial|artificiel|Das schmeckt sehr künstlich.
B1|feucht|damp, moist|humide|Die Wäsche ist noch feucht.
B1|mild|mild|doux|Der Winter war sehr mild.
B1|verfügbar|available|disponible|Das Produkt ist leider nicht mehr verfügbar.
B1|gültig|valid|valable|Ihr Ausweis ist nicht mehr gültig.
B1|fair|fair|juste, équitable|Das ist nicht fair!
B1|nützlich|useful|utile|Das Wörterbuch ist sehr nützlich.
B1|persönlich|personal; in person|personnel; en personne|Ich möchte ihn persönlich kennenlernen.
B1|gerecht|fair, just|juste|Das Urteil ist gerecht.
B1|streng|strict|sévère, strict|Unsere Lehrerin ist sehr streng.
B1|locker|loose; relaxed, easy-going|desserré; décontracté|Bei uns im Büro ist alles ganz locker.
B1|regelmäßig|regular|régulier|Ich mache regelmäßig Sport.
B1|sinnvoll|sensible, meaningful|judicieux, utile|Das ist eine sinnvolle Idee.
B1|erlaubt|allowed|permis|Rauchen ist hier nicht erlaubt.
B1|verboten|forbidden|interdit|Parken ist hier verboten.
B1|positiv|positive|positif|Sie denkt immer positiv.
B1|negativ|negative|négatif|Der Test ist negativ.
B1|unangenehm|unpleasant|désagréable|Die Situation war sehr unangenehm."""

# Words without an article: adverbs, question words, prepositions, conjunctions, particles.
WORDS = """A1|heute|today|aujourd’hui||Heute ist Montag.
A1|gestern|yesterday|hier||Gestern war ich im Kino.
A1|morgen|tomorrow|demain|“der Morgen” = the morning; “morgen früh” = tomorrow morning|Morgen habe ich frei.
A2|übermorgen|the day after tomorrow|après-demain||Übermorgen fliegen wir nach Rom.
A2|vorgestern|the day before yesterday|avant-hier||Vorgestern hat es geschneit.
A1|jetzt|now|maintenant||Ich habe jetzt keine Zeit.
A1|sofort|immediately|tout de suite||Komm sofort her!
A1|bald|soon|bientôt||Bis bald!
A1|später|later|plus tard||Ich rufe dich später an.
A1|immer|always|toujours||Er kommt immer zu spät.
A1|nie|never|jamais||Ich trinke nie Alkohol.
A1|oft|often|souvent||Wir gehen oft ins Kino.
A1|manchmal|sometimes|parfois||Manchmal fahre ich mit dem Rad.
A2|meistens|mostly, usually|la plupart du temps||Meistens esse ich in der Kantine.
A1|schon|already|déjà||Bist du schon fertig?
A1|noch|still; yet|encore||Ich bin noch nicht fertig.
A2|erst|only (so far); not until; first|seulement; ne … que; d’abord|“erst” = only so far or not until, “nur” = only|Er ist erst fünf Jahre alt.
A1|nur|only|seulement||Ich habe nur zehn Euro.
A1|auch|also, too|aussi||Ich komme auch mit.
A1|sehr|very|très||Das ist sehr nett.
A2|ziemlich|quite, rather|assez, plutôt||Es ist ziemlich kalt heute.
A2|fast|almost|presque||Ich bin fast fertig.
A2|genug|enough|assez||Wir haben genug Zeit.
A1|wieder|again|de nouveau||Es regnet schon wieder.
A1|zusammen|together|ensemble||Wir wohnen zusammen.
A1|hier|here|ici||Wohnst du hier?
A1|dort|there|là-bas||Dort drüben ist die Post.
A2|oben|up, upstairs, at the top|en haut||Das Bad ist oben.
A2|unten|down, downstairs, at the bottom|en bas||Ich warte unten auf dich.
A1|links|left|à gauche||Gehen Sie hier links.
A1|rechts|right|à droite||Die Apotheke ist rechts.
A1|geradeaus|straight ahead|tout droit||Gehen Sie immer geradeaus.
A2|draußen|outside|dehors||Die Kinder spielen draußen.
A2|drinnen|inside|dedans, à l’intérieur||Bei Regen essen wir drinnen.
A2|überall|everywhere|partout||Ich habe überall gesucht.
A2|irgendwo|somewhere|quelque part||Mein Schlüssel muss irgendwo hier sein.
A1|vielleicht|maybe, perhaps|peut-être||Vielleicht komme ich später.
A1|wirklich|really|vraiment||Das ist wirklich schön.
A1|leider|unfortunately|malheureusement||Ich kann leider nicht kommen.
A2|hoffentlich|hopefully|j’espère que||Hoffentlich regnet es morgen nicht.
A2|eigentlich|actually; in fact|en fait||Eigentlich habe ich keine Lust.
A2|sowieso|anyway|de toute façon||Ich muss sowieso in die Stadt.
A1|also|so, well|donc, alors|false friend: “also” = so; English “also” = auch|Also, wir treffen uns um acht.
A1|dann|then|ensuite, alors||Zuerst essen wir, dann gehen wir spazieren.
A2|danach|afterwards|après, ensuite||Danach gehen wir ins Kino.
A2|vorher|before(hand)|avant||Ruf mich vorher an.
A2|zuerst|first|d’abord||Zuerst muss ich duschen.
A2|endlich|finally, at last|enfin||Endlich ist Wochenende!
A2|plötzlich|suddenly|soudain||Plötzlich ging das Licht aus.
A1|gern|gladly; like to (+ verb)|volontiers; aimer (+ verbe)|verb + gern = to like doing: Ich schwimme gern.|Ich lese gern.
A2|kaum|hardly|à peine||Ich habe kaum geschlafen.
A2|besonders|especially|particulièrement||Das Essen war besonders gut.
B1|sogar|even|même||Er hat sogar einen Kuchen gebacken.
B1|nämlich|you see, because|en effet, c’est que|explains the sentence before; never first in the sentence|Ich komme nicht, ich bin nämlich krank.
B1|übrigens|by the way|d’ailleurs, au fait||Übrigens, morgen habe ich Geburtstag.
B1|jedenfalls|in any case|en tout cas||Ich jedenfalls komme mit.
A2|doch|yes (to a negative); after all|si; quand même|“Doch!” answers a negative question with yes|Kommst du nicht mit? – Doch!
A2|mal|just, once (softens a request)|donc, une fois|makes a request softer: Komm mal her!|Kannst du mal kurz helfen?
A1|wer|who|qui|wen (acc.), wem (dat.)|Wer ist das?
A1|was|what|quoi, que||Was machst du am Wochenende?
A1|wo|where|où|for location; direction = wohin, origin = woher|Wo wohnst du?
A1|wohin|where to|où (direction)||Wohin fährst du im Urlaub?
A1|woher|where from|d’où||Woher kommst du?
A1|wann|when|quand|question word; “when” in a statement = wenn / als|Wann beginnt der Kurs?
A1|warum|why|pourquoi||Warum lernst du Deutsch?
A1|wie|how|comment||Wie heißt du?
A1|welcher|which|quel|declined like der: welche Farbe, welches Buch|Welcher Bus fährt zum Bahnhof?
A1|mit|with|avec|+ dative|Ich fahre mit dem Bus.
A1|ohne|without|sans|+ accusative|Ich trinke Kaffee ohne Zucker.
A1|für|for|pour|+ accusative|Das Geschenk ist für dich.
A2|gegen|against; around (time)|contre; vers|+ accusative|Ich bin gegen den Plan.
A1|um|at (time); around|à (heure); autour de|+ accusative|Der Film beginnt um acht Uhr.
A2|durch|through|à travers, par|+ accusative|Wir gehen durch den Park.
A1|bei|at, near, with|chez, près de|+ dative: bei meinen Eltern, beim Arzt|Ich wohne noch bei meinen Eltern.
A1|nach|to (cities, countries); after|à, en (direction); après|+ dative; to a person or a shop = zu|Wir fahren nach Berlin.
A1|von|from; of|de|+ dative|Das ist ein Geschenk von meiner Oma.
A1|zu|to; too|à, chez; trop|+ dative: zum Arzt, zur Schule|Ich gehe zum Arzt.
A1|aus|from, out of|de (origine), hors de|+ dative|Ich komme aus Frankreich.
A2|seit|since; for (time)|depuis|+ dative; with the present tense: Ich wohne seit zwei Jahren hier.|Ich lerne seit einem Jahr Deutsch.
A2|bis|until; by|jusqu’à|Bis morgen! – bis zum Bahnhof|Ich arbeite bis 17 Uhr.
B1|wegen|because of|à cause de|+ genitive (spoken often dative)|Wegen des Regens bleiben wir zu Hause.
B1|trotz|despite|malgré|+ genitive|Trotz des Regens gehen wir spazieren.
A2|neben|next to|à côté de|two-way: dative for where, accusative for where to|Die Bank ist neben der Post.
A2|zwischen|between|entre|two-way preposition|Das Café ist zwischen dem Kino und der Bank.
A2|hinter|behind|derrière|two-way preposition|Der Garten ist hinter dem Haus.
A2|vor|in front of; before; ago|devant; avant; il y a|two-way; “vor zwei Jahren” = two years ago|Ich warte vor dem Kino.
A1|und|and|et||Ich trinke Kaffee und esse ein Brötchen.
A1|aber|but|mais||Das Hotel ist schön, aber teuer.
A1|oder|or|ou||Möchtest du Tee oder Kaffee?
A2|denn|because (main clause)|car|the verb stays in second place, unlike weil|Ich bleibe zu Hause, denn ich bin krank.
A2|sondern|but rather|mais (au contraire)|after a negative: nicht …, sondern …|Das ist nicht rot, sondern orange.
B1|ob|whether, if|si|indirect yes/no question; the verb goes to the end|Weißt du, ob er kommt?"""

PHRASES = """A1|pattern|Wie geht’s?|How are you?|Comment ça va ?|short for “Wie geht es dir?”; answer: Gut, danke. Und dir?|Hallo Anna, wie geht’s?
A1|pattern|Keine Ahnung.|No idea.|Aucune idée.|very common, casual|Wo ist Tom? – Keine Ahnung.
A1|pattern|Bis später!|See you later!|À plus tard !|also: Bis bald! Bis morgen! Bis dann!|Ich muss los. Bis später!
A1|pattern|Mach’s gut!|Take care! Bye!|Salut ! Prends soin de toi !|casual goodbye; reply: Du auch!|Tschüss, mach’s gut!
A1|pattern|Guten Appetit!|Enjoy your meal!|Bon appétit !|said before eating|Das Essen ist fertig. Guten Appetit!
A1|pattern|Prost!|Cheers!|Santé !|look each other in the eye when you clink glasses|Auf deinen Geburtstag, prost!
A1|pattern|Gesundheit!|Bless you!|À tes souhaits !|said after a sneeze (lit. “health!”)|Hatschi! – Gesundheit!
A1|pattern|Kein Problem.|No problem.|Pas de problème.|answer to thanks or a request|Kannst du mir helfen? – Kein Problem.
A1|pattern|Wie bitte?|Pardon? Sorry?|Pardon ? Comment ?|polite way to ask someone to repeat|Wie bitte? Können Sie das wiederholen?
A1|pattern|Es tut mir leid.|I’m sorry.|Je suis désolé.|for apologies and sympathy; “Entschuldigung” to get attention|Es tut mir leid, ich habe keine Zeit.
A1|pattern|Bitte schön. – Danke schön.|Here you are. – Thank you very much.|Voilà. – Merci beaucoup.|bitte = please, here you are, and you’re welcome|Bitte schön, Ihr Kaffee. – Danke schön!
A1|pattern|Ich hätte gern …|I’d like …|Je voudrais …|polite way to order in a shop or café|Ich hätte gern zwei Brötchen.
A1|pattern|Wie spät ist es?|What time is it?|Quelle heure est-il ?|also: Wie viel Uhr ist es?|Entschuldigung, wie spät ist es?
A2|pattern|Gute Besserung!|Get well soon!|Bon rétablissement !|lit. “good improvement”|Du bist krank? Gute Besserung!
A2|pattern|Viel Glück!|Good luck!|Bonne chance !|also: Viel Erfolg!|Morgen ist deine Prüfung? Viel Glück!
A2|pattern|Herzlichen Glückwunsch!|Congratulations! Happy birthday!|Félicitations ! Joyeux anniversaire !|+ zum Geburtstag, zur Hochzeit …|Herzlichen Glückwunsch zum Geburtstag!
A2|pattern|Viel Spaß!|Have fun!|Amuse-toi bien !|reply: Danke, dir auch!|Ihr geht ins Kino? Viel Spaß!
A2|pattern|Schönes Wochenende!|Have a nice weekend!|Bon week-end !|reply: Danke, gleichfalls!|Tschüss und schönes Wochenende!
A2|pattern|Gleichfalls!|Same to you!|Toi aussi ! Pareillement !|answer to a wish|Schönen Abend noch! – Danke, gleichfalls!
A2|pattern|Das macht nichts.|It doesn’t matter. Never mind.|Ce n’est pas grave.|answer to an apology|Entschuldigung! – Das macht nichts.
A2|pattern|Alles klar.|All right. Got it.|D’accord. C’est clair.|agreement, or “all good?” as a question|Wir treffen uns um acht. – Alles klar!
A2|pattern|Was ist los?|What’s wrong? What’s going on?|Qu’est-ce qui se passe ?|also: Was ist los mit dir?|Du siehst traurig aus. Was ist los?
A2|pattern|Das ist mir egal.|I don’t mind. I don’t care.|Ça m’est égal.|can sound rude; “wie du willst” is softer|Pizza oder Pasta? – Das ist mir egal.
A2|pattern|Ich habe keine Lust.|I don’t feel like it.|Je n’ai pas envie.|Lust haben + zu + infinitive|Ich habe keine Lust, heute zu kochen.
A2|pattern|Hast du Lust, … zu …?|Do you fancy …?|Ça te dit de … ?|the infinitive with zu goes to the end|Hast du Lust, ins Kino zu gehen?
A2|pattern|Wie wäre es mit …?|How about …?|Que dirais-tu de … ?|+ dative|Wie wäre es mit einem Kaffee?
A2|pattern|Lass uns …|Let’s …|Allons …, On n’a qu’à …|+ infinitive at the end|Lass uns morgen schwimmen gehen.
A2|pattern|Zusammen oder getrennt?|Together or separately?|Ensemble ou séparément ?|the waiter asks how you want to pay|Zusammen oder getrennt? – Getrennt, bitte.
A2|pattern|Stimmt so.|Keep the change.|Gardez la monnaie.|said when you pay with a tip included|Das macht 18 Euro. – Hier sind 20, stimmt so.
A2|pattern|Mir ist kalt.|I’m cold.|J’ai froid.|feelings with dative: mir ist warm, schlecht, langweilig; not “ich bin kalt”|Mir ist kalt, mach bitte das Fenster zu.
A2|pattern|Das kommt darauf an.|It depends.|Ça dépend.|also: Es kommt darauf an, ob …|Gehst du mit? – Das kommt darauf an.
B1|pattern|Na ja …|Well … (hesitating)|Bof … Enfin …|shows doubt or a mixed opinion|Wie war der Film? – Na ja, ganz okay.
B1|pattern|Schade!|What a pity!|Dommage !|also: Wie schade! Das ist schade.|Du kannst nicht kommen? Schade!
B1|pattern|Ich bin dran.|It’s my turn.|C’est mon tour.|Wer ist dran? = whose turn is it?|Jetzt bin ich dran mit Würfeln.
A2|idiom|Das ist nicht mein Ding|That’s not my thing|Ce n’est pas mon truc|lit. “that is not my thing”|Fußball ist nicht so mein Ding.
B1|idiom|einen Kater haben|to have a hangover|avoir la gueule de bois|lit. “to have a tomcat”|Nach der Party hatte ich einen Kater.
B1|idiom|blaumachen|to skip work or school|sécher, faire l’école buissonnière|lit. “to make blue”|Er hat am Freitag blaugemacht.
B1|idiom|fix und fertig sein|to be exhausted|être crevé, épuisé|lit. “to be quick and finished”|Nach dem Umzug war ich fix und fertig.
B1|idiom|auf den Keks gehen|to get on someone’s nerves|taper sur les nerfs|lit. “to go on the biscuit”|Der Lärm geht mir auf den Keks.
B1|idiom|das A und O|the be-all and end-all|l’essentiel, la base|lit. “the A and the O”|Übung ist das A und O.
B1|idiom|die Ohren steif halten|to keep one’s chin up|tenir bon|lit. “to keep one’s ears stiff”|Halt die Ohren steif!
B1|idiom|unter einer Decke stecken|to be in cahoots|être de mèche|lit. “to be under one blanket”|Die beiden stecken unter einer Decke.
B2|idiom|kein Blatt vor den Mund nehmen|to speak one’s mind|ne pas mâcher ses mots|lit. “to take no leaf in front of the mouth”|Sie nimmt kein Blatt vor den Mund.
B2|idiom|auf großem Fuß leben|to live in grand style|vivre sur un grand pied|lit. “to live on a big foot”|Seit er reich ist, lebt er auf großem Fuß.
B2|idiom|Hand und Fuß haben|to be well thought out|tenir la route|lit. “to have hand and foot”|Dein Plan hat Hand und Fuß.
B2|idiom|den Löffel abgeben|to kick the bucket|casser sa pipe|lit. “to hand in the spoon”|Irgendwann geben wir alle den Löffel ab.
B2|idiom|ins Blaue fahren|to drive off with no destination|partir à l’aventure|lit. “to drive into the blue”|Am Sonntag fahren wir einfach ins Blaue.
B2|idiom|Es ist höchste Eisenbahn|it’s high time|il est grand temps|lit. “it is the highest railway”|Es ist höchste Eisenbahn, wir müssen los!"""
