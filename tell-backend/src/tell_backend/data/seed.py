"""Starter vocabulary per CEFR level: about 1,600 German entries (A1 to C1) here, about 200 per other language in
seed_world.py.

More blocks in the same format live in seed_more.py.

Three blocks, one entry per line, fields separated by "|":

    _NOUNS       lvl | article | word | plural | English | French | example sentence
    _VERBS       lvl | infinitive | er-present | Präteritum | Partizip II | aux | English | French | example
    _ADJECTIVES  lvl | word | English | French | example sentence

Verbs: "+" marks a separable prefix (auf+stehen), "sich" a reflexive verb, words after the infinitive are kept in the
entry but not conjugated (sich freuen auf). Leave er-present empty when the stem doesn't change (er macht), and
Präteritum / Partizip II empty for regular (weak) verbs: services/conjugate_de.py derives them. aux: h = haben, s = sein.
The same lines give DE_VERBS, so every starter verb is conjugated by rule, without a model.
"""

from functools import cache

from ..services.conjugate_de import VerbParts
from . import determiners, seed_everyday, seed_idioms, seed_more, seed_world, translations

_NOUNS = """A1|der|Hund|Hunde|dog|chien|Der Hund spielt im Garten.
A1|die|Katze|Katzen|cat|chat|Die Katze schläft auf dem Sofa.
A1|die|Stadt|Städte|city|ville|Die Stadt ist sehr groß.
A1|das|Buch|Bücher|book|livre|Ich lese ein Buch.
A1|die|Familie|Familien|family|famille|Meine Familie wohnt in Berlin.
A1|der|Vater|Väter|father|père|Mein Vater arbeitet im Büro.
A1|die|Mutter|Mütter|mother|mère|Meine Mutter kocht gern.
A1|das|Kind|Kinder|child|enfant|Das Kind spielt im Park.
A1|der|Bruder|Brüder|brother|frère|Mein Bruder ist zwanzig Jahre alt.
A1|die|Schwester|Schwestern|sister|sœur|Meine Schwester studiert in München.
A1|der|Freund|Freunde|friend, boyfriend|ami, copain|Ich treffe heute meinen Freund.
A1|die|Freundin|Freundinnen|friend, girlfriend|amie, copine|Meine Freundin kommt aus Spanien.
A1|der|Mann|Männer|man, husband|homme, mari|Der Mann wartet auf den Bus.
A1|die|Frau|Frauen|woman, wife|femme|Die Frau liest die Zeitung.
A1|das|Haus|Häuser|house|maison|Das Haus hat einen Garten.
A1|das|Zimmer|Zimmer|room|pièce, chambre|Mein Zimmer ist klein, aber hell.
A1|die|Küche|Küchen|kitchen|cuisine|Wir essen in der Küche.
A1|das|Bad|Bäder|bathroom|salle de bain|Das Bad ist neben dem Schlafzimmer.
A1|der|Tisch|Tische|table|table|Das Essen steht auf dem Tisch.
A1|der|Stuhl|Stühle|chair|chaise|Nimm dir einen Stuhl!
A1|das|Bett|Betten|bed|lit|Ich gehe um elf Uhr ins Bett.
A1|die|Tür|Türen|door|porte|Mach bitte die Tür zu.
A1|das|Fenster|Fenster|window|fenêtre|Das Fenster ist offen.
A1|die|Schule|Schulen|school|école|Die Kinder gehen in die Schule.
A1|der|Lehrer|Lehrer|teacher|professeur|Der Lehrer erklärt die Grammatik.
A1|die|Arbeit|Arbeiten|work|travail|Nach der Arbeit gehe ich einkaufen.
A1|das|Geld||money|argent|Ich habe kein Geld dabei.
A1|die|Zeit|Zeiten|time|temps|Hast du morgen Zeit?
A1|der|Tag|Tage|day|jour|Der Tag war sehr lang.
A1|die|Woche|Wochen|week|semaine|Nächste Woche habe ich Urlaub.
A1|der|Monat|Monate|month|mois|Der Kurs dauert einen Monat.
A1|das|Jahr|Jahre|year|année|Ich lerne seit einem Jahr Deutsch.
A1|die|Uhr|Uhren|clock, watch; o’clock|horloge, montre; heure|Es ist acht Uhr.
A1|der|Morgen|Morgen|morning|matin|Am Morgen trinke ich Kaffee.
A1|der|Abend|Abende|evening|soir|Am Abend sehe ich fern.
A1|die|Nacht|Nächte|night|nuit|Gute Nacht und schlaf gut!
A1|das|Wasser||water|eau|Ein Glas Wasser, bitte.
A1|der|Kaffee||coffee|café|Der Kaffee ist noch heiß.
A1|die|Milch||milk|lait|Ich trinke Kaffee mit Milch.
A1|das|Brot|Brote|bread|pain|Wir kaufen Brot beim Bäcker.
A1|der|Apfel|Äpfel|apple|pomme|Der Apfel ist rot und süß.
A1|das|Ei|Eier|egg|œuf|Zum Frühstück esse ich ein Ei.
A1|der|Käse||cheese|fromage|Der Käse kommt aus der Schweiz.
A1|das|Fleisch||meat|viande|Ich esse kein Fleisch.
A1|der|Fisch|Fische|fish|poisson|Heute gibt es Fisch mit Reis.
A1|das|Frühstück|Frühstücke|breakfast|petit-déjeuner|Das Frühstück ist um sieben Uhr.
A1|das|Auto|Autos|car|voiture|Mein Auto ist kaputt.
A1|der|Bus|Busse|bus|bus|Der Bus kommt in fünf Minuten.
A1|der|Zug|Züge|train|train|Der Zug nach Hamburg hat Verspätung.
A1|der|Bahnhof|Bahnhöfe|train station|gare|Wie komme ich zum Bahnhof?
A1|die|Straße|Straßen|street|rue|Ich wohne in der Goethestraße.
A1|der|Name|Namen|name|nom|Wie ist Ihr Name?
A1|das|Land|Länder|country|pays|Deutschland ist ein schönes Land.
A1|die|Sprache|Sprachen|language|langue|Sie spricht drei Sprachen.
A1|der|Arzt|Ärzte|doctor|médecin|Ich muss zum Arzt gehen.
A1|das|Handy|Handys|mobile phone|portable|Mein Handy ist leer.
A1|die|Frage|Fragen|question|question|Ich habe eine Frage.
A1|die|Antwort|Antworten|answer|réponse|Danke für die schnelle Antwort.
A1|das|Wetter||weather|temps (météo)|Das Wetter ist heute schön.
A1|der|Geburtstag|Geburtstage|birthday|anniversaire|Wann hast du Geburtstag?
A1|das|Fahrrad|Fahrräder|bicycle|vélo|Ich fahre mit dem Fahrrad zur Arbeit.
A1|die|Farbe|Farben|colour|couleur|Meine Lieblingsfarbe ist Blau.
A1|der|Supermarkt|Supermärkte|supermarket|supermarché|Der Supermarkt schließt um acht.
A1|die|Hand|Hände|hand|main|Wasch dir die Hände!
A1|der|Kopf|Köpfe|head|tête|Mir tut der Kopf weh.
A2|der|Termin|Termine|appointment|rendez-vous|Ich habe morgen einen Termin.
A2|die|Wohnung|Wohnungen|apartment|appartement|Die Wohnung hat drei Zimmer.
A2|das|Gepäck||luggage|bagages|Wo ist mein Gepäck?
A2|der|Urlaub|Urlaube|holiday, vacation|vacances|Im Sommer machen wir Urlaub am Meer.
A2|die|Reise|Reisen|journey, trip|voyage|Die Reise nach Italien war wunderbar.
A2|das|Hotel|Hotels|hotel|hôtel|Das Hotel liegt direkt am Strand.
A2|der|Flughafen|Flughäfen|airport|aéroport|Wir fahren mit dem Taxi zum Flughafen.
A2|die|Fahrkarte|Fahrkarten|ticket (travel)|billet|Ich kaufe die Fahrkarte am Automaten.
A2|der|Schlüssel|Schlüssel|key|clé|Hast du den Schlüssel gesehen?
A2|die|Rechnung|Rechnungen|bill, invoice|facture, addition|Die Rechnung, bitte!
A2|der|Kühlschrank|Kühlschränke|fridge|réfrigérateur|Die Milch steht im Kühlschrank.
A2|die|Miete|Mieten|rent|loyer|Die Miete ist sehr hoch.
A2|der|Nachbar|Nachbarn|neighbour|voisin|Unser Nachbar ist sehr freundlich.
A2|die|Gesundheit||health|santé|Sport ist gut für die Gesundheit.
A2|die|Krankheit|Krankheiten|illness|maladie|Er hat eine schwere Krankheit.
A2|das|Medikament|Medikamente|medicine|médicament|Nehmen Sie das Medikament dreimal täglich.
A2|die|Apotheke|Apotheken|pharmacy|pharmacie|Die Apotheke ist gleich um die Ecke.
A2|der|Körper|Körper|body|corps|Yoga ist gut für Körper und Geist.
A2|das|Gesicht|Gesichter|face|visage|Sie hat ein freundliches Gesicht.
A2|die|Kleidung||clothing|vêtements|Im Winter braucht man warme Kleidung.
A2|die|Jacke|Jacken|jacket|veste|Zieh deine Jacke an, es ist kalt.
A2|der|Schuh|Schuhe|shoe|chaussure|Diese Schuhe sind sehr bequem.
A2|das|Geschenk|Geschenke|present, gift|cadeau|Danke für das schöne Geschenk!
A2|die|Party|Partys|party|fête|Am Samstag mache ich eine Party.
A2|die|Hochzeit|Hochzeiten|wedding|mariage|Die Hochzeit ist im Juni.
A2|das|Hobby|Hobbys|hobby|loisir|Mein Hobby ist Fotografieren.
A2|der|Sport||sport|sport|Ich mache zweimal pro Woche Sport.
A2|die|Mannschaft|Mannschaften|team|équipe|Unsere Mannschaft hat gewonnen.
A2|das|Spiel|Spiele|game, match|jeu, match|Das Spiel beginnt um acht.
A2|die|Nachricht|Nachrichten|message; news|message; nouvelle|Ich schicke dir eine Nachricht.
A2|die|Zeitung|Zeitungen|newspaper|journal|Mein Opa liest jeden Morgen die Zeitung.
A2|das|Internet||internet|internet|Ich habe das im Internet gelesen.
A2|der|Computer|Computer|computer|ordinateur|Mein Computer ist zu langsam.
A2|die|Firma|Firmen|company, firm|entreprise|Sie arbeitet bei einer großen Firma.
A2|der|Kollege|Kollegen|colleague|collègue|Mein Kollege ist heute krank.
A2|der|Chef|Chefs|boss|chef, patron|Der Chef hat heute schlechte Laune.
A2|die|Ausbildung|Ausbildungen|vocational training|formation professionnelle|Er macht eine Ausbildung als Koch.
A2|die|Prüfung|Prüfungen|exam|examen|Morgen habe ich eine Prüfung.
A2|der|Unterricht||lessons, class|cours|Der Unterricht beginnt um acht Uhr.
A2|der|Wunsch|Wünsche|wish|souhait|Hast du einen Wunsch zum Geburtstag?
A2|die|Idee|Ideen|idea|idée|Das ist eine gute Idee!
A2|das|Problem|Probleme|problem|problème|Kein Problem!
A2|die|Hilfe|Hilfen|help|aide|Danke für deine Hilfe.
A2|das|Gefühl|Gefühle|feeling|sentiment|Ich habe ein gutes Gefühl.
A2|die|Angst|Ängste|fear|peur|Ich habe Angst vor Spinnen.
A2|der|Wald|Wälder|forest|forêt|Am Sonntag gehen wir im Wald spazieren.
A2|der|Berg|Berge|mountain|montagne|Wir wandern auf einen Berg.
A2|das|Meer|Meere|sea|mer|Das Meer ist heute ruhig.
A2|der|Himmel|Himmel|sky|ciel|Der Himmel ist blau.
A2|die|Umwelt||environment|environnement|Wir müssen die Umwelt schützen.
A2|der|Müll||rubbish, trash|déchets|Bring bitte den Müll raus.
A2|die|Ecke|Ecken|corner|coin|Das Café ist an der Ecke.
A2|die|Ampel|Ampeln|traffic light|feu (de circulation)|Die Ampel ist rot.
A2|die|Kreuzung|Kreuzungen|crossroads|carrefour|An der Kreuzung musst du links abbiegen.
A2|der|Eingang|Eingänge|entrance|entrée|Wir treffen uns am Eingang.
A2|der|Ausgang|Ausgänge|exit|sortie|Wo ist der Ausgang?
A2|das|Gebäude|Gebäude|building|bâtiment|Das Gebäude ist sehr alt.
A2|der|Stock|Stockwerke|floor (storey)|étage|Ich wohne im dritten Stock.
A2|die|Erkältung|Erkältungen|cold (illness)|rhume|Ich habe eine Erkältung.
A2|das|Gemüse||vegetables|légumes|Ich esse viel Obst und Gemüse.
A2|das|Obst||fruit|fruits|Obst ist gesund.
B1|die|Erfahrung|Erfahrungen|experience|expérience|Sie hat viel Erfahrung.
B1|der|Vorteil|Vorteile|advantage|avantage|Das hat einen großen Vorteil.
B1|der|Nachteil|Nachteile|disadvantage|inconvénient|Der Nachteil ist der hohe Preis.
B1|das|Verhältnis|Verhältnisse|relationship|relation|Wir haben ein gutes Verhältnis.
B1|die|Beziehung|Beziehungen|relationship|relation|Sie leben seit fünf Jahren in einer Beziehung.
B1|die|Bewerbung|Bewerbungen|application (job)|candidature|Ich schreibe eine Bewerbung.
B1|das|Vorstellungsgespräch|Vorstellungsgespräche|job interview|entretien d’embauche|Morgen habe ich ein Vorstellungsgespräch.
B1|der|Lebenslauf|Lebensläufe|CV, résumé|CV|Schicken Sie uns bitte Ihren Lebenslauf.
B1|die|Stelle|Stellen|job, position|poste|Ich suche eine neue Stelle.
B1|das|Gehalt|Gehälter|salary|salaire|Das Gehalt ist nicht schlecht.
B1|der|Vertrag|Verträge|contract|contrat|Ich habe den Vertrag unterschrieben.
B1|die|Versicherung|Versicherungen|insurance|assurance|Die Versicherung zahlt den Schaden.
B1|die|Gesellschaft|Gesellschaften|society; company|société|Wir leben in einer modernen Gesellschaft.
B1|die|Meinung|Meinungen|opinion|opinion, avis|Meiner Meinung nach hast du recht.
B1|die|Entscheidung|Entscheidungen|decision|décision|Das war eine schwere Entscheidung.
B1|das|Ziel|Ziele|goal, destination|objectif, but|Mein Ziel ist es, fließend Deutsch zu sprechen.
B1|der|Erfolg|Erfolge|success|succès|Ich wünsche dir viel Erfolg!
B1|die|Möglichkeit|Möglichkeiten|possibility|possibilité|Es gibt viele Möglichkeiten.
B1|die|Lösung|Lösungen|solution|solution|Wir finden bestimmt eine Lösung.
B1|der|Grund|Gründe|reason|raison|Aus welchem Grund bist du hier?
B1|die|Ursache|Ursachen|cause|cause|Die Ursache des Unfalls ist unklar.
B1|der|Unfall|Unfälle|accident|accident|Gestern gab es einen Unfall auf der Autobahn.
B1|die|Umgebung|Umgebungen|surroundings|environs|Die Umgebung ist sehr schön.
B1|die|Gegend|Gegenden|area, region|région, coin|In dieser Gegend gibt es viele Seen.
B1|der|Verkehr||traffic|circulation|Am Morgen ist viel Verkehr.
B1|die|Verspätung|Verspätungen|delay|retard|Der Zug hat zehn Minuten Verspätung.
B1|die|Rücksicht||consideration|égard|Nimm bitte Rücksicht auf die Nachbarn.
B1|die|Ernährung||diet, nutrition|alimentation|Eine gesunde Ernährung ist wichtig.
B1|das|Gewicht|Gewichte|weight|poids|Er möchte sein Gewicht reduzieren.
B1|die|Bewegung|Bewegungen|movement, exercise|mouvement|Bewegung ist gut für die Gesundheit.
B1|der|Schmerz|Schmerzen|pain|douleur|Ich habe Schmerzen im Rücken.
B1|die|Behandlung|Behandlungen|treatment|traitement|Die Behandlung dauert drei Wochen.
B1|die|Ausstellung|Ausstellungen|exhibition|exposition|Die Ausstellung ist im Museum.
B1|die|Veranstaltung|Veranstaltungen|event|événement|Die Veranstaltung beginnt um 19 Uhr.
B1|die|Eintrittskarte|Eintrittskarten|admission ticket|billet d’entrée|Ich habe zwei Eintrittskarten für das Konzert.
B1|der|Verein|Vereine|club, association|club, association|Sie ist Mitglied in einem Verein.
B1|das|Mitglied|Mitglieder|member|membre|Wie viele Mitglieder hat der Verein?
B1|die|Gewohnheit|Gewohnheiten|habit|habitude|Das ist eine schlechte Gewohnheit.
B1|der|Alltag||everyday life|quotidien|Im Alltag spreche ich viel Deutsch.
B1|die|Freizeit||free time|temps libre|In meiner Freizeit lese ich gern.
B1|die|Kultur|Kulturen|culture|culture|Ich interessiere mich für fremde Kulturen.
B1|die|Geschichte|Geschichten|history; story|histoire|Erzähl mir eine Geschichte!
B1|die|Zukunft||future|avenir|Was planst du für die Zukunft?
B1|die|Vergangenheit||past|passé|Das ist längst Vergangenheit.
B1|die|Gegenwart||present (time)|présent|Wir leben in der Gegenwart.
B1|die|Ausnahme|Ausnahmen|exception|exception|Keine Regel ohne Ausnahme.
B1|die|Regel|Regeln|rule|règle|Kennst du die Regeln?
B1|die|Aufgabe|Aufgaben|task|tâche, exercice|Das ist eine schwierige Aufgabe.
B1|die|Fähigkeit|Fähigkeiten|ability|capacité|Sie hat viele Fähigkeiten.
B1|das|Verständnis||understanding|compréhension|Danke für dein Verständnis.
B1|der|Streit|Streitigkeiten|argument, quarrel|dispute|Sie hatten einen großen Streit.
B1|die|Entschuldigung|Entschuldigungen|apology; excuse|excuse|Ich bitte um Entschuldigung.
B1|der|Umzug|Umzüge|move (house)|déménagement|Der Umzug war anstrengend.
B1|der|Vermieter|Vermieter|landlord|propriétaire (bailleur)|Der Vermieter wohnt im Erdgeschoss.
B1|die|Gelegenheit|Gelegenheiten|opportunity|occasion|Das ist eine gute Gelegenheit.
B2|die|Voraussetzung|Voraussetzungen|requirement|condition préalable|Deutsch ist eine Voraussetzung für die Stelle.
B2|der|Zusammenhang|Zusammenhänge|connection|lien|Ich sehe keinen Zusammenhang.
B2|das|Ergebnis|Ergebnisse|result|résultat|Das Ergebnis hat uns überrascht.
B2|die|Auswirkung|Auswirkungen|effect, impact|répercussion|Der Klimawandel hat große Auswirkungen.
B2|der|Einfluss|Einflüsse|influence|influence|Die Eltern haben großen Einfluss auf ihre Kinder.
B2|die|Entwicklung|Entwicklungen|development|développement|Die Entwicklung der Stadt ist beeindruckend.
B2|die|Forschung|Forschungen|research|recherche|Sie arbeitet in der Forschung.
B2|die|Untersuchung|Untersuchungen|investigation; examination|enquête; examen|Die Untersuchung hat nichts ergeben.
B2|der|Nachweis|Nachweise|proof, evidence|preuve, justificatif|Bitte bringen Sie einen Nachweis mit.
B2|die|Behörde|Behörden|authority (public office)|administration|Der Antrag liegt bei der Behörde.
B2|der|Antrag|Anträge|application (form), request|demande|Ich habe einen Antrag auf Elterngeld gestellt.
B2|die|Genehmigung|Genehmigungen|permit, approval|autorisation|Dafür brauchen Sie eine Genehmigung.
B2|die|Verantwortung||responsibility|responsabilité|Er übernimmt die Verantwortung.
B2|die|Herausforderung|Herausforderungen|challenge|défi|Der neue Job ist eine Herausforderung.
B2|die|Maßnahme|Maßnahmen|measure|mesure|Die Regierung plant neue Maßnahmen.
B2|die|Regierung|Regierungen|government|gouvernement|Die Regierung hat das Gesetz beschlossen.
B2|das|Gesetz|Gesetze|law|loi|Das neue Gesetz tritt im Januar in Kraft.
B2|die|Wirtschaft||economy|économie|Die Wirtschaft wächst langsam.
B2|der|Arbeitsmarkt|Arbeitsmärkte|job market|marché du travail|Die Lage auf dem Arbeitsmarkt ist gut.
B2|die|Arbeitslosigkeit||unemployment|chômage|Die Arbeitslosigkeit ist gesunken.
B2|der|Wettbewerb|Wettbewerbe|competition|concurrence; concours|Der Wettbewerb ist hart.
B2|der|Umsatz|Umsätze|turnover, sales|chiffre d’affaires|Der Umsatz ist im letzten Jahr gestiegen.
B2|die|Nachfrage|Nachfragen|demand|demande|Die Nachfrage nach Elektroautos steigt.
B2|das|Angebot|Angebote|offer; supply|offre|Das Angebot gilt nur heute.
B2|die|Umfrage|Umfragen|survey|sondage|Laut einer Umfrage sind die meisten zufrieden.
B2|die|Mehrheit|Mehrheiten|majority|majorité|Die Mehrheit ist dafür.
B2|die|Minderheit|Minderheiten|minority|minorité|Wir müssen auch Minderheiten schützen.
B2|die|Gleichberechtigung||equal rights|égalité des droits|Gleichberechtigung ist ein wichtiges Ziel.
B2|das|Vorurteil|Vorurteile|prejudice|préjugé|Wir sollten keine Vorurteile haben.
B2|die|Bedingung|Bedingungen|condition|condition|Ich helfe dir unter einer Bedingung.
B2|der|Zweifel|Zweifel|doubt|doute|Ich habe keinen Zweifel daran.
B2|die|Absicht|Absichten|intention|intention|Das war nicht meine Absicht.
B2|der|Eindruck|Eindrücke|impression|impression|Sie hat einen guten Eindruck gemacht.
B2|die|Leistung|Leistungen|performance, achievement|performance|Seine Leistungen in der Schule sind sehr gut.
B2|der|Aufwand||effort, expense|effort, dépense|Der Aufwand hat sich gelohnt.
B2|die|Belastung|Belastungen|strain, burden|charge, stress|Die Arbeit ist eine große Belastung.
B2|die|Vorsorge||precaution, provision|prévention|Vorsorge ist besser als Nachsorge.
B2|der|Klimawandel||climate change|changement climatique|Der Klimawandel betrifft uns alle.
B2|die|Energie|Energien|energy|énergie|Wir müssen Energie sparen.
B2|der|Verbrauch||consumption|consommation|Der Verbrauch von Plastik ist zu hoch.
B2|die|Folge|Folgen|consequence|conséquence|Das hatte schlimme Folgen.
B2|der|Fortschritt|Fortschritte|progress|progrès|Du machst große Fortschritte!
B2|die|Erkenntnis|Erkenntnisse|insight, finding|connaissance, constat|Das ist eine wichtige Erkenntnis.
B2|der|Standpunkt|Standpunkte|point of view|point de vue|Ich verstehe deinen Standpunkt.
B2|die|Auseinandersetzung|Auseinandersetzungen|dispute; engagement with|conflit; confrontation|Es kam zu einer heftigen Auseinandersetzung.
B2|die|Vereinbarung|Vereinbarungen|agreement|accord|Wir haben eine Vereinbarung getroffen.
B2|die|Kündigung|Kündigungen|notice (termination)|licenciement, résiliation|Er hat die Kündigung bekommen.
B2|der|Zuschuss|Zuschüsse|subsidy, grant|subvention|Die Firma zahlt einen Zuschuss zum Ticket.
B2|die|Steuer|Steuern|tax|impôt|Wir zahlen zu viele Steuern.
B2|das|Einkommen|Einkommen|income|revenu|Sein Einkommen ist gestiegen.
B2|die|Schwierigkeit|Schwierigkeiten|difficulty|difficulté|Ich hatte Schwierigkeiten mit der Grammatik.
B2|der|Bereich|Bereiche|area, field|domaine|In welchem Bereich arbeiten Sie?
B2|die|Fachkraft|Fachkräfte|skilled worker|travailleur qualifié|In Deutschland fehlen Fachkräfte.
B2|der|Zustand|Zustände|condition, state|état|Das Auto ist in einem guten Zustand.
C1|die|Nachhaltigkeit||sustainability|durabilité|Nachhaltigkeit spielt eine große Rolle.
C1|der|Einwand|Einwände|objection|objection|Haben Sie einen Einwand?
C1|das|Anliegen|Anliegen|concern, request|préoccupation, demande|Was ist Ihr Anliegen?"""

