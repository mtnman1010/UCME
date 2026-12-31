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
    'DO': 'do,does,did', 'MAKE': 'make,makes,made', 'GET': 'get,gets,got,getting', 'KNOW': 'know,knows,knew',
    'LIKE': 'like', 'LOVE': 'love', 'TALK': 'talk', 'PLAN': 'plan,plans,planned,planning', 'ORDER': 'order',
    'VISIT': 'visit', 'TRY': 'try', 'WATCH': 'watch', 'READ': 'read,reads,read', 'PLAY': 'play',
    'RUN': 'run,runs,ran,running', 'RIDE': 'ride,rides,rode', 'REMEMBER': 'remember', 'TEXT': 'text',
    'HAPPEN': 'happen', 'REST': 'rest', 'CLEAN': 'clean', 'BOOK': 'book', 'SELL': 'sell,sells,sold',
    'LEARN': 'learn', 'WIN': 'win,wins,won,winning', 'STOP': 'stop,stops,stopped,stopping',
    'WRITE': 'write,writes,wrote', 'TRAVEL': 'travel', 'CELEBRATE': 'celebrate',
    'FALL': 'fall,falls,fell', 'BREAK': 'break,breaks,broke', 'RESCUE': 'rescue', 'EVACUATE': 'evacuate',
    'SHARE': 'share', 'FOLLOW': 'follow', 'AVOID': 'avoid', 'HURRY': 'hurry', 'CLIMB': 'climb',
    'BLEED': 'bleed,bleeds,bled',
}

# singular[|irregular plural]; further "/variant" singulars are accepted when parsing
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
    'NIGHT': 'night', 'FAMILY': 'family', 'WIFE': 'wife|wives', 'HUSBAND': 'husband', 'PARENT': 'parent',
    'SON': 'son', 'DAUGHTER': 'daughter', 'BABY': 'baby', 'PERSON': 'person|people',
    'RESERVATION': 'reservation', 'RACE': 'race', 'MOVIE': 'movie/film', 'GAME': 'game', 'PARTY': 'party',
    'BIRTHDAY': 'birthday', 'GIFT': 'gift', 'RESTAURANT': 'restaurant', 'BAR': 'bar', 'DRINK': 'drink',
    'BEER': 'beer', 'WINE': 'wine', 'IDEA': 'idea', 'THING': 'thing', 'JOB': 'job', 'NAME': 'name',
    'NUMBER': 'number', 'EMAIL': 'email', 'PACKAGE': 'package', 'BILL': 'bill', 'CLASS': 'class',
    'TEAM': 'team', 'VACATION': 'vacation', 'TRAFFIC': 'traffic', 'ACCIDENT': 'accident', 'CHURCH': 'church',
    'GYM': 'gym', 'BANK': 'bank', 'PHARMACY': 'pharmacy', 'MENU': 'menu', 'TABLE': 'table', 'BED': 'bed',
    'SHOE': 'shoe', 'COMPUTER': 'computer/laptop', 'TV': 'TV/television', 'MUSIC': 'music',
    'HELP': 'help', 'EMERGENCY': 'emergency', 'FIRE': 'fire', 'SMOKE': 'smoke', 'FLOOD': 'flood',
    'INJURY': 'injury', 'AMBULANCE': 'ambulance', 'POLICE': 'police', 'RESCUE_TEAM': 'rescue team',
    'LOCATION': 'location/position', 'POWER': 'power/electricity', 'DANGER': 'danger', 'ANIMAL': 'animal',
    'BEAR': 'bear', 'SNAKE': 'snake', 'TREE': 'tree', 'ROCK': 'rock', 'LEG': 'leg', 'ARM': 'arm',
    'HEAD': 'head', 'FOOT': 'foot|feet', 'HAND': 'hand',
}
# Definite singular is said without "the": "at home", "after lunch".
BARE_DEF = {'HOME', 'WORK', 'LUNCH', 'DINNER', 'BREAKFAST'}

