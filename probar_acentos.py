import asyncio
import os
import re
import tempfile
import pygame
import edge_tts

LISTA_VOCES = """
af-ZA-AdriNeural                  Female    General                
af-ZA-WillemNeural                Male      General                
am-ET-AmehaNeural                 Male      General                
am-ET-MekdesNeural                Female    General                
ar-AE-FatimaNeural                Female    General                
ar-AE-HamdanNeural                Male      General                
ar-BH-AliNeural                   Male      General                
ar-BH-LailaNeural                 Female    General                
ar-DZ-AminaNeural                 Female    General                
ar-DZ-IsmaelNeural                Male      General                
ar-EG-SalmaNeural                 Female    General                
ar-EG-ShakirNeural                Male      General                
ar-IQ-BasselNeural                Male      General                
ar-IQ-RanaNeural                  Female    General                
ar-JO-SanaNeural                  Female    General                
ar-JO-TaimNeural                  Male      General                
ar-KW-FahedNeural                 Male      General                
ar-KW-NouraNeural                 Female    General                
ar-LB-LaylaNeural                 Female    General                
ar-LB-RamiNeural                  Male      General                
ar-LY-ImanNeural                  Female    General                
ar-LY-OmarNeural                  Male      General                
ar-MA-JamalNeural                 Male      General                
ar-MA-MounaNeural                 Female    General                
ar-OM-AbdullahNeural              Male      General                
ar-OM-AyshaNeural                 Female    General                
ar-QA-AmalNeural                  Female    General                
ar-QA-MoazNeural                  Male      General                
ar-SA-HamedNeural                 Male      General                
ar-SA-ZariyahNeural               Female    General                
ar-SY-AmanyNeural                 Female    General                
ar-SY-LaithNeural                 Male      General                
ar-TN-HediNeural                  Male      General                
ar-TN-ReemNeural                  Female    General                
ar-YE-MaryamNeural                Female    General                
ar-YE-SalehNeural                 Male      General                
az-AZ-BabekNeural                 Male      General                
az-AZ-BanuNeural                  Female    General                
bg-BG-BorislavNeural              Male      General                
bg-BG-KalinaNeural                Female    General                
bn-BD-NabanitaNeural              Female    General                
bn-BD-PradeepNeural               Male      General                
bn-IN-BashkarNeural               Male      General                
bn-IN-TanishaaNeural              Female    General                
bs-BA-GoranNeural                 Male      General                
bs-BA-VesnaNeural                 Female    General  // BRASIL              
ca-ES-EnricNeural                 Male      General                
ca-ES-JoanaNeural                 Female    General                
cs-CZ-AntoninNeural               Male      General                
cs-CZ-VlastaNeural                Female    General                
cy-GB-AledNeural                  Male      General                
cy-GB-NiaNeural                   Female    General                
da-DK-ChristelNeural              Female    General                
da-DK-JeppeNeural                 Male      General                
de-AT-IngridNeural                Female    General                
de-AT-JonasNeural                 Male      General                
de-CH-JanNeural                   Male      General                
de-CH-LeniNeural                  Female    General    // RUSA            
de-DE-ChristophNeural             Male      General                
de-DE-TanjaNeural                 Female    General                
el-GR-AthinaNeural                Female    General                
el-GR-NestorasNeural              Male      General                
en-AU-NatashaNeural               Female    General                
en-AU-WilliamMultilingualNeural   Male      General                
en-CA-ClaraNeural                 Female    General                
en-CA-LiamNeural                  Male      General                
en-GB-LibbyNeural                 Female    General                
en-GB-MaisieNeural                Female    General                
en-GB-RyanNeural                  Male      General                
en-GB-SoniaNeural                 Female    General                
en-GB-ThomasNeural                Male      General                
en-HK-SamNeural                   Male      General                
en-HK-YanNeural                   Female    General                
en-IE-ConnorNeural                Male      General                
en-IE-EmilyNeural                 Female    General                
en-IN-NeerjaExpressiveNeural      Female    General                
en-IN-NeerjaNeural                Female    General                
en-IN-PrabhatNeural               Male      General                
en-KE-AsiliaNeural                Female    General                
en-KE-ChilembaNeural              Male      General                
en-NG-AbeoNeural                  Male      General                
en-NG-EzinneNeural                Female    General                
en-NZ-MitchellNeural              Male      General                
en-NZ-MollyNeural                 Female    General                
en-PH-JamesNeural                 Male      General                
en-PH-RosaNeural                  Female    General                
en-SG-LunaNeural                  Female    General                
en-SG-WayneNeural                 Male      General                
en-TZ-ElimuNeural                 Male      General                
en-TZ-ImaniNeural                 Female    General                
en-US-AnaNeural                   Female    Cartoon, Conversation  Cute
en-US-AndrewMultilingualNeural    Male      Conversation, Copilot  Warm, Confident, Authentic, Honest
en-US-AndrewNeural                Male      Conversation, Copilot  Warm, Confident, Authentic, Honest
en-US-AriaNeural                  Female    News, Novel            Positive, Confident
en-US-AvaMultilingualNeural       Female    Conversation, Copilot  Expressive, Caring, Pleasant, Friendly
en-US-AvaNeural                   Female    Conversation, Copilot  Expressive, Caring, Pleasant, Friendly
en-US-BrianMultilingualNeural     Male      Conversation, Copilot  Approachable, Casual, Sincere
en-US-BrianNeural                 Male      Conversation, Copilot  Approachable, Casual, Sincere
en-US-ChristopherNeural           Male      News, Novel            Reliable, Authority
en-US-EmmaMultilingualNeural      Female    Conversation, Copilot  Cheerful, Clear, Conversational
en-US-EmmaNeural                  Female    Conversation, Copilot  Cheerful, Clear, Conversational
en-US-EricNeural                  Male      News, Novel            Rational
en-US-GuyNeural                   Male      News, Novel            Passion
en-US-JennyNeural                 Female    General                Friendly, Considerate, Comfort
en-US-MichelleNeural              Female    News, Novel            Friendly, Pleasant
en-US-RogerNeural                 Male      News, Novel            Lively
en-US-SteffanNeural               Male      News, Novel            Rational
en-ZA-LeahNeural                  Female    General                
en-ZA-LukeNeural                  Male      General                
es-AR-ElenaNeural                 Female    General                
es-AR-TomasNeural                 Male      General                
es-BO-MarceloNeural               Male      General                
es-BO-SofiaNeural                 Female    General                
es-CL-CatalinaNeural              Female    General                
es-CL-LorenzoNeural               Male      General                
es-CO-GonzaloNeural               Male      General                
es-CO-SalomeNeural                Female    General                
es-CR-JuanNeural                  Male      General                
es-CR-MariaNeural                 Female    General                
es-CU-BelkysNeural                Female    General                
es-CU-ManuelNeural                Male      General                
es-DO-EmilioNeural                Male      General                
es-DO-RamonaNeural                Female    General                
es-EC-AndreaNeural                Female    General                
es-EC-LuisNeural                  Male      General                
es-ES-AlvaroNeural                Male      General                
es-ES-ElviraNeural                Female    General                
es-ES-XimenaNeural                Female    General                
es-GQ-JavierNeural                Male      General                
es-GQ-TeresaNeural                Female    General                
es-GT-AndresNeural                Male      General                
es-GT-MartaNeural                 Female    General                
es-HN-CarlosNeural                Male      General                
es-HN-KarlaNeural                 Female    General                
es-MX-DaliaNeural                 Female    General                
es-MX-JorgeNeural                 Male      General                
es-NI-FedericoNeural              Male      General                
es-NI-YolandaNeural               Female    General                
es-PA-MargaritaNeural             Female    General                
es-PA-RobertoNeural               Male      General                
es-PE-AlexNeural                  Male      General                
es-PE-CamilaNeural                Female    General                
es-PR-KarinaNeural                Female    General                
es-PR-VictorNeural                Male      General                
es-PY-MarioNeural                 Male      General                
es-PY-TaniaNeural                 Female    General                
es-SV-LorenaNeural                Female    General                
es-SV-RodrigoNeural               Male      General                
es-US-AlonsoNeural                Male      General                
es-US-PalomaNeural                Female    General                
es-UY-MateoNeural                 Male      General                
es-UY-ValentinaNeural             Female    General                
es-VE-PaolaNeural                 Female    General                
es-VE-SebastianNeural             Male      General                
et-EE-AnuNeural                   Female    General                
et-EE-KertNeural                  Male      General                
fa-IR-DilaraNeural                Female    General                
fa-IR-FaridNeural                 Male      General                
fi-FI-HarriNeural                 Male      General                
fi-FI-NooraNeural                 Female    General                
fil-PH-AngeloNeural               Male      General                
fil-PH-BlessicaNeural             Female    General                
fr-BE-CharlineNeural              Female    General                
fr-BE-GerardNeural                Male      General                
fr-CA-AntoineNeural               Male      General                
fr-CA-JeanNeural                  Male      General                
fr-CA-SylvieNeural                Female    General                
fr-CA-ThierryNeural               Male      General                
fr-CH-ArianeNeural                Female    General                
fr-CH-FabriceNeural               Male      General                
fr-FR-YvesNeural                  Male      General                
fr-FR-YvetteNeural                Female    General                
ga-IE-ColmNeural                  Male      General                
ga-IE-OrlaNeural                  Female    General                
gl-ES-RoiNeural                   Male      General                
gl-ES-SabelaNeural                Female    General                
gu-IN-DhwaniNeural                Female    General                
gu-IN-NiranjanNeural              Male      General                
he-IL-AvriNeural                  Male      General                
he-IL-HilaNeural                  Female    General                
hi-IN-MadhurNeural                Male      General                
hi-IN-SwaraNeural                 Female    General                
hr-HR-GabrijelaNeural             Female    General                
hr-HR-SreckoNeural                Male      General                
hu-HU-NoemiNeural                 Female    General                
hu-HU-TamasNeural                 Male      General                
id-ID-ArdiNeural                  Male      General                
id-ID-GadisNeural                 Female    General                
is-IS-GudrunNeural                Female    General                
is-IS-GunnarNeural                Male      General                
it-IT-DiegoNeural                 Male      General                
it-IT-ElsaNeural                  Female    General                
it-IT-GiuseppeMultilingualNeural  Male      General                
it-IT-IsabellaNeural              Female    General                
iu-Cans-CA-SiqiniqNeural          Female    General                
iu-Cans-CA-TaqqiqNeural           Male      General                
iu-Latn-CA-SiqiniqNeural          Female    General                
iu-Latn-CA-TaqqiqNeural           Male      General                
ja-JP-KeitaNeural                 Male      General                
ja-JP-NanamiNeural                Female    General                
jv-ID-DimasNeural                 Male      General                
jv-ID-SitiNeural                  Female    General                
ka-GE-EkaNeural                   Female    General                
ka-GE-GiorgiNeural                Male      General                
kk-KZ-AigulNeural                 Female    General                
kk-KZ-DauletNeural                Male      General                
km-KH-PisethNeural                Male      General                
km-KH-SreymomNeural               Female    General                
kn-IN-GaganNeural                 Male      General                
kn-IN-SapnaNeural                 Female    General                
ko-KR-HyunsuMultilingualNeural    Male      General                
ko-KR-InJoonNeural                Male      General                
ko-KR-SunHiNeural                 Female    General                
lo-LA-ChanthavongNeural           Male      General                
lo-LA-KeomanyNeural               Female    General                
lt-LT-LeonasNeural                Male      General                
lt-LT-OnaNeural                   Female    General                
lv-LV-EveritaNeural               Female    General                
lv-LV-NilsNeural                  Male      General                
mk-MK-AleksandarNeural            Male      General                
mk-MK-MarijaNeural                Female    General                
ml-IN-MidhunNeural                Male      General                
ml-IN-SobhanaNeural               Female    General                
mn-MN-BataaNeural                 Male      General                
mn-MN-YesuiNeural                 Female    General                
mr-IN-AarohiNeural                Female    General                
mr-IN-ManoharNeural               Male      General                
ms-MY-OsmanNeural                 Male      General                
ms-MY-YasminNeural                Female    General                
mt-MT-GraceNeural                 Female    General                
mt-MT-JosephNeural                Male      General                
my-MM-NilarNeural                 Female    General                
my-MM-ThihaNeural                 Male      General                
nb-NO-FinnNeural                  Male      General                
nb-NO-PernilleNeural              Female    General                
ne-NP-HemkalaNeural               Female    General                
ne-NP-SagarNeural                 Male      General                
nl-BE-ArnaudNeural                Male      General                
nl-BE-DenaNeural                  Female    General                
nl-NL-ColetteNeural               Female    General                
nl-NL-FennaNeural                 Female    General                
nl-NL-MaartenNeural               Male      General                
pl-PL-MarekNeural                 Male      General                
pl-PL-ZofiaNeural                 Female    General                
ps-AF-GulNawazNeural              Male      General                
ps-AF-LatifaNeural                Female    General                
pt-BR-AntonioNeural               Male      General                
pt-BR-FranciscaNeural             Female    General                
pt-BR-ThalitaMultilingualNeural   Female    General                
pt-PT-DuarteNeural                Male      General                
pt-PT-RaquelNeural                Female    General                
ro-RO-AlinaNeural                 Female    General                
ro-RO-EmilNeural                  Male      General                
ru-RU-DmitryNeural                Male      General                
ru-RU-SvetlanaNeural              Female    General                
si-LK-SameeraNeural               Male      General                
si-LK-ThiliniNeural               Female    General                
sk-SK-LukasNeural                 Male      General                
sk-SK-ViktoriaNeural              Female    General                
sl-SI-PetraNeural                 Female    General                
sl-SI-RokNeural                   Male      General                
so-SO-MuuseNeural                 Male      General                
so-SO-UbaxNeural                  Female    General                
sq-AL-AnilaNeural                 Female    General                
sq-AL-IlirNeural                  Male      General                
sr-RS-NicholasNeural              Male      General                
sr-RS-SophieNeural                Female    General                
su-ID-JajangNeural                Male      General                
su-ID-TutiNeural                  Female    General                
sv-SE-MattiasNeural               Male      General                
sv-SE-SofieNeural                 Female    General                
sw-KE-RafikiNeural                Male      General                
sw-KE-ZuriNeural                  Female    General                
sw-TZ-DaudiNeural                 Male      General                
sw-TZ-RehemaNeural                Female    General                
ta-IN-PallaviNeural               Female    General                
ta-IN-ValluvarNeural              Male      General                
ta-LK-KumarNeural                 Male      General                
ta-LK-SaranyaNeural               Female    General                
ta-MY-KaniNeural                  Female    General                
ta-MY-SuryaNeural                 Male      General                
ta-SG-AnbuNeural                  Male      General                
ta-SG-VenbaNeural                 Female    General                
te-IN-MohanNeural                 Male      General                
te-IN-ShrutiNeural                Female    General                
th-TH-NiwatNeural                 Male      General                
th-TH-PremwadeeNeural             Female    General                
tr-TR-AhmetNeural                 Male      General                
tr-TR-EmelNeural                  Female    General                
uk-UA-OstapNeural                 Male      General                
uk-UA-PolinaNeural                Female    General                
ur-IN-GulNeural                   Female    General                
ur-IN-SalmanNeural                Male      General                
ur-PK-AsadNeural                  Male      General                
ur-PK-UzmaNeural                  Female    General                
uz-UZ-MadinaNeural                Female    General                
uz-UZ-SardorNeural                Male      General                
vi-VN-HoaiMyNeural                Female    General                
vi-VN-NamMinhNeural               Male      General                
zh-CN-XiaoxiaoNeural              Female    News, Novel            Warm
zh-CN-XiaoyiNeural                Female    Cartoon, Novel         Lively
zh-CN-YunjianNeural               Male      Sports,  Novel         Passion
zh-CN-YunxiNeural                 Male      Novel                  Lively, Sunshine
zh-CN-YunxiaNeural                Male      Cartoon, Novel         Cute
zh-CN-YunyangNeural               Male      News                   Professional, Reliable
zh-CN-liaoning-XiaobeiNeural      Female    Dialect                Humorous // CHINA
zh-CN-shaanxi-XiaoniNeural        Female    Dialect                Bright
zh-HK-HiuGaaiNeural               Female    General                
zh-HK-HiuMaanNeural               Female    General                
zh-HK-WanLungNeural               Male      General                
zh-TW-HsiaoChenNeural             Female    General                
zh-TW-HsiaoYuNeural               Female    General                
zh-TW-YunJheNeural                Male      General                
zu-ZA-ThandoNeural                Female    General                
zu-ZA-ThembaNeural                Male      General                
"""