_VERBS = """A1|sein|ist|war|gewesen|s|to be|être|Ich bin müde.
A1|haben|hat|hatte|gehabt|h|to have|avoir|Wir haben zwei Kinder.
A1|werden|wird|wurde|geworden|s|to become|devenir|Er wird bald dreißig.
A1|gehen||ging|gegangen|s|to go, to walk|aller|Wir gehen nach Hause.
A1|kommen||kam|gekommen|s|to come|venir|Ich komme aus Frankreich.
A1|machen||||h|to do, to make|faire|Was machst du heute Abend?
A1|wohnen||||h|to live (reside)|habiter|Ich wohne in Köln.
A1|heißen||hieß|geheißen|h|to be called|s’appeler|Wie heißt du?
A1|sprechen|spricht|sprach|gesprochen|h|to speak|parler|Sprichst du Englisch?
A1|lernen||||h|to learn, to study|apprendre|Ich lerne jeden Tag Deutsch.
A1|arbeiten||||h|to work|travailler|Sie arbeitet in einem Krankenhaus.
A1|spielen||||h|to play|jouer|Die Kinder spielen Fußball.
A1|kaufen||||h|to buy|acheter|Ich kaufe ein Brot.
A1|essen|isst|aß|gegessen|h|to eat|manger|Was isst du gern?
A1|trinken||trank|getrunken|h|to drink|boire|Ich trinke keinen Alkohol.
A1|schlafen|schläft|schlief|geschlafen|h|to sleep|dormir|Das Baby schläft schon.
A1|fahren|fährt|fuhr|gefahren|s|to drive, to go (by vehicle)|conduire, aller (en véhicule)|Wir fahren morgen nach Wien.
A1|lesen|liest|las|gelesen|h|to read|lire|Er liest gern Krimis.
A1|schreiben||schrieb|geschrieben|h|to write|écrire|Ich schreibe eine E-Mail.
A1|sehen|sieht|sah|gesehen|h|to see|voir|Siehst du das Haus dort?
A1|hören||||h|to hear, to listen|entendre, écouter|Ich höre gern Musik.
A1|fragen||||h|to ask|demander|Darf ich dich etwas fragen?
A1|antworten||||h|to answer|répondre|Bitte antworten Sie schnell.
A1|kochen||||h|to cook|cuisiner|Heute koche ich Spaghetti.
A1|brauchen||||h|to need|avoir besoin de|Ich brauche einen neuen Computer.
A1|finden||fand|gefunden|h|to find|trouver|Ich finde meinen Schlüssel nicht.
A1|geben|gibt|gab|gegeben|h|to give|donner|Gibst du mir bitte das Salz?
A1|nehmen|nimmt|nahm|genommen|h|to take|prendre|Ich nehme den Bus.
A1|können|kann|konnte|gekonnt|h|can, to be able to|pouvoir|Kannst du mir helfen?
A1|müssen|muss|musste|gemusst|h|must, to have to|devoir|Ich muss jetzt gehen.
A1|wollen|will|wollte|gewollt|h|to want|vouloir|Wir wollen ins Kino gehen.
A1|mögen|mag|mochte|gemocht|h|to like|aimer bien|Ich mag Schokolade.
A1|auf+stehen||stand|aufgestanden|s|to get up|se lever|Ich stehe um sieben Uhr auf.
A1|ein+kaufen||||h|to go shopping|faire les courses|Am Samstag kaufe ich ein.
A1|an+rufen||rief|angerufen|h|to call (phone)|appeler (téléphone)|Ich rufe dich morgen an.
A1|bezahlen||||h|to pay|payer|Kann ich mit Karte bezahlen?
A1|verstehen||verstand|verstanden|h|to understand|comprendre|Ich verstehe das nicht.
A1|helfen|hilft|half|geholfen|h|to help|aider|Kannst du mir bitte helfen?
A1|bleiben||blieb|geblieben|s|to stay|rester|Ich bleibe heute zu Hause.
A1|öffnen||||h|to open|ouvrir|Der Laden öffnet um neun.
A2|sich freuen auf||||h|to look forward to|avoir hâte de|Ich freue mich auf das Wochenende.
A2|besuchen||||h|to visit|rendre visite à|Am Wochenende besuche ich meine Eltern.
A2|reisen||||s|to travel|voyager|Ich reise gern mit dem Zug.
A2|warten||||h|to wait|attendre|Ich warte auf den Bus.
A2|vergessen|vergisst|vergaß|vergessen|h|to forget|oublier|Ich habe meinen Schirm vergessen.
A2|erklären||||h|to explain|expliquer|Kannst du mir das erklären?
A2|erzählen||||h|to tell (a story)|raconter|Erzähl mir von deinem Urlaub!
A2|bringen||brachte|gebracht|h|to bring|apporter|Bringst du mir ein Glas Wasser?
A2|denken||dachte|gedacht|h|to think|penser|Ich denke oft an dich.
A2|wissen|weiß|wusste|gewusst|h|to know (a fact)|savoir|Weißt du, wie spät es ist?
A2|kennen||kannte|gekannt|h|to know (be familiar with)|connaître|Kennst du meinen Bruder?
A2|dürfen|darf|durfte|gedurft|h|may, to be allowed to|avoir le droit de|Darf ich hier parken?
A2|sollen|soll|sollte|gesollt|h|should, to be supposed to|devoir (conseil)|Du sollst mehr schlafen.
A2|laufen|läuft|lief|gelaufen|s|to run, to walk|courir, marcher|Ich laufe jeden Morgen im Park.
A2|tragen|trägt|trug|getragen|h|to carry; to wear|porter|Sie trägt ein rotes Kleid.
A2|waschen|wäscht|wusch|gewaschen|h|to wash|laver|Ich wasche heute die Wäsche.
A2|treffen|trifft|traf|getroffen|h|to meet|rencontrer|Ich treffe meine Freunde im Café.
A2|schenken||||h|to give (as a present)|offrir|Was schenkst du ihr zum Geburtstag?
A2|feiern||||h|to celebrate|fêter|Wir feiern heute Geburtstag.
A2|tanzen||||h|to dance|danser|Wir tanzen die ganze Nacht.
A2|schwimmen||schwamm|geschwommen|s|to swim|nager|Im Sommer schwimme ich im See.
A2|wandern||||s|to hike|faire de la randonnée|Am Wochenende wandern wir in den Bergen.
A2|mieten||||h|to rent|louer|Wir mieten eine Wohnung in der Stadt.
A2|um+ziehen||zog|umgezogen|s|to move (house)|déménager|Nächsten Monat ziehen wir nach Berlin um.
A2|an+fangen|fängt|fing|angefangen|h|to begin|commencer|Der Film fängt um acht an.
A2|auf+hören||||h|to stop|arrêter|Wann hörst du mit der Arbeit auf?
A2|mit+bringen||brachte|mitgebracht|h|to bring along|apporter (avec soi)|Ich bringe einen Kuchen mit.
A2|zu+machen||||h|to close|fermer|Mach bitte das Fenster zu.
A2|ein+laden|lädt|lud|eingeladen|h|to invite|inviter|Ich lade dich zum Essen ein.
A2|aus+gehen||ging|ausgegangen|s|to go out|sortir|Am Freitag gehen wir aus.
A2|fern+sehen|sieht|sah|ferngesehen|h|to watch TV|regarder la télé|Abends sehe ich oft fern.
A2|vor+bereiten||||h|to prepare|préparer|Ich bereite das Abendessen vor.
A2|bestellen||||h|to order|commander|Ich bestelle eine Pizza.
A2|benutzen||||h|to use|utiliser|Darf ich dein Handy benutzen?
A2|suchen||||h|to look for|chercher|Ich suche eine neue Wohnung.
A2|zeigen||||h|to show|montrer|Kannst du mir den Weg zeigen?
A2|gewinnen||gewann|gewonnen|h|to win|gagner|Wer hat das Spiel gewonnen?
A2|verlieren||verlor|verloren|h|to lose|perdre|Ich habe meinen Schlüssel verloren.
A2|glauben||||h|to believe|croire|Ich glaube, es regnet bald.
A2|lachen||||h|to laugh|rire|Wir haben viel gelacht.
A2|gehören||||h|to belong|appartenir|Gehört das Buch dir?
A2|gefallen|gefällt|gefiel|gefallen|h|to please (to like)|plaire|Das Kleid gefällt mir sehr.
A2|schmecken||||h|to taste (good)|avoir bon goût|Die Suppe schmeckt lecker.
B1|sich beschweren über||||h|to complain about|se plaindre de|Er beschwert sich über den Lärm.
B1|sich bewerben|bewirbt|bewarb|beworben|h|to apply (for a job)|postuler|Ich bewerbe mich um die Stelle.
B1|sich interessieren für||||h|to be interested in|s’intéresser à|Ich interessiere mich für Politik.
B1|sich erinnern an||||h|to remember|se souvenir de|Erinnerst du dich an mich?
B1|sich entscheiden||entschied|entschieden|h|to decide|se décider|Ich habe mich für das rote Auto entschieden.
B1|sich verabreden||||h|to arrange to meet|se donner rendez-vous|Wir haben uns für Freitag verabredet.
B1|sich kümmern um||||h|to take care of|s’occuper de|Wer kümmert sich um den Hund?
B1|sich gewöhnen an||||h|to get used to|s’habituer à|Ich habe mich an das Wetter gewöhnt.
B1|sich unterhalten|unterhält|unterhielt|unterhalten|h|to talk, to chat|discuter|Wir haben uns lange unterhalten.
B1|sich ärgern über||||h|to be annoyed about|s’énerver contre|Ich ärgere mich über den Stau.
B1|sich an+melden||||h|to register, to sign up|s’inscrire|Ich melde mich für den Kurs an.
B1|entwickeln||||h|to develop|développer|Die Firma entwickelt eine neue App.
B1|verbessern||||h|to improve|améliorer|Ich möchte mein Deutsch verbessern.
B1|vergleichen||verglich|verglichen|h|to compare|comparer|Wir vergleichen die Preise.
B1|empfehlen|empfiehlt|empfahl|empfohlen|h|to recommend|recommander|Kannst du mir ein Restaurant empfehlen?
B1|erreichen||||h|to reach|atteindre|Ich habe mein Ziel erreicht.
B1|beschreiben||beschrieb|beschrieben|h|to describe|décrire|Beschreiben Sie bitte das Bild.
B1|entstehen||entstand|entstanden|s|to arise, to emerge|naître, se former|So entstehen Missverständnisse.
B1|erfahren|erfährt|erfuhr|erfahren|h|to find out|apprendre (une nouvelle)|Ich habe es von meiner Schwester erfahren.
B1|teil+nehmen|nimmt|nahm|teilgenommen|h|to take part|participer|Ich nehme an einem Kurs teil.
B1|unterschreiben||unterschrieb|unterschrieben|h|to sign|signer|Bitte unterschreiben Sie hier.
B1|überweisen||überwies|überwiesen|h|to transfer (money)|virer (de l’argent)|Ich überweise das Geld morgen.
B1|kündigen||||h|to cancel; to quit|résilier; démissionner|Er hat seine Stelle gekündigt.
B1|verdienen||||h|to earn|gagner (de l’argent)|Sie verdient gut.
B1|sparen||||h|to save (money)|économiser|Wir sparen für ein Auto.
B1|leihen||lieh|geliehen|h|to lend; to borrow|prêter; emprunter|Kannst du mir dein Fahrrad leihen?
B1|ab+holen||||h|to pick up|aller chercher|Ich hole dich vom Bahnhof ab.
B1|vor+schlagen|schlägt|schlug|vorgeschlagen|h|to suggest|proposer|Ich schlage vor, wir gehen ins Kino.
B1|statt+finden||fand|stattgefunden|h|to take place|avoir lieu|Das Konzert findet im Park statt.
B1|aus+füllen||||h|to fill in (a form)|remplir|Bitte füllen Sie das Formular aus.
B1|zu+nehmen|nimmt|nahm|zugenommen|h|to gain weight; to increase|grossir; augmenter|Im Urlaub habe ich zugenommen.
B1|ab+nehmen|nimmt|nahm|abgenommen|h|to lose weight; to decrease|maigrir; diminuer|Er möchte fünf Kilo abnehmen.
B1|erledigen||||h|to take care of, to get done|régler, faire|Ich muss heute noch viel erledigen.
B1|behalten|behält|behielt|behalten|h|to keep|garder|Du kannst das Buch behalten.
B1|verlassen|verlässt|verließ|verlassen|h|to leave|quitter|Er verlässt das Haus um acht.
B1|riechen||roch|gerochen|h|to smell|sentir|Hier riecht es nach Kaffee.
B1|fühlen||||h|to feel|sentir, ressentir|Ich fühle mich heute nicht gut.
B1|wählen||||h|to choose; to vote|choisir; voter|Wen wählst du?
B1|beraten|berät|beriet|beraten|h|to advise|conseiller|Die Verkäuferin hat mich gut beraten.
B1|bitten||bat|gebeten|h|to ask (for), to request|demander, prier|Ich bitte dich um Hilfe.
B1|reparieren||||h|to repair|réparer|Kannst du mein Fahrrad reparieren?
B2|beeinflussen||||h|to influence|influencer|Werbung beeinflusst unser Verhalten.
B2|berücksichtigen||||h|to take into account|tenir compte de|Wir müssen alle Faktoren berücksichtigen.
B2|beurteilen||||h|to judge, to assess|juger, évaluer|Das kann ich nicht beurteilen.
B2|bewältigen||||h|to cope with, to master|surmonter|Sie hat die Krise gut bewältigt.
B2|ermöglichen||||h|to make possible|permettre|Das Stipendium ermöglicht ihr das Studium.
B2|verursachen||||h|to cause|causer|Der Sturm hat große Schäden verursacht.
B2|vermeiden||vermied|vermieden|h|to avoid|éviter|Wir sollten Fehler vermeiden.
B2|verzichten||||h|to do without|renoncer à|Ich verzichte auf Zucker.
B2|sich befinden||befand|befunden|h|to be located|se trouver|Das Büro befindet sich im zweiten Stock.
B2|sich beziehen auf||bezog|bezogen|h|to refer to|se référer à|Ich beziehe mich auf Ihren Brief.
B2|sich ergeben|ergibt|ergab|ergeben|h|to result, to arise|résulter|Daraus ergibt sich ein Problem.
B2|sich ein+setzen für||||h|to stand up for|s’engager pour|Sie setzt sich für den Tierschutz ein.
B2|sich auseinander+setzen mit||||h|to deal with, to engage with|se confronter à|Wir setzen uns mit dem Thema auseinander.
B2|bestehen||bestand|bestanden|h|to pass (an exam); to exist|réussir; exister|Ich habe die Prüfung bestanden.
B2|betragen|beträgt|betrug|betragen|h|to amount to|s’élever à|Die Miete beträgt 800 Euro.
B2|enthalten|enthält|enthielt|enthalten|h|to contain|contenir|Das Getränk enthält viel Zucker.
B2|entsprechen|entspricht|entsprach|entsprochen|h|to correspond to|correspondre à|Das entspricht nicht meinen Erwartungen.
B2|erwarten||||h|to expect|s’attendre à|Ich erwarte eine Antwort bis Freitag.
B2|fördern||||h|to promote, to support|encourager, soutenir|Die Stadt fördert junge Künstler.
B2|fordern||||h|to demand|exiger|Die Gewerkschaft fordert mehr Lohn.
B2|gelten|gilt|galt|gegolten|h|to be valid; to be considered|être valable|Das Ticket gilt für zwei Tage.
B2|her+stellen||||h|to produce, to manufacture|fabriquer|Die Firma stellt Möbel her.
B2|nach+denken||dachte|nachgedacht|h|to think about|réfléchir|Ich muss darüber nachdenken.
B2|überzeugen||||h|to convince|convaincre|Seine Argumente haben mich überzeugt.
B2|unterstützen||||h|to support|soutenir|Meine Eltern unterstützen mich.
B2|untersuchen||||h|to examine, to investigate|examiner, enquêter|Der Arzt untersucht den Patienten.
B2|veröffentlichen||||h|to publish|publier|Die Studie wurde letzte Woche veröffentlicht.
B2|verhandeln||||h|to negotiate|négocier|Wir verhandeln über den Preis.
B2|verlangen||||h|to demand, to ask for|exiger|Das ist zu viel verlangt.
B2|vertreten|vertritt|vertrat|vertreten|h|to represent; to stand in for|représenter; remplacer|Wer vertritt Sie im Urlaub?
B2|zu+stimmen||||h|to agree|être d’accord|Da stimme ich dir zu.
B2|ab+lehnen||||h|to reject|refuser|Sie hat das Angebot abgelehnt.
B2|an+erkennen||erkannte|anerkannt|h|to recognise, to acknowledge|reconnaître|Der Abschluss wird in Deutschland anerkannt.
B2|sich aus+wirken auf||||h|to have an effect on|avoir un effet sur|Das wirkt sich auf die Preise aus.
B2|durch+führen||||h|to carry out|réaliser|Wir führen eine Umfrage durch.
B2|fest+stellen||||h|to establish, to notice|constater|Ich habe einen Fehler festgestellt.
B2|zurück+treten|tritt|trat|zurückgetreten|s|to resign; to step back|démissionner; reculer|Der Minister ist zurückgetreten.
B2|wahr+nehmen|nimmt|nahm|wahrgenommen|h|to perceive|percevoir|Ich habe den Geruch nicht wahrgenommen.
B2|vor+kommen||kam|vorgekommen|s|to occur; to seem|arriver; sembler|So etwas kommt vor.
B2|sich bemühen um||||h|to make an effort|s’efforcer de|Ich bemühe mich um eine Lösung.
B2|sich weigern||||h|to refuse|refuser de|Er weigert sich, das zu bezahlen."""

