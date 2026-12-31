"""Spanish lexical data for A3. First surface is canonical; the rest are accepted when parsing.

Dialect: informal peninsular Spanish (tú / vosotros). Accents are required on verb forms, because
they carry tense and person (llego / llegó, esta / está). Other words are also accepted unaccented.
"""

# One or more lemmas per concept, separated by " | ". The first lemma that fits is canonical.
#   lemma ending in -se   reflexive (me quedo, quédate)
#   ~con                  the object is introduced by "con" (reunirse con Ana)
#   +o / -o               this lemma is used only with / only without an object
#   ~en                   the object is introduced by "en" (montar en la bici)
#   <dat                  gustar pattern: the one who likes is a dative (a Ana le gusta el café) and
#                         the verb agrees with the thing liked
#   +t                    only when the object is a thing
#   >a                    the object is an indirect object: always "a", pronouns me / te / le / les
#   other words           fixed words after the verb (mandar un mensaje)
#   +s                    one's own body part is said with a reflexive: me rompí la pierna
VERB = {
    'BE_AT': 'estar', 'HAVE': 'tener', 'GO': 'ir', 'COME': 'venir', 'NEED': 'necesitar', 'WANT': 'querer',
    'BRING': 'traer', 'TAKE': 'llevar', 'MEET': 'reunirse ~con', 'WAIT': 'esperar', 'CALL': 'llamar',
    'SEE': 'ver', 'FIND': 'encontrar', 'LEAVE': 'salir -o | dejar +o', 'ARRIVE': 'llegar',
    'RETURN': 'volver -o | devolver +o | regresar -o', 'STAY': 'quedarse', 'FORGET': 'olvidar',
    'LOSE': 'perder', 'LOOK_FOR': 'buscar', 'BUY': 'comprar', 'SEND': 'enviar | mandar', 'EAT': 'comer',
    'DRINK': 'beber', 'SLEEP': 'dormir', 'WORK': 'trabajar', 'WALK': 'caminar -o | pasear +o',
    'HELP': 'ayudar', 'FEED': 'alimentar', 'PICK_UP': 'recoger', 'CHECK': 'revisar | comprobar',
    # "cargar" also means "carry" in Spanish; it is read as CHARGE, and CARRY has its own verb.
    'CHARGE': 'cargar | recargar', 'FIX': 'arreglar | reparar', 'OPEN': 'abrir', 'CLOSE': 'cerrar',
    'START': 'empezar | comenzar', 'FINISH': 'terminar | acabar', 'CANCEL': 'cancelar', 'CHANGE': 'cambiar',
    'USE': 'usar | utilizar', 'PAY': 'pagar', 'CARRY': 'transportar', 'WASH': 'lavar', 'COOK': 'cocinar',
    'DRIVE': 'conducir | manejar',
    # hacer is DO, so MAKE is "preparar". ver is SEE, so WATCH is "mirar". KNOW is saber with no object
    # and conocer with one. Things are loved with encantar; "te quiero" is also "I want you", so people
    # are loved with amar. "pasar" with an object is "hand over", so HAPPEN is ocurrir.
    'DO': 'hacer', 'MAKE': 'preparar', 'GET': 'conseguir', 'KNOW': 'saber -o | conocer +o',
    'LIKE': 'gustar <dat', 'LOVE': 'encantar <dat +t | amar', 'TALK': 'hablar', 'PLAN': 'planear | planificar',
    'ORDER': 'pedir', 'VISIT': 'visitar', 'TRY': 'probar', 'WATCH': 'mirar', 'READ': 'leer', 'PLAY': 'jugar',
    'RUN': 'correr', 'RIDE': 'montar ~en', 'REMEMBER': 'recordar', 'TEXT': 'mandar un mensaje >a | mensajear',
    'HAPPEN': 'ocurrir | pasar -o', 'REST': 'descansar', 'CLEAN': 'limpiar', 'BOOK': 'reservar',
    'SELL': 'vender', 'LEARN': 'aprender', 'WIN': 'ganar', 'STOP': 'parar', 'WRITE': 'escribir',
    'TRAVEL': 'viajar', 'CELEBRATE': 'celebrar',
    # Emergency vocabulary. "subir la roca" is to carry the rock up, so CLIMB is "escalar".
    'FALL': 'caerse', 'BREAK': 'romper +s', 'RESCUE': 'rescatar', 'EVACUATE': 'evacuar', 'SHARE': 'compartir',
    'FOLLOW': 'seguir', 'AVOID': 'evitar', 'HURRY': 'darse prisa | apresurarse', 'CLIMB': 'escalar',
    'BLEED': 'sangrar',
}
BODY = {'LEG', 'ARM', 'HEAD', 'FOOT', 'HAND'}      # me rompí la pierna = I broke my leg

