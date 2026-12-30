"""Spanish lexical data for A3. First surface is canonical; the rest are accepted when parsing.

Dialect: informal peninsular Spanish (tú / vosotros). Accents are required on verb forms, because
they carry tense and person (llego / llegó, esta / está). Other words are also accepted unaccented.
"""

# One or more lemmas per concept, separated by " | ". The first lemma that fits is canonical.
#   lemma ending in -se   reflexive (me quedo, quédate)
#   ~con                  the object is introduced by "con" (reunirse con Ana)
#   +o / -o               this lemma is used only with / only without an object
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
}

# Irregular conjugation. Persons are always yo, tú, él, nosotros, vosotros, ellos.
#   sc    stem change in the present (ie / ue)        yo    irregular first person present
#   pres  the whole present                           pret  strong preterite stem, or the whole preterite
#   pret3 third persons of the preterite (él, ellos)  fut   future stem
#   imp   tú imperative    subj  negative tú imperative    ger  gerund    part  participle
_GO_PRET = 'fui fuiste fue fuimos fuisteis fueron'
IRREG = {
    'estar': dict(pres='estoy estás está estamos estáis están', pret='estuv', imp='estate', subj='estés'),
    'ser': dict(pres='soy eres es somos sois son', pret=_GO_PRET, imp='sé', subj='seas',
                impf='era eras era éramos erais eran'),
    'reunir': dict(pres='reúno reúnes reúne reunimos reunís reúnen'),
    'haber': dict(pres='he has ha hemos habéis han'),
    'tener': dict(yo='tengo', sc='ie', pret='tuv', fut='tendr', imp='ten'),
    'ir': dict(pres='voy vas va vamos vais van', pret=_GO_PRET, imp='ve', subj='vayas', ger='yendo'),
    'venir': dict(yo='vengo', sc='ie', pret='vin', fut='vendr', imp='ven', ger='viniendo'),
    'querer': dict(sc='ie', pret='quis', fut='querr'),
    'poder': dict(sc='ue'),
    'traer': dict(yo='traigo', pret='traj', ger='trayendo', part='traído'),
    'ver': dict(pres='veo ves ve vemos veis ven', pret='vi viste vio vimos visteis vieron', part='visto'),
    'encontrar': dict(sc='ue'), 'comprobar': dict(sc='ue'),
    'salir': dict(yo='salgo', fut='saldr', imp='sal'),
    'volver': dict(sc='ue', part='vuelto'), 'devolver': dict(sc='ue', part='devuelto'),
    'perder': dict(sc='ie'), 'cerrar': dict(sc='ie'), 'empezar': dict(sc='ie'), 'comenzar': dict(sc='ie'),
    'dormir': dict(sc='ue', pret3='durmió durmieron', ger='durmiendo'),
    'recoger': dict(yo='recojo'),
    'enviar': dict(pres='envío envías envía enviamos enviáis envían'),
    'conducir': dict(yo='conduzco', pret='conduj'),
    'abrir': dict(part='abierto'),
}
# States: their past is the imperfect (estaba, tenía). "Tuve el mapa" would mean "I got the map".
STATIVE = 'estar ser tener querer necesitar'.split()
SHOULD = 'debería deberías debería deberíamos deberíais deberían'      # conditional of deber