_ADJECTIVES = """A1|groß|big, tall|grand|Unser Haus ist sehr groß.
A1|klein|small|petit|Die Wohnung ist klein, aber gemütlich.
A1|gut|good|bon, bien|Das Essen ist sehr gut.
A1|schlecht|bad|mauvais|Das Wetter ist heute schlecht.
A1|neu|new|nouveau|Ich habe ein neues Handy.
A1|alt|old|vieux, âgé|Wie alt bist du?
A1|jung|young|jeune|Meine Lehrerin ist noch jung.
A1|schön|beautiful, nice|beau|Was für ein schöner Tag!
A1|teuer|expensive|cher|Das Hotel ist zu teuer.
A1|billig|cheap|bon marché|Die Schuhe waren sehr billig.
A1|warm|warm|chaud|Heute ist es warm.
A1|kalt|cold|froid|Im Winter ist es sehr kalt.
A1|schnell|fast|rapide|Der Zug ist sehr schnell.
A1|langsam|slow|lent|Bitte sprechen Sie langsam.
A1|müde|tired|fatigué|Nach der Arbeit bin ich müde.
A1|krank|ill, sick|malade|Mein Sohn ist krank.
A1|glücklich|happy|heureux|Sie ist sehr glücklich.
A1|lang|long|long|Der Film war zu lang.
A1|kurz|short|court|Ich habe kurze Haare.
A1|früh|early|tôt|Morgen muss ich früh aufstehen.
A1|spät|late|tard|Es ist schon spät.
A1|leicht|easy; light|facile; léger|Die Aufgabe ist leicht.
A1|schwer|difficult; heavy|difficile; lourd|Der Koffer ist sehr schwer.
A1|richtig|right, correct|juste, correct|Die Antwort ist richtig.
A1|falsch|wrong|faux|Das ist leider falsch.
A2|wichtig|important|important|Das ist eine wichtige Frage.
A2|interessant|interesting|intéressant|Der Film war sehr interessant.
A2|langweilig|boring|ennuyeux|Die Party war langweilig.
A2|gesund|healthy|sain, en bonne santé|Gemüse ist gesund.
A2|freundlich|friendly|aimable|Die Verkäuferin war sehr freundlich.
A2|höflich|polite|poli|Er ist immer sehr höflich.
A2|ruhig|quiet, calm|calme|Unsere Straße ist sehr ruhig.
A2|laut|loud|bruyant, fort|Die Musik ist zu laut.
A2|voll|full|plein|Der Bus ist voll.
A2|leer|empty|vide|Der Kühlschrank ist leer.
A2|sauber|clean|propre|Die Küche ist sauber.
A2|schmutzig|dirty|sale|Deine Schuhe sind schmutzig.
A2|bequem|comfortable|confortable|Das Sofa ist sehr bequem.
A2|gefährlich|dangerous|dangereux|Diese Straße ist gefährlich.
A2|pünktlich|punctual, on time|ponctuel, à l’heure|Der Zug ist pünktlich.
A2|fertig|finished, ready|fini, prêt|Bist du fertig?
A2|zufrieden|satisfied|satisfait|Ich bin mit dem Ergebnis zufrieden.
A2|traurig|sad|triste|Warum bist du so traurig?
A2|lustig|funny|drôle|Der Film war sehr lustig.
A2|nett|nice, kind|gentil|Deine Eltern sind sehr nett.
A2|hell|bright, light|clair|Die Wohnung ist schön hell.
A2|dunkel|dark|sombre|Im Winter wird es früh dunkel.
A2|bekannt|well-known|connu|Der Sänger ist sehr bekannt.
A2|möglich|possible|possible|Ist das möglich?
A2|ledig|single (unmarried)|célibataire|Ich bin ledig.
B1|ehrlich|honest|honnête|Sei bitte ehrlich zu mir.
B1|zuverlässig|reliable|fiable|Er ist ein zuverlässiger Kollege.
B1|selbstständig|independent; self-employed|autonome; indépendant|Sie arbeitet sehr selbstständig.
B1|neugierig|curious|curieux|Kinder sind neugierig.
B1|ängstlich|anxious, fearful|craintif|Der Hund ist sehr ängstlich.
B1|eifersüchtig|jealous|jaloux|Er ist schnell eifersüchtig.
B1|geduldig|patient|patient|Unsere Lehrerin ist sehr geduldig.
B1|anstrengend|exhausting|épuisant|Die Reise war anstrengend.
B1|notwendig|necessary|nécessaire|Ist das wirklich notwendig?
B1|wahrscheinlich|probably, likely|probablement|Wahrscheinlich regnet es morgen.
B1|sicher|safe; sure|sûr|Bist du sicher?
B1|ähnlich|similar|semblable|Die beiden Schwestern sind sich sehr ähnlich.
B1|verschieden|different|différent|Wir haben verschiedene Meinungen.
B1|öffentlich|public|public|Ich fahre mit öffentlichen Verkehrsmitteln.
B1|privat|private|privé|Das ist eine private Frage.
B1|kostenlos|free (of charge)|gratuit|Der Eintritt ist kostenlos.
B1|günstig|reasonably priced; favourable|avantageux|Das Angebot ist sehr günstig.
B1|vorsichtig|careful|prudent|Sei vorsichtig auf der Straße!
B1|enttäuscht|disappointed|déçu|Ich bin von dem Film enttäuscht.
B1|überrascht|surprised|surpris|Wir waren sehr überrascht.
B1|erfolgreich|successful|qui a du succès|Sie ist eine erfolgreiche Ärztin.
B1|ordentlich|tidy, neat|ordonné, soigné|Sein Zimmer ist immer ordentlich.
B1|gemütlich|cosy|douillet, agréable|Das Café ist sehr gemütlich.
B1|deutlich|clear, distinct|clair, net|Bitte sprechen Sie deutlich.
B1|freiwillig|voluntary|volontaire, bénévole|Er arbeitet freiwillig im Tierheim.
B2|nachhaltig|sustainable|durable|Wir sollten nachhaltiger leben.
B2|umweltfreundlich|environmentally friendly|écologique|Das Fahrrad ist umweltfreundlich.
B2|zuständig|responsible (in charge)|compétent, responsable|Wer ist dafür zuständig?
B2|vorhanden|available, existing|disponible, existant|Alle Unterlagen sind vorhanden.
B2|erforderlich|required|requis|Ein Visum ist erforderlich.
B2|vergleichbar|comparable|comparable|Die Preise sind vergleichbar.
B2|unabhängig|independent|indépendant|Sie ist finanziell unabhängig.
B2|abhängig|dependent|dépendant|Das ist vom Wetter abhängig.
B2|offensichtlich|obvious|évident|Das ist doch offensichtlich.
B2|ausführlich|detailed|détaillé|Er hat alles ausführlich erklärt.
B2|überzeugend|convincing|convaincant|Ihre Argumente sind überzeugend.
B2|wirksam|effective|efficace|Das Medikament ist sehr wirksam.
B2|sachlich|objective, factual|objectif, factuel|Bitte bleiben Sie sachlich.
B2|vielfältig|diverse, varied|varié|Das Angebot ist sehr vielfältig.
B2|gleichzeitig|simultaneous(ly)|simultané(ment)|Ich kann nicht zwei Dinge gleichzeitig tun.
B2|vorläufig|provisional, temporary|provisoire|Das ist nur eine vorläufige Lösung.
B2|ehrgeizig|ambitious|ambitieux|Sie ist sehr ehrgeizig.
B2|gewissenhaft|conscientious|consciencieux|Er arbeitet sehr gewissenhaft.
B2|zurückhaltend|reserved|réservé|Am Anfang war sie etwas zurückhaltend.
B2|selbstbewusst|self-confident|sûr de soi|Er tritt sehr selbstbewusst auf.
B2|anspruchsvoll|demanding|exigeant|Der Job ist anspruchsvoll.
B2|bedeutend|significant, important|important, considérable|Das ist ein bedeutender Unterschied.
B2|entscheidend|decisive|décisif|Das ist der entscheidende Punkt.
B2|eindeutig|clear, unambiguous|sans ambiguïté|Die Antwort ist eindeutig.
B2|vorübergehend|temporary|temporaire|Das Geschäft ist vorübergehend geschlossen."""

