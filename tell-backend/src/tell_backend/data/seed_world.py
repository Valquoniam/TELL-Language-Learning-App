"""Starter lists for Spanish, Italian, Portuguese (European), Swedish and Dutch: the everyday core here, the rest up
to C1 in seed_world_more.py (about 200 entries per language).

One entry per line: level|kind|article|word|plural|English|French|example sentence ("-" = empty).
kind: n = noun, v = verb (infinitive), a = adjective, i = idiom, p = construction. Verb tables and other forms come
from the AI when a card is opened (only German has rule-based forms)."""

from . import bulk, examples
from . import seed_world_more as more

ES = """
A1|n|la|casa|casas|house|maison|-
A1|n|el|perro|perros|dog|chien|-
A1|n|el|gato|gatos|cat|chat|-
A1|n|el|libro|libros|book|livre|-
A1|n|la|mesa|mesas|table|table|-
A1|n|la|silla|sillas|chair|chaise|-
A1|n|el|coche|coches|car|voiture|-
A1|n|la|ciudad|ciudades|city|ville|-
A1|n|la|calle|calles|street|rue|-
A1|n|la|tienda|tiendas|shop|magasin|-
A1|n|el|trabajo|trabajos|work, job|travail|-
A1|n|la|escuela|escuelas|school|école|-
A1|n|el|amigo|amigos|friend|ami|-
A1|n|la|familia|familias|family|famille|-
A1|n|la|madre|madres|mother|mère|-
A1|n|el|padre|padres|father|père|-
A1|n|el|hermano|hermanos|brother|frère|-
A1|n|la|hermana|hermanas|sister|sœur|-
A1|n|el|hijo|hijos|son|fils|-
A1|n|la|hija|hijas|daughter|fille|-
A1|n|el|día|días|day|jour|-
A1|n|la|noche|noches|night|nuit|-
A1|n|la|mañana|mañanas|morning|matin|-
A1|n|la|semana|semanas|week|semaine|-
A1|n|el|mes|meses|month|mois|-
A1|n|el|año|años|year|an, année|-
A1|n|la|hora|horas|hour|heure|-
A1|n|la|comida|comidas|food, meal|nourriture, repas|-
A1|n|el|pan|panes|bread|pain|-
A1|n|la|leche|-|milk|lait|-
A1|n|el|café|cafés|coffee|café|-
A1|n|la|cerveza|cervezas|beer|bière|-
A1|n|el|vino|vinos|wine|vin|-
A1|n|la|manzana|manzanas|apple|pomme|-
A1|n|el|dinero|-|money|argent|-
A1|n|la|ventana|ventanas|window|fenêtre|-
A1|n|la|puerta|puertas|door|porte|-
A1|n|la|cama|camas|bed|lit|-
A1|n|la|cocina|cocinas|kitchen|cuisine|-
A1|n|el|baño|baños|bathroom|salle de bains|-
A1|n|la|habitación|habitaciones|room, bedroom|chambre|-
A1|n|el|tren|trenes|train|train|-
A1|n|el|avión|aviones|plane|avion|-
A1|n|la|playa|playas|beach|plage|-
A1|n|el|mar|mares|sea|mer|-
A1|n|el|país|países|country|pays|-
A1|n|el|idioma|idiomas|language|langue|-
A1|n|la|pregunta|preguntas|question|question|-
A1|n|la|mano|manos|hand|main|-
A1|n|la|cabeza|cabezas|head|tête|-
A2|n|el|tiempo|tiempos|time; weather|temps|-
A2|n|el|viaje|viajes|trip, journey|voyage|-
A2|n|la|montaña|montañas|mountain|montagne|-
A2|n|la|respuesta|respuestas|answer|réponse|-
A2|n|el|problema|problemas|problem|problème|-
A2|n|el|ojo|ojos|eye|œil|-
A2|n|el|corazón|corazones|heart|cœur|-
A2|n|el|médico|médicos|doctor|médecin|-
A2|n|el|hospital|hospitales|hospital|hôpital|-
A2|n|la|cuenta|cuentas|bill, account|addition, compte|-
A2|n|el|billete|billetes|ticket; banknote|billet|-
A2|n|la|llave|llaves|key|clé|-
A2|n|el|reloj|relojes|watch, clock|montre, horloge|-
A2|n|el|zapato|zapatos|shoe|chaussure|-
A2|n|el|regalo|regalos|present, gift|cadeau|-
A2|n|el|precio|precios|price|prix|-
A1|v||ser||to be (permanent)|être|Soy de Francia.
A1|v||estar||to be (state, place)|être (état, lieu)|Estoy cansado.
A1|v||tener||to have|avoir|Tengo dos hermanos.
A1|v||hacer||to do, to make|faire|¿Qué haces hoy?
A1|v||ir||to go|aller|Vamos a la playa.
A1|v||venir||to come|venir|¿Vienes conmigo?
A1|v||poder||can, to be able to|pouvoir|¿Puedo abrir la ventana?
A1|v||querer||to want; to love|vouloir; aimer|Quiero un café, por favor.
A1|v||saber||to know (a fact, how to)|savoir|No sé dónde está.
A1|v||decir||to say, to tell|dire|¿Qué dice?
A1|v||hablar||to speak|parler|Hablo un poco de español.
A1|v||comer||to eat|manger|Comemos a las dos.
A1|v||beber||to drink|boire|Bebo mucha agua.
A1|v||vivir||to live|vivre, habiter|Vivo en Madrid.
A1|v||trabajar||to work|travailler|Trabaja en un hospital.
A1|v||estudiar||to study|étudier|Estudio español.
A1|v||comprar||to buy|acheter|Compro pan cada día.
A1|v||llamarse||to be called|s’appeler|Me llamo Valentin.
A1|v||gustar||to please (me gusta = I like)|plaire (me gusta = j’aime)|Me gusta el café.
A2|v||buscar||to look for|chercher|Busco mis llaves.
A2|v||encontrar||to find|trouver|No encuentro el billete.
A2|v||pensar||to think|penser|Pienso en ti.
A2|v||dormir||to sleep|dormir|Duermo ocho horas.
A2|v||salir||to go out, to leave|sortir, partir|Salimos esta noche.
A2|v||volver||to come back|revenir|Vuelvo a las seis.
A2|v||entender||to understand|comprendre|No entiendo la pregunta.
A2|v||necesitar||to need|avoir besoin de|Necesito ayuda.
A2|v||ayudar||to help|aider|¿Me ayudas?
A2|v||esperar||to wait; to hope|attendre; espérer|Te espero aquí.
A2|v||pagar||to pay|payer|Pago yo.
A2|v||abrir||to open|ouvrir|Abre la puerta.
A2|v||cerrar||to close|fermer|La tienda cierra a las ocho.
A2|v||empezar||to start|commencer|La clase empieza ahora.
A2|v||conocer||to know (a person, a place)|connaître|¿Conoces a mi hermana?
A1|a||grande||big|grand|Es una casa grande.
A1|a||pequeño||small|petit|Tengo un perro pequeño.
A1|a||bueno||good|bon|Es un buen libro.
A1|a||malo||bad|mauvais|Hace mal tiempo.
A1|a||nuevo||new|nouveau|Tengo un coche nuevo.
A1|a||viejo||old|vieux|Es un edificio viejo.
A1|a||caro||expensive|cher|El vino es caro.
A1|a||barato||cheap|bon marché|Este hotel es barato.
A1|a||fácil||easy|facile|Es muy fácil.
A1|a||difícil||difficult|difficile|El examen es difícil.
A1|a||bonito||pretty, nice|joli|¡Qué ciudad tan bonita!
A1|a||cansado||tired|fatigué|Estoy muy cansada.
A1|a||feliz||happy|heureux|Soy feliz aquí.
A1|a||triste||sad|triste|¿Por qué estás triste?
A2|a||rápido||fast|rapide|El tren es rápido.
A2|a||lento||slow|lent|Internet es muy lento.
A2|a||caliente||hot|chaud|El café está caliente.
A2|a||frío||cold|froid|El agua está fría.
A2|a||lleno||full|plein|El bar está lleno.
A2|a||vacío||empty|vide|La calle está vacía.
B1|i||ser pan comido||to be a piece of cake|c’est du gâteau|El examen fue pan comido.
B1|i||costar un ojo de la cara||to cost an arm and a leg|coûter les yeux de la tête|Este piso cuesta un ojo de la cara.
B1|i||tomar el pelo||to pull someone’s leg|faire marcher quelqu’un|¡Me estás tomando el pelo!
B1|i||meter la pata||to put one’s foot in it|faire une gaffe|Metí la pata con su madre.
B1|i||estar en las nubes||to daydream|être dans la lune|Hoy estás en las nubes.
A1|p||ir a + infinitivo||to be going to (near future)|aller + infinitif|Voy a llamar a mi madre.
A2|p||tener que + infinitivo||to have to|devoir|Tengo que trabajar mañana.
A2|p||acabar de + infinitivo||to have just done|venir de + infinitif|Acabo de llegar.
"""

