"""English lexical data for A3. First surface is canonical; the rest are accepted when parsing."""

# base[,3sg,past,ing]  [+particle]  [~object preposition]  [@location preposition]
VERB = {
    'BE_AT': 'be', 'HAVE': 'have,has,had', 'GO': 'go,goes,went', 'COME': 'come,comes,came', 'NEED': 'need',
    'WANT': 'want', 'BRING': 'bring,brings,brought', 'TAKE': 'take,takes,took', 'MEET': 'meet,meets,met',
    'WAIT': 'wait ~for', 'CALL': 'call', 'SEE': 'see,sees,saw', 'FIND': 'find,finds,found',
    'LEAVE': 'leave,leaves,left', 'ARRIVE': 'arrive @at', 'RETURN': 'return', 'STAY': 'stay',
    'FORGET': 'forget,forgets,forgot,forgetting', 'LOSE': 'lose,loses,lost', 'LOOK_FOR': 'look ~for',
    'BUY': 'buy,buys,bought', 'SEND': 'send,sends,sent', 'EAT': 'eat,eats,ate', 'DRINK': 'drink,drinks,drank',
    'SLEEP': 'sleep,sleeps,slept', 'WORK': 'work', 'WALK': 'walk', 'HELP': 'help', 'FEED': 'feed,feeds,fed',
    'PICK_UP': 'pick +up', 'CHECK': 'check', 'CHARGE': 'charge', 'FIX': 'fix', 'OPEN': 'open',
    'CLOSE': 'close', 'START': 'start', 'FINISH': 'finish', 'CANCEL': 'cancel', 'CHANGE': 'change',
    'USE': 'use', 'PAY': 'pay,pays,paid', 'CARRY': 'carry', 'WASH': 'wash', 'COOK': 'cook',
    'DRIVE': 'drive,drives,drove',
}

# singular[|plural]; further "/variant" singulars are accepted when parsing
NOUN = {
    'HOME': 'home', 'CAR': 'car', 'DOG': 'dog', 'WATER': 'water', 'PHONE': 'phone', 'KEY': 'key',
    'FOOD': 'food', 'HOUSE': 'house', 'PARK': 'park', 'STORE': 'store/shop', 'WORK': 'work', 'DOOR': 'door',
    'BAG': 'bag', 'TRAIL': 'trail', 'CAMPSITE': 'campsite/camp', 'TENT': 'tent', 'LAKE': 'lake',
    'BRIDGE': 'bridge', 'TRAILHEAD': 'trailhead', 'STATION': 'station', 'CABIN': 'cabin', 'OFFICE': 'office',
    'SCHOOL': 'school', 'HOTEL': 'hotel', 'ENTRANCE': 'entrance', 'EXIT': 'exit', 'FARM': 'farm',
    'PARKING': 'parking lot', 'RIVER': 'river', 'HOSPITAL': 'hospital', 'AIRPORT': 'airport',
    'MUSEUM': 'museum', 'LIBRARY': 'library', 'CAFE': 'café/cafe', 'SUMMIT': 'summit', 'SHELTER': 'shelter',
    'BEACH': 'beach', 'CORNER': 'corner', 'BUS_STOP': 'bus stop', 'GATE': 'gate', 'YARD': 'yard',
    'GARDEN': 'garden', 'KITCHEN': 'kitchen', 'GARAGE': 'garage', 'ROOM': 'room', 'ROAD': 'road',
    'TOWN': 'town', 'VET': 'vet', 'MAP': 'map', 'RADIO': 'radio', 'CHARGER': 'charger', 'BATTERY': 'battery',
    'FLASHLIGHT': 'flashlight', 'JACKET': 'jacket', 'BLANKET': 'blanket', 'BACKPACK': 'backpack',
    'ROPE': 'rope', 'FIRST_AID_KIT': 'first aid kit', 'BOOT': 'boot', 'GLOVE': 'glove', 'HAT': 'hat',
    'CABLE': 'cable', 'LUNCH': 'lunch', 'DINNER': 'dinner', 'BREAKFAST': 'breakfast', 'TICKET': 'ticket',
    'TOOL': 'tool', 'CAMERA': 'camera', 'PASSPORT': 'passport', 'WALLET': 'wallet', 'HELMET': 'helmet',
    'COMPASS': 'compass', 'ICE': 'ice', 'BREAD': 'bread', 'COFFEE': 'coffee', 'MILK': 'milk',
    'SUITCASE': 'suitcase', 'BICYCLE': 'bicycle/bike', 'BOOK': 'book', 'DOCUMENT': 'document',
    'BOTTLE': 'bottle', 'WATER_FILTER': 'water filter', 'SOLAR_PANEL': 'solar panel', 'LEASH': 'leash',
    'COLLAR': 'collar', 'BOWL': 'bowl', 'TOY': 'toy', 'CRATE': 'crate', 'MEDICINE': 'medicine',
    'MONEY': 'money', 'GAS': 'gas', 'STOVE': 'stove', 'SLEEPING_BAG': 'sleeping bag', 'TRUCK': 'truck',
    'TRAIN': 'train', 'FLIGHT': 'flight', 'BOAT': 'boat', 'CAT': 'cat', 'FRIEND': 'friend',
    'MOM': 'mom/mum/mother', 'DAD': 'dad/father', 'KID': 'kid', 'BROTHER': 'brother', 'SISTER': 'sister',
    'NEIGHBOR': 'neighbor/neighbour', 'BOSS': 'boss', 'DOCTOR': 'doctor', 'GUIDE': 'guide', 'GROUP': 'group',
    'MEETING': 'meeting', 'APPOINTMENT': 'appointment', 'PLAN': 'plan', 'TRIP': 'trip', 'HIKE': 'hike',
    'MESSAGE': 'message', 'PHOTO': 'photo/picture/pic', 'SIGNAL': 'signal', 'WEATHER': 'weather',
    'RAIN': 'rain', 'STORM': 'storm', 'SNOW': 'snow', 'WIND': 'wind', 'PROBLEM': 'problem',
    'QUESTION': 'question', 'ADDRESS': 'address', 'LIST': 'list',
}
# Definite singular is said without "the": "at home", "after lunch".
BARE_DEF = {'HOME', 'WORK', 'LUNCH', 'DINNER', 'BREAKFAST'}