ADJ = {
    'READY': 'ready', 'LATE': 'late', 'EARLY': 'early', 'TIRED': 'tired', 'SICK': 'sick', 'COLD': 'cold',
    'HOT': 'hot', 'WET': 'wet', 'DRY': 'dry', 'LOST': 'lost', 'SAFE': 'safe', 'FINE': 'fine/ok',
    'BUSY': 'busy', 'FREE': 'free', 'OPEN': 'open', 'CLOSED': 'closed', 'BROKEN': 'broken', 'FULL': 'full',
    'EMPTY': 'empty', 'BIG': 'big', 'SMALL': 'small', 'NEW': 'new', 'OLD': 'old', 'GOOD': 'good',
    'BAD': 'bad', 'NEAR': 'nearby/near/close', 'FAR': 'far', 'SURE': 'sure', 'HAPPY': 'happy/glad', 'HEAVY': 'heavy',
    'LONG': 'long', 'SHORT': 'short', 'FAST': 'fast', 'SLOW': 'slow', 'SPARE': 'spare', 'EXTRA': 'extra',
    'GREAT': 'great', 'NICE': 'nice', 'FUN': 'fun', 'BEAUTIFUL': 'beautiful', 'HUNGRY': 'hungry',
    'THIRSTY': 'thirsty', 'EXCITED': 'excited', 'WORRIED': 'worried', 'AVAILABLE': 'available', 'EASY': 'easy',
    'HARD': 'hard/difficult', 'CHEAP': 'cheap', 'EXPENSIVE': 'expensive', 'CLEAN': 'clean', 'DIRTY': 'dirty',
    'RIGHT': 'correct/right', 'WRONG': 'wrong', 'IMPORTANT': 'important', 'POSSIBLE': 'possible',
    'BETTER': 'better',
    'HURT': 'hurt/injured', 'LOW': 'low', 'STUCK': 'stuck', 'URGENT': 'urgent', 'DANGEROUS': 'dangerous',
    'ALONE': 'alone', 'BLOCKED': 'blocked', 'FLOODED': 'flooded', 'MISSING': 'missing',
}

ADV = {
    'NOW': 'now/right now', 'ALREADY': 'already', 'STILL': 'still', 'AGAIN': 'again', 'ALSO': 'also/too/as well',
    'MAYBE': 'maybe/perhaps', 'SOON': 'soon', 'INSTEAD': 'instead', 'ONLY': 'only', 'TOGETHER': 'together',
    'ALWAYS': 'always', 'SOMETIMES': 'sometimes', 'PROBABLY': 'probably', 'DEFINITELY': 'definitely',
    'ALMOST': 'almost/nearly', 'QUICKLY': 'quickly',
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
    'THIS_MONTH': 'this month', 'NEXT_MONTH': 'next month', 'LAST_WEEK': 'last week', 'LAST_MONTH': 'last month',
    'THIS_YEAR': 'this year', 'NEXT_YEAR': 'next year', 'LAST_YEAR': 'last year',
    'LAST_WEEKEND': 'last weekend', 'NEXT_WEEKEND': 'next weekend', 'EVERY_DAY': 'every day/everyday',
    'AFTER_WORK': 'after work', 'DAY_AFTER_TOMORROW': 'the day after tomorrow',
}