IT = """
A1|n|la|casa|case|house|maison|-
A1|n|il|cane|cani|dog|chien|-
A1|n|il|gatto|gatti|cat|chat|-
A1|n|il|libro|libri|book|livre|-
A1|n|il|tavolo|tavoli|table|table|-
A1|n|la|sedia|sedie|chair|chaise|-
A1|n|la|macchina|macchine|car|voiture|-
A1|n|la|città|città|city|ville|-
A1|n|la|strada|strade|street, road|rue, route|-
A1|n|il|negozio|negozi|shop|magasin|-
A1|n|il|lavoro|lavori|work, job|travail|-
A1|n|la|scuola|scuole|school|école|-
A1|n|l’|amico|amici|friend|ami|-
A1|n|la|famiglia|famiglie|family|famille|-
A1|n|la|madre|madri|mother|mère|-
A1|n|il|padre|padri|father|père|-
A1|n|il|fratello|fratelli|brother|frère|-
A1|n|la|sorella|sorelle|sister|sœur|-
A1|n|il|figlio|figli|son|fils|-
A1|n|la|figlia|figlie|daughter|fille|-
A1|n|il|giorno|giorni|day|jour|-
A1|n|la|notte|notti|night|nuit|-
A1|n|la|mattina|mattine|morning|matin|-
A1|n|la|settimana|settimane|week|semaine|-
A1|n|il|mese|mesi|month|mois|-
A1|n|l’|anno|anni|year|an, année|-
A1|n|l’|ora|ore|hour|heure|-
A1|n|il|pane|pani|bread|pain|-
A1|n|il|latte|-|milk|lait|-
A1|n|il|caffè|caffè|coffee|café|-
A1|n|la|birra|birre|beer|bière|-
A1|n|il|vino|vini|wine|vin|-
A1|n|la|mela|mele|apple|pomme|-
A1|n|l’|acqua|-|water|eau|-
A1|n|la|finestra|finestre|window|fenêtre|-
A1|n|la|porta|porte|door|porte|-
A1|n|il|letto|letti|bed|lit|-
A1|n|la|cucina|cucine|kitchen|cuisine|-
A1|n|il|bagno|bagni|bathroom|salle de bains|-
A1|n|la|camera|camere|room, bedroom|chambre|-
A1|n|il|treno|treni|train|train|-
A1|n|l’|aereo|aerei|plane|avion|-
A1|n|la|spiaggia|spiagge|beach|plage|-
A1|n|il|mare|mari|sea|mer|-
A1|n|la|lingua|lingue|language; tongue|langue|-
A1|n|la|domanda|domande|question|question|-
A1|n|la|mano|mani|hand|main|-
A1|n|la|testa|teste|head|tête|-
A1|n|lo|studente|studenti|student|étudiant|-
A1|n|lo|zaino|zaini|backpack|sac à dos|-
A2|n|il|tempo|tempi|time; weather|temps|-
A2|n|il|viaggio|viaggi|trip, journey|voyage|-
A2|n|la|montagna|montagne|mountain|montagne|-
A2|n|il|paese|paesi|country; village|pays; village|-
A2|n|la|risposta|risposte|answer|réponse|-
A2|n|il|problema|problemi|problem|problème|-
A2|n|l’|occhio|occhi|eye|œil|-
A2|n|il|cuore|cuori|heart|cœur|-
A2|n|il|medico|medici|doctor|médecin|-
A2|n|l’|ospedale|ospedali|hospital|hôpital|-
A2|n|il|conto|conti|bill|addition|-
A2|n|il|biglietto|biglietti|ticket|billet|-
A2|n|la|chiave|chiavi|key|clé|-
A2|n|l’|orologio|orologi|watch, clock|montre, horloge|-
A2|n|la|scarpa|scarpe|shoe|chaussure|-
A2|n|il|regalo|regali|present, gift|cadeau|-
A2|n|il|prezzo|prezzi|price|prix|-
A2|n|lo|specchio|specchi|mirror|miroir|-
A1|v||essere||to be|être|Sono francese.
A1|v||avere||to have|avoir|Ho due fratelli.
A1|v||fare||to do, to make|faire|Che cosa fai stasera?
A1|v||andare||to go|aller|Andiamo al mare.
A1|v||venire||to come|venir|Vieni con me?
A1|v||potere||can, to be able to|pouvoir|Posso aprire la finestra?
A1|v||volere||to want|vouloir|Voglio un caffè, per favore.
A1|v||sapere||to know (a fact, how to)|savoir|Non so dov’è.
A1|v||dire||to say, to tell|dire|Che cosa dice?
A1|v||parlare||to speak|parler|Parlo un po’ d’italiano.
A1|v||mangiare||to eat|manger|Mangiamo alle otto.
A1|v||bere||to drink|boire|Bevo molta acqua.
A1|v||abitare||to live (somewhere)|habiter|Abito a Roma.
A1|v||lavorare||to work|travailler|Lavora in un ospedale.
A1|v||studiare||to study|étudier|Studio l’italiano.
A1|v||comprare||to buy|acheter|Compro il pane ogni giorno.
A1|v||chiamarsi||to be called|s’appeler|Mi chiamo Valentin.
A1|v||piacere||to please (mi piace = I like)|plaire (mi piace = j’aime)|Mi piace la pizza.
A2|v||cercare||to look for|chercher|Cerco le chiavi.
A2|v||trovare||to find|trouver|Non trovo il biglietto.
A2|v||pensare||to think|penser|Penso a te.
A2|v||dormire||to sleep|dormir|Dormo otto ore.
A2|v||uscire||to go out|sortir|Usciamo stasera.
A2|v||tornare||to come back|revenir, rentrer|Torno alle sei.
A2|v||capire||to understand|comprendre|Non capisco la domanda.
A2|v||aiutare||to help|aider|Mi aiuti?
A2|v||aspettare||to wait (for)|attendre|Ti aspetto qui.
A2|v||pagare||to pay|payer|Pago io.
A2|v||aprire||to open|ouvrir|Apri la porta, per favore.
A2|v||chiudere||to close|fermer|Il negozio chiude alle otto.
A2|v||cominciare||to start|commencer|Il film comincia adesso.
A2|v||conoscere||to know (a person, a place)|connaître|Conosci mia sorella?
A1|a||grande||big|grand|È una casa grande.
A1|a||piccolo||small|petit|Ho un cane piccolo.
A1|a||buono||good|bon|È un buon libro.
A1|a||cattivo||bad, nasty|mauvais, méchant|Che tempo cattivo!
A1|a||nuovo||new|nouveau|Ho una macchina nuova.
A1|a||vecchio||old|vieux|È un palazzo vecchio.
A1|a||caro||expensive; dear|cher|Il vino è caro.
A1|a||facile||easy|facile|È molto facile.
A1|a||difficile||difficult|difficile|L’esame è difficile.
A1|a||bello||beautiful, nice|beau|Che bella città!
A1|a||stanco||tired|fatigué|Sono molto stanca.
A1|a||felice||happy|heureux|Sono felice qui.
A1|a||triste||sad|triste|Perché sei triste?
A2|a||brutto||ugly; bad|laid; mauvais|Che brutto tempo!
A2|a||veloce||fast|rapide|Il treno è veloce.
A2|a||lento||slow|lent|Internet è lentissimo.
A2|a||caldo||hot, warm|chaud|Il caffè è caldo.
A2|a||freddo||cold|froid|L’acqua è fredda.
A2|a||pieno||full|plein|Il bar è pieno.
A2|a||vuoto||empty|vide|La strada è vuota.
A2|a||economico||cheap|bon marché|Questo albergo è economico.
A2|i||in bocca al lupo||good luck (answer: crepi!)|bonne chance|In bocca al lupo per l’esame!
B1|i||non vedere l’ora||to look forward to, can’t wait|avoir hâte|Non vedo l’ora di vederti.
B1|i||costare un occhio della testa||to cost an arm and a leg|coûter les yeux de la tête|Questa borsa costa un occhio della testa.
B1|i||essere al verde||to be broke|être fauché|Questo mese sono al verde.
B1|i||avere le mani in pasta||to have a finger in every pie|être dans le coup|Lui ha le mani in pasta dappertutto.
A2|p||stare + gerundio||to be doing (right now)|être en train de|Sto mangiando.
B1|p||stare per + infinito||to be about to|être sur le point de|Sto per uscire.
A2|p||avere bisogno di||to need|avoir besoin de|Ho bisogno di aiuto.
"""