# Irregular conjugation. Persons are always yo, tú, él, nosotros, vosotros, ellos.
#   sc    stem change in the present (ie / ue)        yo    irregular first person present
#   pres  the whole present                           pret  strong preterite stem, or the whole preterite
#   pret3 third persons of the preterite (él, ellos)  fut   future stem
#   imp   tú imperative    ger  gerund    part  participle    impf  the whole imperfect
#   sj    the whole present subjunctive    sjw  its nosotros / vosotros stem
_GO_PRET = 'fui fuiste fue fuimos fuisteis fueron'
IRREG = {
    'estar': dict(pres='estoy estás está estamos estáis están', pret='estuv', imp='estate',
                  sj='esté estés esté estemos estéis estén'),
    'ser': dict(pres='soy eres es somos sois son', pret=_GO_PRET, imp='sé',
                sj='sea seas sea seamos seáis sean',
                impf='era eras era éramos erais eran'),
    'reunir': dict(pres='reúno reúnes reúne reunimos reunís reúnen', sjw='reun'),
    'haber': dict(pres='he has ha hemos habéis han', sj='haya hayas haya hayamos hayáis hayan'),
    'tener': dict(yo='tengo', sc='ie', pret='tuv', fut='tendr', imp='ten'),
    'ir': dict(pres='voy vas va vamos vais van', pret=_GO_PRET, imp='ve', ger='yendo',
               sj='vaya vayas vaya vayamos vayáis vayan'),
    'venir': dict(yo='vengo', sc='ie', pret='vin', fut='vendr', imp='ven', ger='viniendo'),
    'querer': dict(sc='ie', pret='quis', fut='querr'),
    'poder': dict(sc='ue'),
    'traer': dict(yo='traigo', pret='traj', ger='trayendo', part='traído'),
    'ver': dict(pres='veo ves ve vemos veis ven', pret='vi viste vio vimos visteis vieron', part='visto'),
    'encontrar': dict(sc='ue'), 'comprobar': dict(sc='ue'),
    'salir': dict(yo='salgo', fut='saldr', imp='sal'),
    'volver': dict(sc='ue', part='vuelto'), 'devolver': dict(sc='ue', part='devuelto'),
    'perder': dict(sc='ie'), 'cerrar': dict(sc='ie'), 'empezar': dict(sc='ie'), 'comenzar': dict(sc='ie'),
    'dormir': dict(sc='ue', pret3='durmió durmieron', ger='durmiendo', sjw='durm'),
    'recoger': dict(yo='recojo'), 'romper': dict(part='roto'),
    'caer': dict(yo='caigo', pret='caí caíste cayó caímos caísteis cayeron', ger='cayendo', part='caído'),
    'seguir': dict(pres='sigo sigues sigue seguimos seguís siguen', pret3='siguió siguieron', ger='siguiendo'),
    'dar': dict(pres='doy das da damos dais dan', pret='di diste dio dimos disteis dieron',
                sj='dé des dé demos deis den'), 'conocer': dict(yo='conozco'),
    'enviar': dict(pres='envío envías envía enviamos enviáis envían', sjw='envi'),
    'conducir': dict(yo='conduzco', pret='conduj'),
    'abrir': dict(part='abierto'), 'escribir': dict(part='escrito'),
    'hacer': dict(yo='hago', pret='hice hiciste hizo hicimos hicisteis hicieron', fut='har', imp='haz',
                  part='hecho'),
    'saber': dict(pres='sé sabes sabe sabemos sabéis saben', pret='sup', fut='sabr',
                  sj='sepa sepas sepa sepamos sepáis sepan'),
    'conseguir': dict(pres='consigo consigues consigue conseguimos conseguís consiguen',
                      pret3='consiguió consiguieron', ger='consiguiendo'),
    'pedir': dict(pres='pido pides pide pedimos pedís piden', pret3='pidió pidieron', ger='pidiendo'),
    'probar': dict(sc='ue'), 'recordar': dict(sc='ue'),
    'jugar': dict(pres='juego juegas juega jugamos jugáis juegan', sjw='jugu'),
    'leer': dict(pret='leí leíste leyó leímos leísteis leyeron', ger='leyendo', part='leído'),
}
# States: their past is the imperfect (estaba, tenía). "Tuve el mapa" would mean "I got the map".
STATIVE = 'estar ser tener querer necesitar saber conocer'.split()
SHOULD = 'debería deberías debería deberíamos deberíais deberían'      # conditional of deber
SHOULD_SJ = 'deba debas deba debamos debáis deban'                      # after "espero que"

