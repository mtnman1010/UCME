"""French lexical data for A3. First surface is canonical; the rest are accepted when parsing.

Choices made so that every meaning has exactly one rendering (see lang_fr.py for the grammar side):
  HOUSE is "maison". HOME is "chez moi / chez toi / chez elle ..." (the subject's own place) when it is
  the plain place of a clause, and "domicile" everywhere else ("à la maison" is read as HOUSE)
  COFFEE is "café" and CAFE is "bistrot"         (French uses "café" for both)
  STILL is "toujours" and AGAIN is "à nouveau"   ("encore" means both, so it is not accepted)
  HELLO is "salut" and GOOD_MORNING is "bonjour"
  ON_MY_WAY is "je suis en route"                ("j'arrive" is the clause "I arrive"; "en route" is "let's go")
  MEET is "rejoindre"                            ("retrouver" also means "find again", so it is not accepted)
  INSTEAD is "à la place"                        ("plutôt" also means "rather", so it is not accepted)
  FULL is "plein", but "rassasié" after the copula for a person or animal ("je suis plein" is "I'm drunk")
  ICE is "glace" as a mass (la glace, de la glace, cette glace) and "glaçon(s)" when counted or owned
  THERE is "là-bas"                              (plain "là" usually means "here", so it is not accepted)
  BREAKFAST is "petit-déjeuner"; "petit déjeuner" is accepted, and "small lunch" is "déjeuner petit"
"""

# concept -> infinitive. NEED is "avoir besoin de"; its object always follows "de".
VERB = {
    'BE_AT': 'être', 'HAVE': 'avoir', 'GO': 'aller', 'COME': 'venir', 'NEED': 'avoir', 'WANT': 'vouloir',
    'BRING': 'apporter', 'TAKE': 'prendre', 'MEET': 'rejoindre', 'WAIT': 'attendre', 'CALL': 'appeler',
    'SEE': 'voir', 'FIND': 'trouver', 'LEAVE': 'partir', 'ARRIVE': 'arriver', 'RETURN': 'revenir',
    'STAY': 'rester', 'FORGET': 'oublier', 'LOSE': 'perdre', 'LOOK_FOR': 'chercher', 'BUY': 'acheter',
    'SEND': 'envoyer', 'EAT': 'manger', 'DRINK': 'boire', 'SLEEP': 'dormir', 'WORK': 'travailler',
    'WALK': 'marcher', 'HELP': 'aider', 'FEED': 'nourrir', 'PICK_UP': 'récupérer', 'CHECK': 'vérifier',
    'CHARGE': 'charger', 'FIX': 'réparer', 'OPEN': 'ouvrir', 'CLOSE': 'fermer', 'START': 'commencer',
    'FINISH': 'finir', 'CANCEL': 'annuler', 'CHANGE': 'changer', 'USE': 'utiliser', 'PAY': 'payer',
    'CARRY': 'porter', 'WASH': 'laver', 'COOK': 'cuisiner', 'DRIVE': 'conduire',
}