PT = """
A1|n|a|casa|casas|house|maison|-
A1|n|o|cão|cães|dog|chien|-
A1|n|o|gato|gatos|cat|chat|-
A1|n|o|livro|livros|book|livre|-
A1|n|a|mesa|mesas|table|table|-
A1|n|a|cadeira|cadeiras|chair|chaise|-
A1|n|o|carro|carros|car|voiture|-
A1|n|a|cidade|cidades|city|ville|-
A1|n|a|rua|ruas|street|rue|-
A1|n|a|loja|lojas|shop|magasin|-
A1|n|o|trabalho|trabalhos|work, job|travail|-
A1|n|a|escola|escolas|school|école|-
A1|n|o|amigo|amigos|friend|ami|-
A1|n|a|família|famílias|family|famille|-
A1|n|a|mãe|mães|mother|mère|-
A1|n|o|pai|pais|father (os pais = parents)|père (os pais = parents)|-
A1|n|o|irmão|irmãos|brother|frère|-
A1|n|a|irmã|irmãs|sister|sœur|-
A1|n|o|filho|filhos|son|fils|-
A1|n|a|filha|filhas|daughter|fille|-
A1|n|o|dia|dias|day|jour|-
A1|n|a|noite|noites|night|nuit|-
A1|n|a|manhã|manhãs|morning|matin|-
A1|n|a|semana|semanas|week|semaine|-
A1|n|o|mês|meses|month|mois|-
A1|n|o|ano|anos|year|an, année|-
A1|n|a|hora|horas|hour|heure|-
A1|n|a|comida|comidas|food, meal|nourriture, repas|-
A1|n|a|água|águas|water|eau|-
A1|n|o|pão|pães|bread|pain|-
A1|n|o|leite|-|milk|lait|-
A1|n|o|café|cafés|coffee|café|-
A1|n|a|cerveja|cervejas|beer|bière|-
A1|n|o|vinho|vinhos|wine|vin|-
A1|n|a|maçã|maçãs|apple|pomme|-
A1|n|o|dinheiro|-|money|argent|-
A1|n|a|janela|janelas|window|fenêtre|-
A1|n|a|porta|portas|door|porte|-
A1|n|a|cama|camas|bed|lit|-
A1|n|a|cozinha|cozinhas|kitchen|cuisine|-
A1|n|a|casa de banho|casas de banho|bathroom (Portugal)|salle de bains|-
A1|n|o|quarto|quartos|bedroom|chambre|-
A1|n|o|comboio|comboios|train (Portugal; Brazil: o trem)|train|-
A1|n|o|avião|aviões|plane|avion|-
A1|n|a|praia|praias|beach|plage|-
A1|n|o|mar|mares|sea|mer|-
A1|n|o|país|países|country|pays|-
A1|n|a|língua|línguas|language; tongue|langue|-
A1|n|a|pergunta|perguntas|question|question|-
A1|n|a|mão|mãos|hand|main|-
A1|n|a|cabeça|cabeças|head|tête|-
A2|n|o|tempo|tempos|time; weather|temps|-
A2|n|a|viagem|viagens|trip, journey|voyage|-
A2|n|a|montanha|montanhas|mountain|montagne|-
A2|n|a|resposta|respostas|answer|réponse|-
A2|n|o|problema|problemas|problem|problème|-
A2|n|o|olho|olhos|eye|œil|-
A2|n|o|coração|corações|heart|cœur|-
A2|n|o|médico|médicos|doctor|médecin|-
A2|n|o|hospital|hospitais|hospital|hôpital|-
A2|n|a|conta|contas|bill, account|addition, compte|-
A2|n|o|bilhete|bilhetes|ticket|billet|-
A2|n|a|chave|chaves|key|clé|-
A2|n|o|relógio|relógios|watch, clock|montre, horloge|-
A2|n|o|sapato|sapatos|shoe|chaussure|-
A2|n|o|presente|presentes|present, gift|cadeau|-
A2|n|o|preço|preços|price|prix|-
A1|v||ser||to be (permanent)|être|Sou de França.
A1|v||estar||to be (state, place)|être (état, lieu)|Estou cansado.
A1|v||ter||to have|avoir|Tenho dois irmãos.
A1|v||fazer||to do, to make|faire|O que fazes hoje?
A1|v||ir||to go|aller|Vamos à praia.
A1|v||vir||to come|venir|Vens comigo?
A1|v||poder||can, to be able to|pouvoir|Posso abrir a janela?
A1|v||querer||to want|vouloir|Quero um café, por favor.
A1|v||saber||to know (a fact, how to)|savoir|Não sei onde está.
A1|v||dizer||to say, to tell|dire|O que é que ele diz?
A1|v||falar||to speak|parler|Falo um pouco de português.
A1|v||comer||to eat|manger|Comemos às oito.
A1|v||beber||to drink|boire|Bebo muita água.
A1|v||morar||to live (somewhere)|habiter|Moro em Lisboa.
A1|v||trabalhar||to work|travailler|Trabalha num hospital.
A1|v||estudar||to study|étudier|Estudo português.
A1|v||comprar||to buy|acheter|Compro pão todos os dias.
A1|v||chamar-se||to be called|s’appeler|Chamo-me Valentin.
A1|v||gostar de||to like|aimer|Gosto muito de café.
A2|v||procurar||to look for|chercher|Procuro as minhas chaves.
A2|v||encontrar||to find; to meet|trouver; rencontrer|Não encontro o bilhete.
A2|v||pensar||to think|penser|Penso em ti.
A2|v||dormir||to sleep|dormir|Durmo oito horas.
A2|v||sair||to go out, to leave|sortir, partir|Saímos esta noite.
A2|v||voltar||to come back|revenir|Volto às seis.
A2|v||perceber||to understand (Portugal)|comprendre|Não percebo a pergunta.
A2|v||precisar de||to need|avoir besoin de|Preciso de ajuda.
A2|v||ajudar||to help|aider|Podes ajudar-me?
A2|v||esperar||to wait; to hope|attendre; espérer|Espero por ti aqui.
A2|v||pagar||to pay|payer|Pago eu.
A2|v||abrir||to open|ouvrir|Abre a porta, por favor.
A2|v||fechar||to close|fermer|A loja fecha às oito.
A2|v||começar||to start|commencer|O filme começa agora.
A2|v||conhecer||to know (a person, a place)|connaître|Conheces a minha irmã?
A1|a||grande||big|grand|É uma casa grande.
A1|a||pequeno||small|petit|Tenho um cão pequeno.
A1|a||bom||good|bon|É um bom livro.
A1|a||mau||bad|mauvais|Está mau tempo.
A1|a||novo||new; young|nouveau; jeune|Tenho um carro novo.
A1|a||velho||old|vieux|É um prédio velho.
A1|a||caro||expensive|cher|O vinho é caro.
A1|a||barato||cheap|bon marché|Este hotel é barato.
A1|a||fácil||easy|facile|É muito fácil.
A1|a||difícil||difficult|difficile|O exame é difícil.
A1|a||bonito||pretty, nice|joli|Que cidade tão bonita!
A1|a||cansado||tired|fatigué|Estou muito cansada.
A1|a||feliz||happy|heureux|Sou feliz aqui.
A1|a||triste||sad|triste|Porque estás triste?
A2|a||feio||ugly|laid|O prédio é feio.
A2|a||rápido||fast|rapide|O comboio é rápido.
A2|a||lento||slow|lent|A internet está muito lenta.
A2|a||quente||hot|chaud|O café está quente.
A2|a||frio||cold|froid|A água está fria.
A2|a||cheio||full|plein|O bar está cheio.
A2|a||vazio||empty|vide|A rua está vazia.
B1|i||ser canja||to be a piece of cake|c’est du gâteau|O exame foi canja.
B1|i||custar os olhos da cara||to cost an arm and a leg|coûter les yeux de la tête|Esta casa custa os olhos da cara.
B1|i||pagar o pato||to take the blame (for others)|payer les pots cassés|Foi ele que pagou o pato.
B1|i||ficar a ver navios||to be left empty-handed|rester le bec dans l’eau|Cheguei tarde e fiquei a ver navios.
B1|i||estar com a pulga atrás da orelha||to be suspicious|avoir la puce à l’oreille|Fiquei com a pulga atrás da orelha.
A1|p||ir + infinitivo||to be going to (near future)|aller + infinitif|Vou ligar à minha mãe.
A2|p||estar a + infinitivo||to be doing (Portugal)|être en train de|Estou a comer.
A2|p||acabar de + infinitivo||to have just done|venir de + infinitif|Acabei de chegar.
A2|p||ter de + infinitivo||to have to|devoir|Tenho de trabalhar amanhã.
"""