# gender (m/f, * = person or animal: takes the personal "a" as an object), then singular[|plural];
# a plural of "-" means that the word is read in the singular only.
# further "/variant[|plural]" forms are accepted when parsing. Plurals are regular unless given.
NOUN = {
    # HOME is "hogar", except that the plain definite ("at home", "home") is said "casa" with no article.
    'HOME': 'm hogar', 'CAR': 'm coche/carro/auto', 'DOG': 'm* perro/perra', 'WATER': 'f agua',
    'PHONE': 'm teléfono/móvil/celular', 'KEY': 'f llave', 'FOOD': 'f comida', 'HOUSE': 'f casa',
    'PARK': 'm parque', 'STORE': 'f tienda', 'WORK': 'm trabajo', 'DOOR': 'f puerta', 'BAG': 'f bolsa',
    'TRAIL': 'm sendero', 'CAMPSITE': 'm campamento/camping|campings',
    'TENT': 'f tienda de campaña/carpa', 'LAKE': 'm lago', 'BRIDGE': 'm puente',
    'TRAILHEAD': 'm inicio del sendero', 'STATION': 'f estación', 'CABIN': 'f cabaña', 'OFFICE': 'f oficina',
    'SCHOOL': 'f escuela/colegio', 'HOTEL': 'm hotel', 'ENTRANCE': 'f entrada', 'EXIT': 'f salida',
    'FARM': 'f granja', 'PARKING': 'm aparcamiento/estacionamiento/parking|parkings', 'RIVER': 'm río',
    'HOSPITAL': 'm hospital', 'AIRPORT': 'm aeropuerto', 'MUSEUM': 'm museo', 'LIBRARY': 'f biblioteca',
    'CAFE': 'f cafetería', 'SUMMIT': 'f cumbre/cima', 'SHELTER': 'm refugio', 'BEACH': 'f playa',
    'CORNER': 'f esquina', 'BUS_STOP': 'f parada de autobús/parada del autobús/parada del bus',
    'GATE': 'm portón/verja', 'YARD': 'm patio', 'GARDEN': 'm jardín', 'KITCHEN': 'f cocina',
    'GARAGE': 'm garaje', 'ROOM': 'f habitación/cuarto', 'ROAD': 'f carretera', 'TOWN': 'm pueblo',
    'VET': 'm* veterinario/veterinaria', 'MAP': 'm mapa', 'RADIO': 'f radio', 'CHARGER': 'm cargador',
    'BATTERY': 'f batería', 'FLASHLIGHT': 'f linterna', 'JACKET': 'f chaqueta', 'BLANKET': 'f manta/cobija',
    'BACKPACK': 'f mochila', 'ROPE': 'f cuerda', 'FIRST_AID_KIT': 'm botiquín', 'BOOT': 'f bota',
    'GLOVE': 'm guante', 'HAT': 'm sombrero', 'CABLE': 'm cable', 'LUNCH': 'm almuerzo', 'DINNER': 'f cena',
    'BREAKFAST': 'm desayuno', 'TICKET': 'm billete/boleto', 'TOOL': 'f herramienta', 'CAMERA': 'f cámara',
    'PASSPORT': 'm pasaporte', 'WALLET': 'f cartera/billetera', 'HELMET': 'm casco', 'COMPASS': 'f brújula',
    'ICE': 'm hielo', 'BREAD': 'm pan', 'COFFEE': 'm café', 'MILK': 'f leche', 'SUITCASE': 'f maleta',
    'BICYCLE': 'f bicicleta/bici', 'BOOK': 'm libro', 'DOCUMENT': 'm documento', 'BOTTLE': 'f botella',
    'WATER_FILTER': 'm filtro de agua', 'SOLAR_PANEL': 'm panel solar|paneles solares',
    'LEASH': 'f correa', 'COLLAR': 'm collar', 'BOWL': 'm cuenco/tazón/bol|boles', 'TOY': 'm juguete',
    'CRATE': 'm transportín/jaula', 'MEDICINE': 'f medicina/medicamento', 'MONEY': 'm dinero',
    'GAS': 'f gasolina', 'STOVE': 'm hornillo/estufa', 'SLEEPING_BAG': 'm saco de dormir',
    'TRUCK': 'm camión/camioneta', 'TRAIN': 'm tren', 'FLIGHT': 'm vuelo', 'BOAT': 'm barco/bote/lancha',
    'CAT': 'm* gato/gata', 'FRIEND': 'm* amigo/amiga', 'MOM': 'f* mamá/madre', 'DAD': 'm* papá/padre|-',
    'KID': 'm* niño/niña', 'BROTHER': 'm* hermano', 'SISTER': 'f* hermana', 'NEIGHBOR': 'm* vecino/vecina',
    'BOSS': 'm* jefe/jefa', 'DOCTOR': 'm* médico/médica/doctor/doctora', 'GUIDE': 'm* guía',
    'GROUP': 'm* grupo', 'MEETING': 'f reunión', 'APPOINTMENT': 'f cita', 'PLAN': 'm plan', 'TRIP': 'm viaje',
    'HIKE': 'f excursión/caminata', 'MESSAGE': 'm mensaje', 'PHOTO': 'f foto/fotografía',
    'SIGNAL': 'f señal', 'WEATHER': 'm clima/tiempo', 'RAIN': 'f lluvia', 'STORM': 'f tormenta',
    'SNOW': 'f nieve', 'WIND': 'm viento', 'PROBLEM': 'm problema', 'QUESTION': 'f pregunta',
    'ADDRESS': 'f dirección', 'LIST': 'f lista',
    'NIGHT': 'f noche', 'FAMILY': 'f* familia', 'WIFE': 'f* esposa', 'HUSBAND': 'm* marido/esposo',
    # One "padre" is DAD; "padres" are parents. "hijo" is SON, so KID is only "niño".
    'PARENT': 'm* progenitor|padres/progenitora|progenitoras', 'SON': 'm* hijo', 'DAUGHTER': 'f* hija', 'BABY': 'm* bebé',
    'PERSON': 'f* persona', 'RESERVATION': 'f reserva', 'RACE': 'f carrera', 'MOVIE': 'f película/peli',
    'GAME': 'm partido', 'PARTY': 'f fiesta', 'BIRTHDAY': 'm cumple/cumpleaños|-', 'GIFT': 'm regalo',
    'RESTAURANT': 'm restaurante', 'BAR': 'm bar', 'DRINK': 'f bebida', 'BEER': 'f cerveza', 'WINE': 'm vino',
    'IDEA': 'f idea', 'THING': 'f cosa', 'JOB': 'm empleo', 'NAME': 'm nombre', 'NUMBER': 'm número',
    'EMAIL': 'm correo/email|emails/mail|mails', 'PACKAGE': 'm paquete', 'BILL': 'f factura',
    'CLASS': 'f clase', 'TEAM': 'm* equipo', 'VACATION': 'f vacación|vacaciones', 'TRAFFIC': 'm tráfico',
    'ACCIDENT': 'm accidente', 'CHURCH': 'f iglesia', 'GYM': 'm gimnasio', 'BANK': 'm banco',
    'PHARMACY': 'f farmacia', 'MENU': 'f carta/menú|menús', 'TABLE': 'f mesa', 'BED': 'f cama', 'SHOE': 'm zapato',
    'COMPUTER': 'm ordenador', 'TV': 'f tele/televisión/televisor', 'MUSIC': 'f música',
    # "herida" is also the adjective HURT, so INJURY is "lesión". "luz" is also light.
    'HELP': 'f ayuda', 'EMERGENCY': 'f emergencia', 'FIRE': 'm incendio/fuego', 'SMOKE': 'm humo',
    'FLOOD': 'f inundación', 'INJURY': 'f lesión', 'AMBULANCE': 'f ambulancia', 'POLICE': 'f* policía',
    'RESCUE_TEAM': 'm* equipo de rescate', 'LOCATION': 'f ubicación/localización',
    'POWER': 'f electricidad/luz', 'DANGER': 'm peligro', 'ANIMAL': 'm* animal', 'BEAR': 'm* oso',
    'SNAKE': 'f* serpiente/culebra', 'TREE': 'm árbol', 'ROCK': 'f roca', 'LEG': 'f pierna', 'ARM': 'm brazo',
    'HEAD': 'f cabeza', 'FOOT': 'm pie', 'HAND': 'f mano',
}
# Nouns with another word after mi / tu / nuestro. (None now: "hijo" is SON.)
POSSESSED = {}
EL_FEM = {'WATER'}          # feminine nouns that take "el" / "un" in the singular: el agua fría

