"""Rebuild registry.json. Preserve assigned IDs within a profile."""
import json
from pathlib import Path
R = {}
def add(kind, start, rows):
    for i,line in enumerate(rows.strip().splitlines(), start):
        key,en,es,fr = line.split('|')
        assert key not in R and i not in [x['id'] for x in R.values()]
        R[key]=dict(id=i,kind=kind,en=en,es=es,fr=fr)
add('place',1,"""
TRAILHEAD|at the trailhead|en el inicio del sendero|au départ du sentier
BRIDGE|at the bridge|en el puente|au pont
PARK|at the park|en el parque|au parc
STATION|at the train station|en la estación de tren|à la gare
CABIN|at the cabin|en la cabaña|au chalet
CAMP|at the campsite|en el campamento|au campement
CAR|at the car|junto al coche|près de la voiture
LAKE|by the lake|junto al lago|au bord du lac
OFFICE|at the office|en la oficina|au bureau
SCHOOL|at the school|en la escuela|à l’école
HOTEL|at the hotel|en el hotel|à l’hôtel
ENTRANCE|at the entrance|en la entrada|à l’entrée
EXIT|at the exit|en la salida|à la sortie
FARM|at the farm|en la granja|à la ferme
PARKING|in the parking lot|en el estacionamiento|au parking
RIVER|by the river|junto al río|près de la rivière
HOSPITAL|at the hospital|en el hospital|à l’hôpital
AIRPORT|at the airport|en el aeropuerto|à l’aéroport
MUSEUM|at the museum|en el museo|au musée
LIBRARY|at the library|en la biblioteca|à la bibliothèque
STORE|at the store|en la tienda|au magasin
CAFE|at the café|en la cafetería|au café
SUMMIT|at the summit|en la cima|au sommet
SHELTER|at the shelter|en el refugio|au refuge
HOME|at home|en casa|à la maison
BEACH|at the beach|en la playa|à la plage
CORNER|at the corner|en la esquina|au coin de la rue
BUS_STOP|at the bus stop|en la parada de autobús|à l’arrêt de bus
GATE|at the gate|en el portón|au portail
TENT|by the tent|junto a la tienda de campaña|près de la tente
""")
add('item',40,"""
WATER|drinking water|agua potable|de l’eau potable
FOOD|some food|algo de comida|de la nourriture
KEYS|the keys|las llaves|les clés
MAP|the map|el mapa|la carte
RADIO|the radio|la radio|la radio
PHONE|the phone|el teléfono|le téléphone
CHARGER|the charger|el cargador|le chargeur
BATTERY|a spare battery|una batería de repuesto|une batterie de rechange
FLASHLIGHT|a flashlight|una linterna|une lampe de poche
JACKET|a jacket|una chaqueta|une veste
BLANKET|a blanket|una manta|une couverture
BAG|the bag|la bolsa|le sac
BACKPACK|the backpack|la mochila|le sac à dos
ROPE|the rope|la cuerda|la corde
FIRST_AID|the first aid kit|el botiquín|la trousse de secours
BOOTS|the boots|las botas|les bottes
GLOVES|the gloves|los guantes|les gants
HAT|a hat|un sombrero|un chapeau
CABLE|the cable|el cable|le câble
LUNCH|lunch|el almuerzo|le déjeuner
TICKETS|the tickets|los boletos|les billets
TOOLS|the tools|las herramientas|les outils
CAMERA|the camera|la cámara|l’appareil photo
PASSPORT|the passport|el pasaporte|le passeport
WALLET|the wallet|la cartera|le portefeuille
UMBRELLA|an umbrella|un paraguas|un parapluie
HELMET|a helmet|un casco|un casque
COMPASS|a compass|una brújula|une boussole
ICE|some ice|hielo|des glaçons
BREAD|some bread|pan|du pain
COFFEE|some coffee|café|du café
MILK|some milk|leche|du lait
CLOTHES|dry clothes|ropa seca|des vêtements secs
SUITCASE|the suitcase|la maleta|la valise
BICYCLE|the bicycle|la bicicleta|le vélo
BOOK|the book|el libro|le livre
DOCUMENTS|the documents|los documentos|les documents
BOTTLE|the bottle|la botella|la bouteille
WATER_FILTER|the water filter|el filtro de agua|le filtre à eau
SOLAR_PANEL|the solar panel|el panel solar|le panneau solaire
""")
add('when',90,"""
TODAY|today|hoy|aujourd’hui
TOMORROW|tomorrow|mañana|demain
TONIGHT|tonight|esta noche|ce soir
THIS_AFTERNOON|this afternoon|esta tarde|cet après-midi
TOMORROW_AM|tomorrow morning|mañana por la mañana|demain matin
TOMORROW_PM|tomorrow afternoon|mañana por la tarde|demain après-midi
NEXT_WEEK|next week|la próxima semana|la semaine prochaine
AFTER_LUNCH|after lunch|después del almuerzo|après le déjeuner
BEFORE_DINNER|before dinner|antes de la cena|avant le dîner
AT_NOON|at noon|al mediodía|à midi
AT_MIDNIGHT|at midnight|a medianoche|à minuit
AT_SUNRISE|at sunrise|al amanecer|au lever du soleil
AT_SUNSET|at sunset|al atardecer|au coucher du soleil
THIS_WEEKEND|this weekend|este fin de semana|ce week-end
LATER|later|más tarde|plus tard
""")
# Compact constructions contain predicate and grammatical features.
add('frame',128,"""
MEET_IN|I will meet you {place} in {n} minutes.|Nos encontraremos {place} dentro de {n} minutos.|Je te retrouverai {place} dans {n} minutes.
MEET_WHEN|I will meet you {place} {when}.|Nos encontraremos {place} {when}.|Je te retrouverai {place} {when}.
WAIT|Please wait for me {place}.|Por favor, espérame {place}.|Attends-moi {place}, s’il te plaît.
LOCATED|I am {place}.|Estoy {place}.|Je suis {place}.
LOCATE_Q|Are you {place}?|¿Estás {place}?|Est-ce que tu es {place} ?
WAS|I was {place}.|Estuve {place}.|J’étais {place}.
NOT_LOCATED|I am not {place}.|No estoy {place}.|Je ne suis pas {place}.
BE_IN|I will be {place} in {n} minutes.|Estaré {place} dentro de {n} minutos.|Je serai {place} dans {n} minutes.
BRING|Please bring {item}.|Por favor, trae {item}.|Apporte {item}, s’il te plaît.
HAVE|I have {item}.|Tengo {item}.|J’ai {item}.
HAVE_Q|Do you have {item}?|¿Tienes {item}?|Est-ce que tu as {item} ?
FOUND|I found {item}.|Encontré {item}.|J’ai trouvé {item}.
FORGOT|I forgot {item}.|Olvidé {item}.|J’ai oublié {item}.
WILL_BRING|I will bring {item} {when}.|Traeré {item} {when}.|J’apporterai {item} {when}.
CAN_BRING|Can you bring {item} {when}?|¿Puedes traer {item} {when}?|Peux-tu apporter {item} {when} ?
CALL_IN|I will call you in {n} minutes.|Te llamaré dentro de {n} minutos.|Je t’appellerai dans {n} minutes.
DELAY|I will be {n} minutes late.|Llegaré con {n} minutos de retraso.|J’aurai {n} minutes de retard.
NEED_WATER|I need {n} liters of drinking water.|Necesito {n} litros de agua potable.|Il me faut {n} litres d’eau potable.
STAY|I will stay {place} for {n} minutes.|Me quedaré {place} durante {n} minutos.|Je resterai {place} pendant {n} minutes.
LEAVE|I will leave in {n} minutes.|Saldré dentro de {n} minutos.|Je partirai dans {n} minutes.
""")
# Wire order is independent of the order of words in any translation.
for spec in [
    'place,n MEET_IN BE_IN STAY',
    'place,when MEET_WHEN',
    'place WAIT LOCATED LOCATE_Q WAS NOT_LOCATED',
    'item BRING HAVE HAVE_Q FOUND FORGOT',
    'item,when WILL_BRING CAN_BRING',
    'n CALL_IN DELAY NEED_WATER LEAVE',
]:
    roles,*frames=spec.split()
    for frame in frames:
        R[frame]['roles']=roles.split(',')
Path(__file__).with_name('registry.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