SV = """
A1|n|ett|hus|hus|house|maison|-
A1|n|en|hund|hundar|dog|chien|-
A1|n|en|katt|katter|cat|chat|-
A1|n|en|bok|böcker|book|livre|-
A1|n|ett|bord|bord|table|table|-
A1|n|en|stol|stolar|chair|chaise|-
A1|n|en|bil|bilar|car|voiture|-
A1|n|en|stad|städer|city, town|ville|-
A1|n|en|gata|gator|street|rue|-
A1|n|en|affär|affärer|shop|magasin|-
A1|n|ett|jobb|jobb|job|travail|-
A1|n|en|skola|skolor|school|école|-
A1|n|en|vän|vänner|friend|ami|-
A1|n|en|familj|familjer|family|famille|-
A1|n|en|mamma|mammor|mum, mother|maman, mère|-
A1|n|en|pappa|pappor|dad, father|papa, père|-
A1|n|en|bror|bröder|brother|frère|-
A1|n|en|syster|systrar|sister|sœur|-
A1|n|ett|barn|barn|child|enfant|-
A1|n|en|dag|dagar|day|jour|-
A1|n|en|natt|nätter|night|nuit|-
A1|n|en|morgon|morgnar|morning|matin|-
A1|n|en|vecka|veckor|week|semaine|-
A1|n|en|månad|månader|month|mois|-
A1|n|ett|år|år|year|an, année|-
A1|n|en|timme|timmar|hour|heure|-
A1|n|ett|vatten|-|water|eau|-
A1|n|ett|bröd|bröd|bread|pain|-
A1|n|en|mjölk|-|milk|lait|-
A1|n|ett|kaffe|-|coffee|café|-
A1|n|en|fika|fikor|coffee break (with something sweet)|pause café|-
A1|n|ett|äpple|äpplen|apple|pomme|-
A1|n|ett|fönster|fönster|window|fenêtre|-
A1|n|en|dörr|dörrar|door|porte|-
A1|n|en|säng|sängar|bed|lit|-
A1|n|ett|kök|kök|kitchen|cuisine|-
A1|n|ett|rum|rum|room|pièce, chambre|-
A1|n|ett|tåg|tåg|train|train|-
A1|n|ett|flygplan|flygplan|plane|avion|-
A1|n|en|strand|stränder|beach|plage|-
A1|n|ett|hav|hav|sea|mer|-
A1|n|ett|land|länder|country|pays|-
A1|n|ett|språk|språk|language|langue|-
A1|n|en|fråga|frågor|question|question|-
A1|n|en|hand|händer|hand|main|-
A1|n|ett|huvud|huvuden|head|tête|-
A2|n|ett|väder|-|weather|temps (météo)|-
A2|n|en|resa|resor|trip, journey|voyage|-
A2|n|ett|berg|berg|mountain|montagne|-
A2|n|ett|svar|svar|answer|réponse|-
A2|n|ett|problem|problem|problem|problème|-
A2|n|ett|öga|ögon|eye|œil|-
A2|n|ett|hjärta|hjärtan|heart|cœur|-
A2|n|en|läkare|läkare|doctor|médecin|-
A2|n|ett|sjukhus|sjukhus|hospital|hôpital|-
A2|n|en|nyckel|nycklar|key|clé|-
A2|n|en|klocka|klockor|clock, watch; bell|horloge, montre; cloche|-
A2|n|en|sko|skor|shoe|chaussure|-
A2|n|en|present|presenter|present, gift|cadeau|-
A2|n|ett|pris|priser|price; prize|prix|-
A2|n|en|tidning|tidningar|newspaper|journal|-
A2|n|en|sommar|somrar|summer|été|-
A2|n|en|vinter|vintrar|winter|hiver|-
A1|v||vara||to be|être|Jag är från Frankrike.
A1|v||ha||to have|avoir|Jag har två bröder.
A1|v||göra||to do, to make|faire|Vad gör du i dag?
A1|v||gå||to go (on foot), to walk|aller (à pied), marcher|Vi går till stranden.
A1|v||åka||to go (by vehicle), to travel|aller (en véhicule)|Vi åker tåg till Göteborg.
A1|v||komma||to come|venir|Kommer du med?
A1|v||kunna||can, to be able to|pouvoir|Kan jag öppna fönstret?
A1|v||vilja||to want|vouloir|Jag vill ha en kaffe, tack.
A1|v||veta||to know (a fact)|savoir|Jag vet inte var det är.
A1|v||säga||to say|dire|Vad säger hon?
A1|v||prata||to talk, to speak|parler|Jag pratar lite svenska.
A1|v||äta||to eat|manger|Vi äter klockan sex.
A1|v||dricka||to drink|boire|Jag dricker mycket vatten.
A1|v||bo||to live (somewhere)|habiter|Jag bor i Stockholm.
A1|v||arbeta||to work|travailler|Hon arbetar på ett sjukhus.
A1|v||studera||to study|étudier|Jag studerar svenska.
A1|v||köpa||to buy|acheter|Jag köper bröd varje dag.
A1|v||heta||to be called|s’appeler|Jag heter Valentin.
A1|v||tycka om||to like|aimer|Jag tycker om kaffe.
A1|v||läsa||to read|lire|Jag läser en bok.
A1|v||skriva||to write|écrire|Hon skriver ett brev.
A1|v||se||to see|voir|Ser du huset?
A1|v||ta||to take|prendre|Jag tar bussen.
A2|v||leta efter||to look for|chercher|Jag letar efter mina nycklar.
A2|v||hitta||to find|trouver|Jag hittar inte biljetten.
A2|v||tänka||to think|penser|Jag tänker på dig.
A2|v||sova||to sleep|dormir|Jag sover åtta timmar.
A2|v||förstå||to understand|comprendre|Jag förstår inte frågan.
A2|v||behöva||to need|avoir besoin de|Jag behöver hjälp.
A2|v||hjälpa||to help|aider|Kan du hjälpa mig?
A2|v||vänta||to wait|attendre|Jag väntar här.
A2|v||betala||to pay|payer|Jag betalar.
A2|v||öppna||to open|ouvrir|Öppna dörren, tack.
A2|v||stänga||to close|fermer|Affären stänger klockan åtta.
A2|v||börja||to start|commencer|Filmen börjar nu.
A2|v||känna||to know (a person); to feel|connaître; sentir|Känner du min syster?
A1|a||stor||big|grand|Det är ett stort hus.
A1|a||liten||small|petit|Jag har en liten hund.
A1|a||bra||good|bon, bien|Det är en bra bok.
A1|a||dålig||bad|mauvais|Det är dåligt väder.
A1|a||ny||new|nouveau|Jag har en ny bil.
A1|a||gammal||old|vieux|Det är ett gammalt hus.
A1|a||dyr||expensive|cher|Vinet är dyrt.
A1|a||billig||cheap|bon marché|Hotellet är billigt.
A1|a||lätt||easy; light|facile; léger|Det är mycket lätt.
A1|a||svår||difficult|difficile|Provet är svårt.
A1|a||vacker||beautiful|beau|Vilken vacker stad!
A1|a||trött||tired|fatigué|Jag är jättetrött.
A1|a||glad||happy|content, heureux|Jag är glad här.
A1|a||ledsen||sad; sorry|triste; désolé|Varför är du ledsen?
A2|a||snabb||fast|rapide|Tåget är snabbt.
A2|a||långsam||slow|lent|Internet är långsamt.
A2|a||varm||warm, hot|chaud|Kaffet är varmt.
A2|a||kall||cold|froid|Vattnet är kallt.
A2|a||full||full|plein|Baren är full.
A2|a||tom||empty|vide|Gatan är tom.
A2|a||lagom||just right, not too much|juste ce qu’il faut|Kaffet är lagom varmt.
A2|i||ingen fara||no problem, don’t worry|pas de souci|– Förlåt! – Ingen fara.
B1|i||ingen ko på isen||no need to worry (lit. no cow on the ice)|pas de quoi s’inquiéter|Ta det lugnt, det är ingen ko på isen.
B1|i||glida in på en räkmacka||to have it easy (lit. slide in on a shrimp sandwich)|avoir la vie facile|Han har glidit in på en räkmacka.
B1|i||ta det lugnt||to take it easy|se détendre, y aller doucement|Ta det lugnt, vi har tid.
A1|p||ska + infinitiv||will, going to (plans)|aller + infinitif|Jag ska ringa min mamma.
A2|p||måste + infinitiv||to have to|devoir|Jag måste jobba i morgon.
A2|p||har just + supinum||to have just done|venir de + infinitif|Jag har just kommit.
"""