# (copula, predicate forms, attributive forms). A trailing "=" marks an invariable form.
# copula "llegar": the natural predicate is a verb phrase (llego tarde = I am late).
ADJ = {
    # "lista" is also the noun LIST, so "listo" is read only after estar; attributive is "preparado".
    'READY': ('estar', 'listo/preparado', 'preparado'),
    'LATE': ('llegar', 'tarde=', 'tardío'), 'EARLY': ('llegar', 'temprano=', 'temprano'),
    'TIRED': ('estar', 'cansado', 'cansado'), 'SICK': ('estar', 'enfermo', 'enfermo'),
    'COLD': ('estar', 'frío', 'frío'), 'HOT': ('estar', 'caliente', 'caliente'),
    'WET': ('estar', 'mojado', 'mojado'), 'DRY': ('estar', 'seco', 'seco'),
    # "seguro" after a noun is SAFE (una bolsa segura); after estar it is SURE (estoy seguro).
    'LOST': ('estar', 'perdido', 'perdido'), 'SAFE': ('estar', 'a salvo=', 'seguro'),
    'FINE': ('estar', 'bien=', 'bien='), 'BUSY': ('estar', 'ocupado', 'ocupado'),
    'FREE': ('estar', 'libre', 'libre'), 'OPEN': ('estar', 'abierto', 'abierto'),
    'CLOSED': ('estar', 'cerrado', 'cerrado'), 'BROKEN': ('estar', 'roto', 'roto'),
    'FULL': ('estar', 'lleno', 'lleno'), 'EMPTY': ('estar', 'vacío', 'vacío'),
    'BIG': ('ser', 'grande', 'grande'), 'SMALL': ('ser', 'pequeño', 'pequeño'),
    'NEW': ('ser', 'nuevo', 'nuevo'), 'OLD': ('ser', 'viejo', 'viejo'), 'GOOD': ('ser', 'bueno', 'bueno'),
    'BAD': ('ser', 'malo', 'malo'),
    # "cerca de" is the relation NEAR, so the attributive adjective is a different word.
    'NEAR': ('estar', 'cerca=', 'cercano'), 'FAR': ('estar', 'lejos=', 'lejano'),
    'SURE': ('estar', 'seguro', 'convencido'), 'HAPPY': ('estar', 'contento/feliz', 'contento/feliz'),
    'HEAVY': ('ser', 'pesado', 'pesado'), 'LONG': ('ser', 'largo', 'largo'), 'SHORT': ('ser', 'corto', 'corto'),
    'FAST': ('ser', 'rápido', 'rápido'), 'SLOW': ('ser', 'lento', 'lento'),
    'SPARE': ('ser', 'de repuesto=', 'de repuesto='), 'EXTRA': ('ser', 'extra=', 'extra='),
    'GREAT': ('ser', 'genial', 'genial'), 'NICE': ('ser', 'agradable', 'agradable'),
    'FUN': ('ser', 'divertido', 'divertido'),
    'BEAUTIFUL': ('ser', 'bonito/precioso/hermoso', 'bonito/precioso/hermoso'),
    'HUNGRY': ('estar', 'hambriento', 'hambriento'), 'THIRSTY': ('estar', 'sediento', 'sediento'),
    'EXCITED': ('estar', 'ilusionado/emocionado', 'ilusionado/emocionado'),
    'WORRIED': ('estar', 'preocupado', 'preocupado'), 'AVAILABLE': ('estar', 'disponible', 'disponible'),
    'EASY': ('ser', 'fácil', 'fácil'), 'HARD': ('ser', 'difícil', 'difícil'), 'CHEAP': ('ser', 'barato', 'barato'),
    'EXPENSIVE': ('ser', 'caro', 'caro'), 'CLEAN': ('estar', 'limpio', 'limpio'),
    'DIRTY': ('estar', 'sucio', 'sucio'), 'RIGHT': ('ser', 'correcto', 'correcto'),
    'WRONG': ('ser', 'incorrecto', 'incorrecto'), 'IMPORTANT': ('ser', 'importante', 'importante'),
    'POSSIBLE': ('ser', 'posible', 'posible'), 'BETTER': ('estar', 'mejor=', 'mejor'),
    # LOW is "estar bajo" (la batería está baja); SHORT for a person is "ser bajo".
    'HURT': ('estar', 'herido', 'herido'), 'LOW': ('estar', 'bajo', 'bajo'),
    'STUCK': ('estar', 'atascado', 'atascado'), 'URGENT': ('ser', 'urgente', 'urgente'),
    'DANGEROUS': ('ser', 'peligroso', 'peligroso'), 'ALONE': ('estar', 'solo', 'solo'),
    'BLOCKED': ('estar', 'bloqueado/cortado', 'bloqueado/cortado'), 'FLOODED': ('estar', 'inundado', 'inundado'),
    'MISSING': ('estar', 'desaparecido', 'desaparecido'),
}