PAISES = {
    "ZA": "Sudafrica", "ET": "Etiopia", "AE": "Emiratos Arabes",
    "BH": "Barein", "DZ": "Argelia", "EG": "Egipto",
    "IQ": "Irak", "JO": "Jordania", "KW": "Kuwait",
    "LB": "Libano", "LY": "Libia", "MA": "Marruecos",
    "OM": "Oman", "QA": "Catar", "SA": "Arabia Saudita",
    "SY": "Siria", "TN": "Tunez", "YE": "Yemen",
    "AZ": "Azerbaiyan", "BG": "Bulgaria", "BD": "Bangladesh",
    "IN": "India", "BA": "Bosnia", "ES": "Espana",
    "GB": "Reino Unido", "DK": "Dinamarca", "AT": "Austria",
    "CH": "Suiza", "DE": "Alemania", "GR": "Grecia",
    "AU": "Australia", "CA": "Canada", "HK": "Hong Kong",
    "IE": "Irlanda", "KE": "Kenia", "NG": "Nigeria",
    "NZ": "Nueva Zelanda", "PH": "Filipinas", "SG": "Singapur",
    "TZ": "Tanzania", "US": "Estados Unidos", "ZA": "Sudafrica",
    "AR": "Argentina", "BO": "Bolivia", "CL": "Chile",
    "CO": "Colombia", "CR": "Costa Rica", "CU": "Cuba",
    "DO": "Republica Dominicana", "EC": "Ecuador",
    "GQ": "Guinea Ecuatorial", "GT": "Guatemala",
    "HN": "Honduras", "MX": "Mexico", "NI": "Nicaragua",
    "PA": "Panama", "PE": "Peru", "PR": "Puerto Rico",
    "PY": "Paraguay", "SV": "El Salvador", "UY": "Uruguay",
    "VE": "Venezuela", "BE": "Belgica", "FR": "Francia",
    "IT": "Italia", "JP": "Japon", "KR": "Corea del Sur",
    "CN": "China", "TW": "Taiwan", "RU": "Rusia",
    "PT": "Portugal", "BR": "Brasil", "NL": "Paises Bajos",
    "NO": "Noruega", "SE": "Suecia", "FI": "Finlandia",
    "PL": "Polonia", "RO": "Rumania", "UA": "Ucrania",
    "TR": "Turquia", "ID": "Indonesia", "MY": "Malasia",
    "TH": "Tailandia", "VN": "Vietnam", "IS": "Islandia",
    "RS": "Serbia", "HR": "Croacia", "CZ": "Chequia",
    "SK": "Eslovaquia", "SI": "Eslovenia", "HU": "Hungria",
    "EE": "Estonia", "LV": "Letonia", "LT": "Lituania",
    "GE": "Georgia", "KZ": "Kazajistan", "UZ": "Uzbekistan",
    "AF": "Afganistan", "PK": "Pakistan", "IR": "Iran",
    "LK": "Sri Lanka", "MM": "Myanmar", "KH": "Camboya",
    "LA": "Laos", "MN": "Mongolia", "JP": "Japon"
}