_PHRASES = """A2|idiom|Daumen drücken|to keep one’s fingers crossed|croiser les doigts|lit. “to press the thumbs”|Ich drücke dir die Daumen!
A2|pattern|weil …|because …|parce que …|the conjugated verb goes to the end|Ich bleibe zu Hause, weil ich krank bin.
B1|idiom|Ich verstehe nur Bahnhof|it’s all Greek to me|c’est du chinois pour moi|lit. “I only understand train station”|In Physik verstehe ich nur Bahnhof.
B1|idiom|ins Fettnäpfchen treten|to put one’s foot in it|faire une gaffe|lit. “to step into the little grease pot”|Auf der Party bin ich ins Fettnäpfchen getreten.
B1|pattern|je … desto …|the more … the more …|plus … plus …|je + comparative … verb at end, desto + comparative + verb|Je mehr ich übe, desto besser spreche ich.
B1|pattern|sowohl … als auch …|both … and …|aussi bien … que …|links two equal elements|Sie spricht sowohl Englisch als auch Französisch.
B2|idiom|in Kauf nehmen|to accept (a downside)|accepter (un inconvénient)||Wir nehmen die Verspätung in Kauf.
B2|idiom|den Nagel auf den Kopf treffen|to hit the nail on the head|mettre le doigt dessus|same image as in English|Mit dieser Analyse hast du den Nagel auf den Kopf getroffen.
B2|pattern|weder … noch …|neither … nor …|ni … ni …|already negative: no extra “nicht”|Ich trinke weder Kaffee noch Tee.
B2|pattern|zwar …, aber …|admittedly …, but …|certes …, mais …|zwar sits after the verb, aber opens the second part|Das Hotel ist zwar teuer, aber sehr schön.
C1|idiom|etw. in Frage stellen|to call into question|remettre en question||Sie stellt die Methode in Frage.
C1|idiom|jemandem einen Bären aufbinden|to pull someone’s leg|raconter des salades à qn|lit. “to tie a bear onto someone”|Du willst mir doch einen Bären aufbinden!
C1|idiom|auf dem Holzweg sein|to be on the wrong track|faire fausse route|lit. “to be on the logging path”|Mit dieser Theorie bist du auf dem Holzweg.
C1|pattern|es sei denn, …|unless …|à moins que …|main-clause word order: verb in 2nd position|Wir kommen, es sei denn, es regnet.
C1|pattern|ohne dass …|without (someone) doing …|sans que …|subordinate clause, verb at the end|Er ging, ohne dass jemand es merkte."""