# For people and animals (subject of the predicate, or the noun the adjective is attached to).
# "Estoy caliente" is sexual and "soy corto" means dim; a person tiene calor and es bajo.
ADJ_ANIMATE = {
    'HOT': ('tener', 'calor=', 'con calor='), 'COLD': ('tener', 'frío=', 'con frío='),
    'SHORT': ('ser', 'bajo', 'bajo'),
    'HUNGRY': ('tener', 'hambre=', 'con hambre='), 'THIRSTY': ('tener', 'sed=', 'con sed='),
    'RIGHT': ('tener', 'razón=', 'con razón='), 'WRONG': ('estar', 'equivocado', 'equivocado'),
    # after a person or animal "bajo" is SHORT, so a low one is "escaso"
    'LOW': ('estar', 'escaso', 'escaso'), 'STUCK': ('estar', 'atrapado', 'atrapado'),
}
# No personal "a" before an indefinite animal (veo un oso), nor before an indefinite person after
# these verbs (necesito un médico).
ANIMAL = {'DOG', 'CAT', 'ANIMAL', 'BEAR', 'SNAKE'}
NO_A = {'NEED', 'WANT', 'HAVE'}

ADV = {
    'NOW': 'ahora/ahora mismo', 'ALREADY': 'ya', 'STILL': 'todavía/aún', 'AGAIN': 'otra vez/de nuevo',
    'ALSO': 'también', 'MAYBE': 'quizás/quizá/tal vez', 'SOON': 'pronto',
    'INSTEAD': 'en cambio/en su lugar/en vez de eso', 'ONLY': 'solamente/sólo', 'TOGETHER': 'juntos/juntas',
    'ALWAYS': 'siempre', 'SOMETIMES': 'a veces', 'PROBABLY': 'probablemente', 'DEFINITELY': 'sin duda',
    'ALMOST': 'casi', 'QUICKLY': 'rápidamente/deprisa',
}
# "solo" without the accent is always the adjective ALONE (estoy solo), never ONLY.
# Said before the verb in statements and yes/no questions (ya llegué); the rest go at the end.
ADV_FRONT = {'ALREADY', 'STILL', 'ALSO', 'MAYBE', 'ONLY', 'ALWAYS', 'SOMETIMES', 'PROBABLY', 'DEFINITELY',
             'ALMOST'}