IDIOMAS = {
    "af": "Africano", "am": "Amharico", "ar": "Arabe",
    "az": "Azeri", "bg": "Bulgaro", "bn": "Bengali",
    "bs": "Bosnio", "ca": "Catalan", "cs": "Checo",
    "cy": "Gales", "da": "Danes", "de": "Aleman",
    "el": "Griego", "en": "Ingles", "es": "Espanol",
    "et": "Estonio", "fa": "Persa", "fi": "Fines",
    "fil": "Filipino", "fr": "Frances", "ga": "Irlandes",
    "gl": "Gallego", "gu": "Guyarati", "he": "Hebreo",
    "hi": "Hindi", "hr": "Croata", "hu": "Hungaro",
    "id": "Indonesio", "is": "Islandes", "it": "Italiano",
    "ja": "Japones", "jv": "Javanes", "ka": "Georgiano",
    "kk": "Kazajo", "km": "Camboyano", "kn": "Canarés",
    "ko": "Coreano", "lo": "Laosiano", "lt": "Lituano",
    "lv": "Leton", "mk": "Macedonio", "ml": "Malayalam",
    "mn": "Mongol", "mr": "Marathi", "ms": "Malayo",
    "mt": "Maltés", "my": "Birmano", "nb": "Noruego",
    "ne": "Nepali", "nl": "Neerlandes", "pl": "Polaco",
    "ps": "Pastun", "pt": "Portugues", "ro": "Rumano",
    "ru": "Ruso", "si": "Cingales", "sk": "Eslovaco",
    "sl": "Esloveno", "so": "Somali", "sq": "Albanes",
    "sr": "Serbio", "su": "Sundanés", "sv": "Sueco",
    "sw": "Suajili", "ta": "Tamil", "te": "Telugu",
    "th": "Tailandes", "tr": "Turco", "uk": "Ucraniano",
    "ur": "Urdu", "uz": "Uzbeko", "vi": "Vietnamita",
    "zh": "Chino", "zu": " Zulú", "iu": "Inuktitut"
}