_KINDS = {"n": "word", "v": "verb", "a": "adj", "i": "idiom", "p": "pattern"}
LISTS = {
    "es": ES + more.ES,
    "it": IT + more.IT,
    "pt": PT + more.PT,
    "sv": SV + more.SV,
    "nl": more.NL,
    "fr": more.FR,
    "ru": "",  # Russian has only the big list (data/bulk/ru*.py)
    "sw": "",  # so has Swahili (data/bulk/sw*.py)
}


def entries(lang: str) -> list[dict]:
    """The starter entries of one language, in the app's entry format: the first lists (8 columns, with an example
        sentence), then the big one (9 columns, with German and Italian, and a 10th with an example sentence). A word
        already listed keeps its first entry. A verb's "plural" column holds a note (Russian: its aspect partner). An entry
    without an example sentence takes the one in data/examples."""
    out: list[dict] = []
    seen: set[str] = set()
    for line in filter(str.strip, (LISTS.get(lang, "") + "\n" + bulk.text(lang)).splitlines()):
        cols = ["" if x.strip() == "-" else x.strip() for x in line.split("|")]
        if len(cols) == 8:
            lvl, kind, art, word, plural, en, fr, sent = cols
            de = it = ""
        else:
            lvl, kind, art, word, plural, en, fr, de, it = cols[:9]
            sent = cols[9] if len(cols) > 9 else ""
        if word.lower() in seen:
            continue
        seen.add(word.lower())
        note = ""
        if kind == "v" and plural:
            note, plural = plural, ""
        out.append(
            {
                "lvl": lvl,
                "type": _KINDS[kind],
                "art": art,
                "word": word,
                "plural": plural,
                "en": en,
                "fr": fr,
                "de": de,
                "it": it,
                "note": note,
                "sents": sent or examples.sentences(lang).get(word.lower(), ""),
            }
        )
    return out