INTJ = {
    'OK': 'OK', 'YES': 'yes/yeah/yep', 'NO': 'no/nope', 'THANKS': 'thanks/thank you', 'SORRY': 'sorry',
    'HELLO': 'hello/hi/hey', 'BYE': 'bye/goodbye', 'SEE_YOU_LATER': 'see you later/see you soon/see you',
    'GOOD_MORNING': 'good morning', 'GOOD_NIGHT': 'good night', 'NO_PROBLEM': 'no problem/no worries',
    'OF_COURSE': 'of course', 'PERFECT': 'perfect', 'GREAT': 'great', 'ON_MY_WAY': 'on my way/omw',
    'GOOD_LUCK': 'good luck',
    'GOOD': 'good', 'COOL': 'cool', 'NICE': 'nice', 'AWESOME': 'awesome', 'LOL': 'lol/haha/hehe/lmao',
    'YAY': 'yay', 'WOW': 'wow', 'RIGHT': 'right', 'TRUE': 'true', 'SURE': 'sure', 'YES_PLEASE': 'yes please',
    'LET_ME_KNOW': 'let me know/lmk', 'ME_TOO': 'me too', 'HOW_ARE_YOU': 'how are you/how are you doing',
    'SOUNDS_GOOD': 'sounds good/sounds great', 'GOT_IT': 'got it', 'NO_THANKS': 'no thanks/no thank you',
    'WILL_DO': 'will do', 'SAME_TO_YOU': 'same to you', 'HAPPY_BIRTHDAY': 'happy birthday',
    'MERRY_CHRISTMAS': 'merry Christmas', 'HAPPY_NEW_YEAR': 'happy New Year',
    'CONGRATS': 'congrats/congratulations', 'TAKE_CARE': 'take care', 'FEEL_BETTER': 'feel better/get well soon',
    'CANT_WAIT': "can't wait", 'YOURE_WELCOME': "you're welcome", 'LOVE_YOU': 'love you', 'MISS_YOU': 'miss you',
    'HAVE_FUN': 'have fun', 'GOOD_JOB': 'good job/well done/nice job', 'OH_NO': 'oh no', 'REALLY': 'really',
    'EXACTLY': 'exactly', 'NOT_YET': 'not yet', 'PLEASE': 'please', 'NEVER_MIND': 'never mind/nevermind/nvm',
    'I_DONT_KNOW': 'no idea/idk/dunno', 'SAFE_TRAVELS': 'safe travels/have a safe trip',
    'THANKS_A_LOT': 'thanks a lot/thank you so much/thank you very much/thanks so much/many thanks',
    'WHAT_HAPPENED': 'what happened', 'WELCOME': 'welcome', 'ENJOY': 'enjoy', 'I_AGREE': 'I agree/agreed',
    'NO_WAY': 'no way', 'LOOKING_FORWARD': 'looking forward to it/look forward to it',
    'SOS': 'SOS', 'EMERGENCY': 'emergency', 'DANGER': 'danger', 'ALL_GOOD': 'all good/all is good/all ok',
    'STAND_BY': 'stand by/standby', 'CHECKING_IN': 'checking in', 'BE_CAREFUL': 'be careful/careful',
    'FALSE_ALARM': 'false alarm',
}
# Stock phrases that are questions. REALLY is one only when written with "?".
INTJ_Q = {'HOW_ARE_YOU', 'WHAT_HAPPENED', 'REALLY'}
FRAME = {'THINK': 'I think', 'HOPE': 'I hope', 'KNOW': 'I know', 'SURE': 'I am sure'}

UNIT = {'MIN': 'minute/min/mins', 'HOUR': 'hour/hr/hrs', 'DAY': 'day', 'WEEK': 'week'}
CONN = {'AND': 'and', 'BUT': 'but', 'SO': 'so', 'BECAUSE': 'because', 'THEN': 'then', 'OR': 'or', 'IF': 'if'}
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
    "weren't": 'were not', "shouldn't": 'should not', "let's": 'let us', 'lets': 'let us',
    "we'd": 'we would', "i'd": 'i would', "i've": 'i have', "we've": 'we have', "where's": 'where is', "y'all": 'you all',
    'u': 'you', 'pls': 'please', 'plz': 'please', 'gonna': 'going to', 'wanna': 'want to',
    'gotta': 'have to', 'tmrw': 'tomorrow', 'okay': 'ok', 'k': 'ok', 'thx': 'thanks', 'ty': 'thanks',
}