# infinitive -> (present je tu il nous vous ils, future stem, past participle, auxiliary A|E, tu imperative)
# Verbs not listed are regular -er (parler) or regular -ir (finir).
CONJ = {
    'être': ('suis es est sommes êtes sont', 'ser', 'été', 'A', 'sois'),
    'avoir': ('ai as a avons avez ont', 'aur', 'eu', 'A', 'aie'),
    'aller': ('vais vas va allons allez vont', 'ir', 'allé', 'E', 'va'),
    'venir': ('viens viens vient venons venez viennent', 'viendr', 'venu', 'E', 'viens'),
    'revenir': ('reviens reviens revient revenons revenez reviennent', 'reviendr', 'revenu', 'E', 'reviens'),
    'vouloir': ('veux veux veut voulons voulez veulent', 'voudr', 'voulu', 'A', 'veuille'),
    'pouvoir': ('peux peux peut pouvons pouvez peuvent', None, 'pu', 'A', None),
    'devoir': ('dois dois doit devons devez doivent', None, 'dû', 'A', None),
    'rejoindre': ('rejoins rejoins rejoint rejoignons rejoignez rejoignent', 'rejoindr', 'rejoint', 'A', 'rejoins'),
    'prendre': ('prends prends prend prenons prenez prennent', 'prendr', 'pris', 'A', 'prends'),
    'attendre': ('attends attends attend attendons attendez attendent', 'attendr', 'attendu', 'A', 'attends'),
    'perdre': ('perds perds perd perdons perdez perdent', 'perdr', 'perdu', 'A', 'perds'),
    'voir': ('vois vois voit voyons voyez voient', 'verr', 'vu', 'A', 'vois'),
    'partir': ('pars pars part partons partez partent', 'partir', 'parti', 'E', 'pars'),
    'boire': ('bois bois boit buvons buvez boivent', 'boir', 'bu', 'A', 'bois'),
    'dormir': ('dors dors dort dormons dormez dorment', 'dormir', 'dormi', 'A', 'dors'),
    'ouvrir': ('ouvre ouvres ouvre ouvrons ouvrez ouvrent', 'ouvrir', 'ouvert', 'A', 'ouvre'),
    'conduire': ('conduis conduis conduit conduisons conduisez conduisent', 'conduir', 'conduit', 'A', 'conduis'),
    'manger': ('mange manges mange mangeons mangez mangent', 'manger', 'mangé', 'A', 'mange'),
    'changer': ('change changes change changeons changez changent', 'changer', 'changé', 'A', 'change'),
    'charger': ('charge charges charge chargeons chargez chargent', 'charger', 'chargé', 'A', 'charge'),
    'commencer': ('commence commences commence commençons commencez commencent', 'commencer', 'commencé', 'A',
                  'commence'),
    'appeler': ('appelle appelles appelle appelons appelez appellent', 'appeller', 'appelé', 'A', 'appelle'),
    'acheter': ('achète achètes achète achetons achetez achètent', 'achèter', 'acheté', 'A', 'achète'),
    'envoyer': ('envoie envoies envoie envoyons envoyez envoient', 'enverr', 'envoyé', 'A', 'envoie'),
    'payer': ('paie paies paie payons payez paient', 'paier', 'payé', 'A', 'paie'),
    'récupérer': ('récupère récupères récupère récupérons récupérez récupèrent', 'récupérer', 'récupéré', 'A',
                  'récupère'),
}
# Intransitive motion verbs: "de" after them means FROM ("je viens du parc"). To keep that reading
# unique, a partitive object of these verbs (not real French anyway) is written "un peu de" / "plusieurs".
FROM_DE = {'GO', 'COME', 'RETURN', 'ARRIVE', 'LEAVE'}
# "marcher à la gare" is walking at the station, and "marcher du parc" is not French: these verbs take
# "jusqu'à" for their destination and "depuis" for their origin.
JUSQUE = {'WALK', 'DRIVE'}
# Verbs whose partitive object is written "un peu de" / "plusieurs" (see FROM_DE).
QUANT_OBJ = FROM_DE | {'WALK'}
# States: their PAST is the imparfait ("j'étais", "j'avais", "je voulais"); the passé composé would read
# as an event ("j'ai eu" = I got, "a été ouvert" = was opened) and is not accepted.
IMPARFAIT = {
    'être': 'étais étais était étions étiez étaient', 'avoir': 'avais avais avait avions aviez avaient',
    'vouloir': 'voulais voulais voulait voulions vouliez voulaient',
    'aller': 'allais allais allait allions alliez allaient',          # only in "aller bien"
}
ETRE_ER = {'arriver', 'rester'}                      # regular -er verbs conjugated with être
MODAL = {'CAN': 'pouvoir', 'MUST': 'devoir', 'WANT': 'vouloir'}
SHOULD = 'devrais devrais devrait devrions devriez devraient'      # conditional of devoir