def _entry(
    lvl: str, type_: str, word: str, en: str, fr: str, sents: str, art: str = "", plural: str = "", note: str = ""
) -> dict:
    return {
        "lvl": lvl,
        "type": type_,
        "art": art,
        "word": word,
        "plural": plural,
        "en": en,
        "fr": fr,
        "note": note,
        "sents": sents,
    }


def _verb_key(infinitive: str) -> tuple[str, str]:
    """("aufstehen", "auf") from "sich auf+stehen für": the dictionary key and the separable prefix."""
    tokens = infinitive.split()
    verb = tokens[1] if tokens[0] == "sich" else tokens[0]
    prefix, _, _ = verb.rpartition("+")
    return verb.replace("+", ""), prefix


def _parse() -> tuple[list[dict], dict[str, VerbParts]]:
    out: list[dict] = []
    verbs: dict[str, VerbParts] = {}
    nouns, verb_lines, adjectives, phrases = (
        [line for part in parts for line in part.splitlines()]
        for parts in (
            (_NOUNS, seed_more.NOUNS, seed_everyday.NOUNS),
            (_VERBS, seed_more.VERBS, seed_everyday.VERBS),
            (_ADJECTIVES, seed_more.ADJECTIVES, seed_everyday.ADJECTIVES),
            (_PHRASES, seed_more.PHRASES, seed_everyday.PHRASES, seed_idioms.PHRASES),
        )
    )
    for line in nouns:
        lvl, art, word, plural, en, fr, sents = line.split("|")
        out.append(_entry(lvl, "word", word, en, fr, sents, art=art, plural=plural))
    for line in verb_lines:
        lvl, inf, pres3, prat, pp, aux, en, fr, sents = line.split("|")
        key, prefix = _verb_key(inf)
        verbs[key] = VerbParts(pres3=pres3, prat=prat, pp=pp, aux="sein" if aux == "s" else "haben", prefix=prefix)
        out.append(_entry(lvl, "verb", inf.replace("+", ""), en, fr, sents))
    for line in adjectives:
        lvl, word, en, fr, sents = line.split("|")
        out.append(_entry(lvl, "adj", word, en, fr, sents))
    for line in seed_everyday.WORDS.splitlines():  # adverbs, prepositions, …: no article, no plural
        lvl, word, en, fr, note, sents = line.split("|")
        out.append(_entry(lvl, "word", word, en, fr, sents, note=note))
    for line in phrases:
        lvl, typ, word, en, fr, note, sents = line.split("|")
        out.append(_entry(lvl, typ, word, en, fr, sents, note=note))
    return out, verbs


_STARTERS, DE_VERBS = _parse()


def _with_determiners(lang: str, rest: list[dict]) -> list[dict]:
    """The determiners (with all their forms) first: they replace a plain entry of the same word (welcher)."""
    first = determiners.entries(lang)
    taken = {(e["word"].lower(), e["art"]) for e in first}
    return first + [e for e in rest if (e["word"].lower(), e["art"]) not in taken]


SEED: dict[str, list[dict]] = {
    lang: _with_determiners(lang, entries)
    for lang, entries in ({"de": _STARTERS} | {x: seed_world.entries(x) for x in seed_world.LISTS}).items()
}


def starters(lang: str) -> list[dict]:
    """The starter entries of a language, with their German and Italian translations (data/translations)."""
    return _with_translations(lang)


@cache
def _with_translations(lang: str) -> list[dict]:
    return translations.add(lang, SEED.get(lang, []))