def obtener_voces():
    voces = []

    for linea in LISTA_VOCES.splitlines():
        partes = linea.split()

        if not partes:
            continue

        identificador = partes[0]

        if not re.match(r"^[a-z]{2,3}-", identificador):
            continue

        if len(partes) < 2 or partes[1] not in ("Male", "Female"):
            continue

        segmentos = identificador.split("-")
        idioma_codigo = segmentos[0]

        if len(segmentos) > 1 and len(segmentos[1]) == 2:
            pais_codigo = segmentos[1]
            nombre_inicio = 2
        elif len(segmentos) > 2 and len(segmentos[2]) == 2:
            pais_codigo = segmentos[2]
            nombre_inicio = 3
        else:
            pais_codigo = "?"
            nombre_inicio = 1

        nombre = "-".join(segmentos[nombre_inicio:])
        nombre = nombre.replace("Multilingual", "").replace("Neural", "")
        nombre = nombre.replace("Expressive", "").strip("-")

        voces.append({
            "id": identificador,
            "pais": PAISES.get(pais_codigo, pais_codigo),
            "idioma": IDIOMAS.get(idioma_codigo, idioma_codigo),
            "nombre": nombre,
            "genero": "Hombre" if partes[1] == "Male" else "Mujer"
        })

    return voces