# "g:singular[|plural]"; further "/variant" entries are accepted when parsing. g is m or f.
# Plural defaults: +s, -eau/-au/-eu +x, -al -> -aux, unchanged after s/x/z.
NOUN = {
    'HOME': 'm:domicile', 'CAR': 'f:voiture', 'DOG': 'm:chien', 'WATER': 'f:eau', 'PHONE': 'm:téléphone/m:portable',
    'KEY': 'f:clé/f:clef', 'FOOD': 'f:nourriture/f:bouffe', 'HOUSE': 'f:maison', 'PARK': 'm:parc',
    'STORE': 'm:magasin', 'WORK': 'm:travail|travaux/m:boulot', 'DOOR': 'f:porte', 'BAG': 'm:sac',
    'TRAIL': 'm:sentier/m:chemin', 'CAMPSITE': 'm:camping/m:campement', 'TENT': 'f:tente', 'LAKE': 'm:lac',
    'BRIDGE': 'm:pont', 'TRAILHEAD': 'm:départ du sentier|départs du sentier', 'STATION': 'f:gare',
    'CABIN': 'm:chalet/f:cabane', 'OFFICE': 'm:bureau', 'SCHOOL': 'f:école', 'HOTEL': 'm:hôtel',
    'ENTRANCE': 'f:entrée', 'EXIT': 'f:sortie', 'FARM': 'f:ferme', 'PARKING': 'm:parking', 'RIVER': 'f:rivière',
    'HOSPITAL': 'm:hôpital', 'AIRPORT': 'm:aéroport', 'MUSEUM': 'm:musée', 'LIBRARY': 'f:bibliothèque',
    'CAFE': 'm:bistrot/m:bistro', 'SUMMIT': 'm:sommet', 'SHELTER': 'm:abri', 'BEACH': 'f:plage', 'CORNER': 'm:coin',
    'BUS_STOP': 'm:arrêt de bus|arrêts de bus', 'GATE': 'm:portail', 'YARD': 'f:cour', 'GARDEN': 'm:jardin',
    'KITCHEN': 'f:cuisine', 'GARAGE': 'm:garage', 'ROOM': 'f:chambre', 'ROAD': 'f:route', 'TOWN': 'f:ville',
    'VET': 'm:vétérinaire/m:véto', 'MAP': 'f:carte', 'RADIO': 'f:radio', 'CHARGER': 'm:chargeur',
    'BATTERY': 'f:batterie', 'FLASHLIGHT': 'f:lampe de poche|lampes de poche/f:lampe torche|lampes torches',
    'JACKET': 'f:veste', 'BLANKET': 'f:couverture', 'BACKPACK': 'm:sac à dos|sacs à dos', 'ROPE': 'f:corde',
    'FIRST_AID_KIT': 'f:trousse de secours|trousses de secours', 'BOOT': 'f:botte', 'GLOVE': 'm:gant',
    'HAT': 'm:chapeau', 'CABLE': 'm:câble', 'LUNCH': 'm:déjeuner', 'DINNER': 'm:dîner/m:diner',
    'BREAKFAST': 'm:petit-déjeuner|petits-déjeuners/m:petit déjeuner|petits déjeuners', 'TICKET': 'm:billet/m:ticket', 'TOOL': 'm:outil',
    'CAMERA': 'm:appareil photo|appareils photo', 'PASSPORT': 'm:passeport', 'WALLET': 'm:portefeuille',
    'HELMET': 'm:casque', 'COMPASS': 'f:boussole', 'ICE': 'f:glace/m:glaçon', 'BREAD': 'm:pain', 'COFFEE': 'm:café',
    'MILK': 'm:lait', 'SUITCASE': 'f:valise', 'BICYCLE': 'm:vélo', 'BOOK': 'm:livre', 'DOCUMENT': 'm:document',
    'BOTTLE': 'f:bouteille', 'WATER_FILTER': 'm:filtre à eau|filtres à eau',
    'SOLAR_PANEL': 'm:panneau solaire|panneaux solaires', 'LEASH': 'f:laisse', 'COLLAR': 'm:collier',
    'BOWL': 'f:gamelle/m:bol', 'TOY': 'm:jouet', 'CRATE': 'f:caisse', 'MEDICINE': 'm:médicament',
    'MONEY': 'm:argent', 'GAS': 'f:essence', 'STOVE': 'm:réchaud',
    'SLEEPING_BAG': 'm:sac de couchage|sacs de couchage', 'TRUCK': 'm:camion', 'TRAIN': 'm:train',
    'FLIGHT': 'm:vol', 'BOAT': 'm:bateau', 'CAT': 'm:chat', 'FRIEND': 'm:ami/f:amie', 'MOM': 'f:maman/f:mère',
    'DAD': 'm:papa/m:père', 'KID': 'm:enfant/m:gamin', 'BROTHER': 'm:frère', 'SISTER': 'f:sœur/f:soeur',
    'NEIGHBOR': 'm:voisin/f:voisine', 'BOSS': 'm:patron/f:patronne/m:chef', 'DOCTOR': 'm:médecin/m:docteur',
    'GUIDE': 'm:guide', 'GROUP': 'm:groupe', 'MEETING': 'f:réunion', 'APPOINTMENT': 'm:rendez-vous',
    'PLAN': 'm:plan', 'TRIP': 'm:voyage', 'HIKE': 'f:randonnée/f:rando', 'MESSAGE': 'm:message',
    'PHOTO': 'f:photo', 'SIGNAL': 'm:réseau/m:signal', 'WEATHER': 'f:météo', 'RAIN': 'f:pluie',
    'STORM': 'm:orage/f:tempête', 'SNOW': 'f:neige', 'WIND': 'm:vent', 'PROBLEM': 'm:problème/m:souci',
    'QUESTION': 'f:question', 'ADDRESS': 'f:adresse', 'LIST': 'f:liste',
}
# Form used instead of the first one unless the noun is a plain singular with le/la, the partitive or ce/cette.
NOUN_COUNTED = {'ICE': 'glaçon'}
# Nouns normally used without a count. After a negation "pas de pain" is the partitive for these and
# "pas de veste" is "not a jacket" for all other nouns; the unusual combination keeps its article.
MASS = {'WATER', 'FOOD', 'ICE', 'BREAD', 'COFFEE', 'MILK', 'MONEY', 'GAS', 'SIGNAL', 'WEATHER', 'RAIN', 'SNOW',
        'WIND'}