# gender (m/f, * = person or animal: takes the personal "a" as an object), then singular[|plural];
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
    'CAT': 'm* gato/gata', 'FRIEND': 'm* amigo/amiga', 'MOM': 'f* mamá/madre', 'DAD': 'm* papá/padre',
    'KID': 'm* niño/niña/hijo/hija', 'BROTHER': 'm* hermano', 'SISTER': 'f* hermana', 'NEIGHBOR': 'm* vecino/vecina',
    'BOSS': 'm* jefe/jefa', 'DOCTOR': 'm* médico/médica/doctor/doctora', 'GUIDE': 'm* guía',
    'GROUP': 'm* grupo', 'MEETING': 'f reunión', 'APPOINTMENT': 'f cita', 'PLAN': 'm plan', 'TRIP': 'm viaje',
    'HIKE': 'f excursión/caminata', 'MESSAGE': 'm mensaje', 'PHOTO': 'f foto/fotografía',
    'SIGNAL': 'f señal', 'WEATHER': 'm clima/tiempo', 'RAIN': 'f lluvia', 'STORM': 'f tormenta',
    'SNOW': 'f nieve', 'WIND': 'm viento', 'PROBLEM': 'm problema', 'QUESTION': 'f pregunta',
    'ADDRESS': 'f dirección', 'LIST': 'f lista',
}
# With mi / tu / nuestro: mi hijo, not "mi niño".
POSSESSED = {'KID': 'hijo|hijos'}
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
}

# For people and animals (subject of the predicate, or the noun the adjective is attached to).
# "Estoy caliente" is sexual and "soy corto" means dim; a person tiene calor and es bajo.
ADJ_ANIMATE = {
    'HOT': ('tener', 'calor=', 'con calor='), 'COLD': ('tener', 'frío=', 'con frío='),
    'SHORT': ('ser', 'bajo', 'bajo'),
}

ADV = {
    'NOW': 'ahora/ahora mismo', 'ALREADY': 'ya', 'STILL': 'todavía/aún', 'AGAIN': 'otra vez/de nuevo',
    'ALSO': 'también', 'MAYBE': 'quizás/quizá/tal vez', 'SOON': 'pronto',
    'INSTEAD': 'en cambio/en su lugar/en vez de eso', 'ONLY': 'solo/sólo/solamente', 'TOGETHER': 'juntos/juntas',
}
# Said before the verb in statements and yes/no questions (ya llegué); the rest go at the end.
ADV_FRONT = {'ALREADY', 'STILL', 'ALSO', 'MAYBE', 'ONLY'}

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
}
# Next to these, the nosotros form shared by present and preterite (llegamos) is read as the past.
TIME_PAST = {'YESTERDAY', 'LAST_NIGHT'}

INTJ = {
    'OK': 'vale/ok/de acuerdo', 'YES': 'sí', 'NO': 'no', 'THANKS': 'gracias/muchas gracias',
    'SORRY': 'lo siento/perdón/perdona', 'HELLO': 'hola/buenas', 'BYE': 'adiós/chao/chau',
    'SEE_YOU_LATER': 'hasta luego/nos vemos/hasta pronto/nos vemos luego',
    'GOOD_MORNING': 'buenos días/buen día', 'GOOD_NIGHT': 'buenas noches',
    'NO_PROBLEM': 'no hay problema/sin problema/no pasa nada', 'OF_COURSE': 'por supuesto/claro/claro que sí',
    'PERFECT': 'perfecto', 'GREAT': 'genial/estupendo', 'ON_MY_WAY': 'voy de camino/voy en camino/en camino/ya voy',
    'GOOD_LUCK': 'buena suerte/suerte/mucha suerte',
}

UNIT = {'MIN': 'minuto/min', 'HOUR': 'hora/h', 'DAY': 'día', 'WEEK': 'semana'}
# "luego" opens a clause as THEN, so it is not also accepted as LATER.
CONN = {'AND': 'y/e', 'BUT': 'pero', 'SO': 'así que', 'BECAUSE': 'porque', 'THEN': 'luego', 'OR': 'o/u'}
NUMWORD = {w: i for i, w in enumerate(
    'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce'.split())}

# token -> replacement tokens, applied before parsing
CONTRACT = {
    'al': 'a el', 'del': 'de el', 'q': 'que', 'xq': 'porque', 'pq': 'porque', 'tb': 'también',
    'tmb': 'también', 'porfa': 'por favor', 'porfi': 'por favor', 'xfa': 'por favor',
    'finde': 'fin de semana', 'okay': 'ok', 'okey': 'ok', 'grax': 'gracias', 'mñn': 'mañana',
}