async def reproducir(voz):
    archivo = None

    try:
        descriptor, archivo = tempfile.mkstemp(suffix=".mp3")
        os.close(descriptor)

        comunicacion = edge_tts.Communicate(
            "Hola, soy Jarvis. Esta es mi voz de prueba. ¿Qué te parece mi acento?",
            voice=voz,
            rate="+0%"
        )

        await comunicacion.save(archivo)

        pygame.mixer.music.load(archivo)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)

        pygame.mixer.music.unload()

    finally:
        if archivo and os.path.exists(archivo):
            os.remove(archivo)

def main():
    voces = obtener_voces()

    if not voces:
        print("No se encontraron voces. Revisa la lista que pegaste.")
        return

    pygame.mixer.init()

    print("\n========== PROBADOR DE VOCES EDGE TTS ==========\n")

    for numero, voz in enumerate(voces, 1):
        print(
            f"{numero}. {voz['pais']} | {voz['idioma']} | "
            f"{voz['nombre']} | {voz['genero']}"
        )
        print(f"   {voz['id']}")

    print("\nEscribe el numero de la voz que deseas escuchar.")
    print("Escribe 0 para salir.\n")

    while True:
        seleccion = input("Seleccion: ").strip()

        if seleccion == "0":
            break

        if not seleccion.isdigit() or not 1 <= int(seleccion) <= len(voces):
            print("Numero no valido.")
            continue

        voz = voces[int(seleccion) - 1]

        print(f"\nProbando {voz['pais']} - {voz['nombre']}")

        try:
            asyncio.run(reproducir(voz["id"]))
        except Exception as error:
            print(f"Error: {error}")

    pygame.mixer.quit()
    print("Prueba finalizada.")

if __name__ == "__main__":
    main()