TIME = {
    'TODAY': 'hoy', 'TOMORROW': 'mañana', 'TONIGHT': 'esta noche', 'YESTERDAY': 'ayer', 'LATER': 'más tarde',
    'THIS_MORNING': 'esta mañana', 'THIS_AFTERNOON': 'esta tarde',
    'TOMORROW_MORNING': 'mañana por la mañana', 'TOMORROW_AFTERNOON': 'mañana por la tarde',
    'TOMORROW_NIGHT': 'mañana por la noche', 'LAST_NIGHT': 'anoche', 'THIS_WEEK': 'esta semana',
    'NEXT_WEEK': 'la próxima semana/la semana que viene/la semana próxima',
    'THIS_WEEKEND': 'este fin de semana', 'AFTER_LUNCH': 'después del almuerzo/después de almorzar',
    'BEFORE_DINNER': 'antes de la cena/antes de cenar', 'AT_NOON': 'al mediodía/a mediodía',
    'AT_MIDNIGHT': 'a medianoche/a la medianoche', 'AT_SUNRISE': 'al amanecer',
    'AT_SUNSET': 'al atardecer/a la puesta del sol', 'MON': 'el lunes/lunes', 'TUE': 'el martes/martes',
    'WED': 'el miércoles/miércoles', 'THU': 'el jueves/jueves', 'FRI': 'el viernes/viernes',
    'SAT': 'el sábado/sábado', 'SUN': 'el domingo/domingo',
    'THIS_MONTH': 'este mes', 'NEXT_MONTH': 'el próximo mes/el mes que viene/el mes próximo',
    'LAST_WEEK': 'la semana pasada', 'LAST_MONTH': 'el mes pasado', 'THIS_YEAR': 'este año',
    'NEXT_YEAR': 'el próximo año/el año que viene/el año próximo', 'LAST_YEAR': 'el año pasado',
    'LAST_WEEKEND': 'el fin de semana pasado',
    'NEXT_WEEKEND': 'el próximo fin de semana/el fin de semana que viene',
    'EVERY_DAY': 'todos los días/cada día', 'AFTER_WORK': 'después del trabajo/después de trabajar',
    'DAY_AFTER_TOMORROW': 'pasado mañana',
}
# Next to these, the nosotros form shared by present and preterite (llegamos) is read as the past.
TIME_PAST = {'YESTERDAY', 'LAST_NIGHT', 'LAST_WEEK', 'LAST_MONTH', 'LAST_YEAR', 'LAST_WEEKEND'}