ADJ = {
    'READY': 'ready', 'LATE': 'late', 'EARLY': 'early', 'TIRED': 'tired', 'SICK': 'sick', 'COLD': 'cold',
    'HOT': 'hot', 'WET': 'wet', 'DRY': 'dry', 'LOST': 'lost', 'SAFE': 'safe', 'FINE': 'fine/ok',
    'BUSY': 'busy', 'FREE': 'free', 'OPEN': 'open', 'CLOSED': 'closed', 'BROKEN': 'broken', 'FULL': 'full',
    'EMPTY': 'empty', 'BIG': 'big', 'SMALL': 'small', 'NEW': 'new', 'OLD': 'old', 'GOOD': 'good',
    'BAD': 'bad', 'NEAR': 'nearby/near/close', 'FAR': 'far', 'SURE': 'sure', 'HAPPY': 'happy', 'HEAVY': 'heavy',
    'LONG': 'long', 'SHORT': 'short', 'FAST': 'fast', 'SLOW': 'slow', 'SPARE': 'spare', 'EXTRA': 'extra',
}

ADV = {
    'NOW': 'now/right now', 'ALREADY': 'already', 'STILL': 'still', 'AGAIN': 'again', 'ALSO': 'also',
    'MAYBE': 'maybe/perhaps', 'SOON': 'soon', 'INSTEAD': 'instead', 'ONLY': 'only', 'TOGETHER': 'together',
}

TIME = {
    'TODAY': 'today', 'TOMORROW': 'tomorrow', 'TONIGHT': 'tonight', 'YESTERDAY': 'yesterday',
    'LATER': 'later', 'THIS_MORNING': 'this morning', 'THIS_AFTERNOON': 'this afternoon',
    'TOMORROW_MORNING': 'tomorrow morning', 'TOMORROW_AFTERNOON': 'tomorrow afternoon',
    'TOMORROW_NIGHT': 'tomorrow night', 'LAST_NIGHT': 'last night', 'THIS_WEEK': 'this week',
    'NEXT_WEEK': 'next week', 'THIS_WEEKEND': 'this weekend', 'AFTER_LUNCH': 'after lunch',
    'BEFORE_DINNER': 'before dinner', 'AT_NOON': 'at noon', 'AT_MIDNIGHT': 'at midnight',
    'AT_SUNRISE': 'at sunrise', 'AT_SUNSET': 'at sunset', 'MON': 'on Monday/monday', 'TUE': 'on Tuesday/tuesday',
    'WED': 'on Wednesday/wednesday', 'THU': 'on Thursday/thursday', 'FRI': 'on Friday/friday',
    'SAT': 'on Saturday/saturday', 'SUN': 'on Sunday/sunday',
}

INTJ = {
    'OK': 'OK', 'YES': 'yes/yeah/yep', 'NO': 'no/nope', 'THANKS': 'thanks/thank you', 'SORRY': 'sorry',
    'HELLO': 'hello/hi/hey', 'BYE': 'bye/goodbye', 'SEE_YOU_LATER': 'see you later/see you soon/see you',
    'GOOD_MORNING': 'good morning', 'GOOD_NIGHT': 'good night', 'NO_PROBLEM': 'no problem/no worries',
    'OF_COURSE': 'of course', 'PERFECT': 'perfect', 'GREAT': 'great', 'ON_MY_WAY': 'on my way/omw',
    'GOOD_LUCK': 'good luck',
}

UNIT = {'MIN': 'minute/min/mins', 'HOUR': 'hour/hr/hrs', 'DAY': 'day', 'WEEK': 'week'}
CONN = {'AND': 'and', 'BUT': 'but', 'SO': 'so', 'BECAUSE': 'because', 'THEN': 'then', 'OR': 'or'}
NUMWORD = {w: i for i, w in enumerate(
    'zero one two three four five six seven eight nine ten eleven twelve'.split())}

# token -> replacement tokens, applied before parsing
CONTRACT = {
    "i'm": 'i am', 'im': 'i am', "you're": 'you are', "he's": 'he is', "she's": 'she is', "it's": 'it is',
    "we're": 'we are', "they're": 'they are', "i'll": 'i will', "you'll": 'you will', "he'll": 'he will',
    "she'll": 'she will', "it'll": 'it will', "we'll": 'we will', "they'll": 'they will',
    "don't": 'do not', 'dont': 'do not', "doesn't": 'does not', 'doesnt': 'does not', "didn't": 'did not',
    'didnt': 'did not', "can't": 'can not', 'cant': 'can not', 'cannot': 'can not', "won't": 'will not',
    'wont': 'will not', "isn't": 'is not', 'isnt': 'is not', "aren't": 'are not', "wasn't": 'was not',
    "weren't": 'were not', "shouldn't": 'should not', "where's": 'where is', "y'all": 'you all',
    'u': 'you', 'pls': 'please', 'plz': 'please', 'gonna': 'going to', 'wanna': 'want to',
    'gotta': 'have to', 'tmrw': 'tomorrow', 'okay': 'ok', 'k': 'ok', 'thx': 'thanks', 'ty': 'thanks',
}