# Subjects that say "avoir froid", "avoir chaud", "aller bien" rather than "être froid", "être bien".
ANIMATE = {'DOG', 'CAT', 'FRIEND', 'MOM', 'DAD', 'KID', 'BROTHER', 'SISTER', 'NEIGHBOR', 'BOSS', 'DOCTOR',
           'GUIDE', 'VET', 'GROUP'}

# "masculine[,feminine[,masc plural[,fem plural[,masculine before a vowel]]]]"; "/variant" accepted in parsing.
# Leading "<": placed before the noun. Leading "=": invariable. Defaults: feminine +e, plural +s.
ADJ = {
    'READY': 'prêt', 'LATE': '=en retard', 'EARLY': '=en avance', 'TIRED': 'fatigué', 'SICK': 'malade',
    'COLD': 'froid', 'HOT': 'chaud', 'WET': 'mouillé', 'DRY': 'sec,sèche', 'LOST': 'perdu',
    'SAFE': '=en sécurité', 'FINE': '=bien', 'BUSY': 'occupé', 'FREE': 'libre', 'OPEN': 'ouvert',
    'CLOSED': 'fermé', 'BROKEN': 'cassé', 'FULL': 'plein/rassasié', 'EMPTY': 'vide', 'BIG': '<grand/<gros,grosse',
    'SMALL': '<petit', 'NEW': '<nouveau,nouvelle,nouveaux,nouvelles,nouvel',
    'OLD': '<vieux,vieille,vieux,vieilles,vieil', 'GOOD': '<bon,bonne', 'BAD': '<mauvais,mauvaise',
    'NEAR': 'proche', 'FAR': 'lointain/=loin', 'SURE': 'sûr', 'HAPPY': 'content/heureux,heureuse',
    'HEAVY': 'lourd', 'LONG': '<long,longue', 'SHORT': 'court', 'FAST': 'rapide', 'SLOW': 'lent',
    'SPARE': '=de rechange', 'EXTRA': 'supplémentaire/=en plus',
}
ADJ_PRED = {'FAR': 'loin'}                           # invariable form used after the copula
ADJ_ANIMATE = {'FULL': 'rassasié'}                   # form used after the copula for a person or animal
# With an animate subject: (verb, invariable word).
ADJ_IDIOM = {'COLD': ('avoir', 'froid'), 'HOT': ('avoir', 'chaud'), 'FINE': ('aller', 'bien')}

ADV = {
    'NOW': 'maintenant', 'ALREADY': 'déjà', 'STILL': 'toujours', 'AGAIN': 'à nouveau', 'ALSO': 'aussi',
    'MAYBE': 'peut-être', 'SOON': 'bientôt', 'INSTEAD': 'à la place', 'ONLY': 'seulement',
    'TOGETHER': 'ensemble',
}
# Rendered right after the conjugated verb ("j'ai déjà mangé"); the others go to the end of the clause.
ADV_MID = {'ALREADY', 'STILL', 'ALSO', 'MAYBE', 'SOON', 'ONLY'}