# A stock phrase must not also be the canonical sentence of a clause: "lo haré" and "no sé" are read
# as clauses (I will do it, I do not know), which mean the same.
INTJ = {
    'OK': 'vale/ok/de acuerdo', 'YES': 'sí', 'NO': 'no', 'THANKS': 'gracias',
    'SORRY': 'lo siento/perdón/perdona', 'HELLO': 'hola/buenas/buenas tardes', 'BYE': 'adiós/chao/chau',
    'SEE_YOU_LATER': 'hasta luego/nos vemos/hasta pronto/nos vemos luego',
    'GOOD_MORNING': 'buenos días/buen día', 'GOOD_NIGHT': 'buenas noches',
    'NO_PROBLEM': 'no hay problema/sin problema/no pasa nada',
    'OF_COURSE': 'por supuesto/claro que sí/desde luego', 'PERFECT': 'perfecto', 'GREAT': 'genial/estupendo',
    'ON_MY_WAY': 'voy de camino/voy en camino/en camino/ya voy', 'GOOD_LUCK': 'buena suerte/suerte/mucha suerte',
    'GOOD': 'bien/muy bien', 'COOL': 'guay/mola', 'NICE': 'qué bien', 'AWESOME': 'increíble/alucinante',
    'LOL': 'jaja/jajaja/jajajaja/jeje', 'YAY': 'yupi/yuju', 'WOW': 'guau/hala', 'RIGHT': 'eso es',
    'TRUE': 'es verdad/cierto/es cierto', 'SURE': 'claro', 'YES_PLEASE': 'sí, por favor',
    'LET_ME_KNOW': 'avísame/ya me dices/ya me contarás', 'ME_TOO': 'yo también',
    'HOW_ARE_YOU': 'cómo estás/qué tal/qué tal estás', 'SOUNDS_GOOD': 'me parece bien/suena bien',
    'GOT_IT': 'entendido', 'NO_THANKS': 'no, gracias', 'WILL_DO': 'así lo haré',
    'SAME_TO_YOU': 'igualmente', 'HAPPY_BIRTHDAY': 'feliz cumpleaños/feliz cumple',
    'MERRY_CHRISTMAS': 'feliz Navidad', 'HAPPY_NEW_YEAR': 'feliz año nuevo',
    'CONGRATS': 'enhorabuena/felicidades', 'TAKE_CARE': 'cuídate', 'FEEL_BETTER': 'que te mejores',
    'CANT_WAIT': 'qué ganas', 'YOURE_WELCOME': 'de nada', 'LOVE_YOU': 'te quiero mucho',
    'MISS_YOU': 'te echo de menos', 'HAVE_FUN': 'pásalo bien/diviértete', 'GOOD_JOB': 'buen trabajo/bien hecho',
    'OH_NO': 'oh no/ay no', 'REALLY': 'de verdad/en serio', 'EXACTLY': 'exacto/exactamente',
    'NOT_YET': 'todavía no/aún no', 'PLEASE': 'por favor', 'NEVER_MIND': 'no importa/da igual',
    'I_DONT_KNOW': 'ni idea', 'SAFE_TRAVELS': 'buen viaje',
    'THANKS_A_LOT': 'muchísimas gracias/muchas gracias/mil gracias', 'WHAT_HAPPENED': 'qué ha pasado/qué pasó',
    'WELCOME': 'bienvenido/bienvenida/bienvenidos/bienvenidas', 'ENJOY': 'que lo disfrutes/a disfrutar',
    'I_AGREE': 'estoy de acuerdo', 'NO_WAY': 'no puede ser/qué va', 'LOOKING_FORWARD': 'tengo muchas ganas/tengo ganas',
    'SOS': 'SOS', 'EMERGENCY': 'emergencia', 'DANGER': 'peligro', 'ALL_GOOD': 'todo bien/todo en orden',
    'STAND_BY': 'mantente a la espera/a la espera/en espera', 'CHECKING_IN': 'sin novedad/sin novedades',
    'BE_CAREFUL': 'ten cuidado/cuidado/con cuidado', 'FALSE_ALARM': 'falsa alarma',
}
INTJ_QUESTION = {'HOW_ARE_YOU', 'REALLY', 'WHAT_HAPPENED'}      # written ¿...?
INTJ_EXCLAIM = {'NICE', 'CANT_WAIT', 'EMERGENCY', 'DANGER'}                            # written ¡...!

# The speaker's stance. After "espero que" the clause is in the subjunctive.
FRAME = {'THINK': 'creo que/pienso que', 'HOPE': 'espero que', 'KNOW': 'sé que',
         'SURE': 'estoy seguro de que/estoy segura de que/estoy seguro que/estoy segura que'}

UNIT = {'MIN': 'minuto/min', 'HOUR': 'hora/h', 'DAY': 'día', 'WEEK': 'semana'}
# "luego" opens a clause as THEN, so it is not also accepted as LATER.
# "si" is IF; "sí" is YES and is never accepted without its accent.
CONN = {'AND': 'y/e', 'BUT': 'pero', 'SO': 'así que', 'BECAUSE': 'porque', 'THEN': 'luego', 'OR': 'o/u',
        'IF': 'si'}
NUMWORD = {w: i for i, w in enumerate(
    'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce'.split())}

# token -> replacement tokens, applied before parsing
CONTRACT = {
    'al': 'a el', 'del': 'de el', 'q': 'que', 'xq': 'porque', 'pq': 'porque', 'tb': 'también',
    'tmb': 'también', 'porfa': 'por favor', 'porfi': 'por favor', 'xfa': 'por favor',
    'finde': 'fin de semana', 'okay': 'ok', 'okey': 'ok', 'grax': 'gracias', 'mñn': 'mañana',
}