TIME = {
    'TODAY': "aujourd'hui", 'TOMORROW': 'demain', 'TONIGHT': 'ce soir', 'YESTERDAY': 'hier',
    'LATER': 'plus tard', 'THIS_MORNING': 'ce matin', 'THIS_AFTERNOON': 'cet après-midi/cette après-midi',
    'TOMORROW_MORNING': 'demain matin', 'TOMORROW_AFTERNOON': 'demain après-midi',
    'TOMORROW_NIGHT': 'demain soir', 'LAST_NIGHT': 'hier soir', 'THIS_WEEK': 'cette semaine',
    'NEXT_WEEK': 'la semaine prochaine', 'THIS_WEEKEND': 'ce week-end/ce weekend',
    'AFTER_LUNCH': 'après le déjeuner', 'BEFORE_DINNER': 'avant le dîner/avant le diner', 'AT_NOON': 'à midi',
    'AT_MIDNIGHT': 'à minuit', 'AT_SUNRISE': 'au lever du soleil', 'AT_SUNSET': 'au coucher du soleil',
    'MON': 'lundi', 'TUE': 'mardi', 'WED': 'mercredi', 'THU': 'jeudi', 'FRI': 'vendredi', 'SAT': 'samedi',
    'SUN': 'dimanche',
}

INTJ = {
    'OK': "OK/d'accord/dac/ça marche", 'YES': 'oui/ouais', 'NO': 'non', 'THANKS': 'merci/merci beaucoup',
    'SORRY': 'désolé/désolée/pardon/dsl', 'HELLO': 'salut/coucou/slt', 'BYE': 'au revoir/bye/ciao',
    'SEE_YOU_LATER': "à plus tard/à plus/à tout à l'heure/à bientôt", 'GOOD_MORNING': 'bonjour/bjr',
    'GOOD_NIGHT': 'bonne nuit', 'NO_PROBLEM': 'pas de problème/pas de souci/aucun problème',
    'OF_COURSE': 'bien sûr', 'PERFECT': 'parfait', 'GREAT': 'super/génial', 'ON_MY_WAY': 'je suis en route',
    'GOOD_LUCK': 'bonne chance',
}

# Whole sentences that are idioms, not their literal reading ("ça va" is not "it goes"): never parsed.
# A clause whose rendering would equal one of these, or an interjection, is written with "cela".
BLOCKED = ['ça va']

UNIT = {'MIN': 'minute/min/mn', 'HOUR': 'heure/h', 'DAY': 'jour', 'WEEK': 'semaine'}
CONN = {'AND': 'et', 'BUT': 'mais', 'SO': 'donc', 'BECAUSE': 'parce que/car', 'THEN': 'puis/ensuite', 'OR': 'ou'}
NUMWORD = {w: i + 2 for i, w in enumerate('deux trois quatre cinq six sept huit neuf dix onze douze'.split())}

# Elided prefixes split off a token ("j'ai" -> je ai). l' and t' stay as written: l' is an article or the
# object "it"; t' is the object "you" or, at the start of a clause, a clipped "tu" ("t'es où ?").
ELISION = {'j': 'je', 'n': 'ne', 'm': 'me', 'd': 'de', 'qu': 'que', 'c': 'ce', 's': 'si', 'l': "l'", 't': "t'"}

# token -> replacement tokens, applied before parsing (missing accents, texting shortcuts)
TYPO = {
    'ca': 'ça', 'stp': 'si il te plaît', 'plait': 'plaît', 'deja': 'déjà', 'bientot': 'bientôt',
    'peut-etre': 'peut-être', 'pret': 'prêt', 'prete': 'prête', 'cle': 'clé', 'cles': 'clés',
    'apres': 'après', 'apres-midi': 'après-midi', 'aprem': 'après-midi', 'aprèm': 'après-midi',
    'ajd': "aujourd'hui", 'auj': "aujourd'hui", 'tel': 'téléphone', 'telephone': 'téléphone',
    'rdv': 'rendez-vous', 'hopital': 'hôpital', 'hotel': 'hôtel', 'ecole': 'école', 'veto': 'véto',
    'veterinaire': 'vétérinaire', 'etes': 'êtes', 'jsuis': 'je suis', 'chui': 'je suis', 'chuis': 'je suis',
    'ds': 'dans', 'tjs': 'toujours', 'tjrs': 'toujours', 'mtn': 'maintenant', 'qd': 'quand', 'okay': 'ok',
    'pres': 'près', 'la-bas': 'là-bas',
}
