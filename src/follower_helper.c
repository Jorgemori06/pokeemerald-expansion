#include "global.h"
#include "dualocke_es.h"
#include "data.h"
#include "event_scripts.h"
#include "follower_helper.h"
#include "overworld.h"
#include "rtc.h"
#include "constants/battle.h"
#include "constants/followers.h"
#include "constants/metatile_behaviors.h"
#include "constants/pokemon.h"
#include "constants/region_map_sections.h"
#include "constants/songs.h"
#include "constants/weather.h"

#define TYPE_NOT_TYPE1 NUMBER_OF_MON_TYPES

// difficult conditional messages follow
static const u8 sCondMsg00[] = ES(_("{STR_VAR_1} danced happily."), _("{STR_VAR_1} baila con alegría."));
static const u8 sCondMsg01[] = ES(_("{STR_VAR_1} danced beautifully."), _("{STR_VAR_1} baila con mucha gracia."));
static const u8* const sCelebiTexts[] = {sCondMsg00, sCondMsg01, NULL};
static const u8 sCondMsg02[] = ES(_("{STR_VAR_1} emitted fire and shouted."), _("{STR_VAR_1} echa fuego y lanza un grito."));
static const u8 sCondMsg03[] = ES(_("{STR_VAR_1} is vigorously producing\nfire!"), _("¡{STR_VAR_1} echa fuego con muchas\nganas!"));
static const u8 sCondMsg04[] = ES(_("{STR_VAR_1} spat fire!"), _("¡{STR_VAR_1} escupe fuego!"));
static const u8 sCondMsg05[] = ES(_("{STR_VAR_1} is vigorously breathing\nfire!"), _("¡{STR_VAR_1} resopla llamas con fuerza!"));
static const u8* const sFireTexts[] = {sCondMsg02, sCondMsg03, sCondMsg04, sCondMsg05, NULL};
static const u8 sCondMsg06[] = ES(_("{STR_VAR_1} is staring straight at\nthe POKéMON LEAGUE."), _("{STR_VAR_1} mira fijamente la LIGA\nPOKéMON."));
static const u8 sCondMsg07[] = ES(_("Your POKéMON is staring intently at\nthe mountain peak."), _("Tu POKéMON mira fijamente la cima de la\nmontaña."));
static const u8 sCondMsg08[] = ES(_("Sniff sniff, something smells good!"), _("Snif, snif… ¡Qué bien huele!"));
static const u8 sCondMsg09[] = ES(_("Your POKéMON is surveying the\nshelves restlessly."), _("Tu POKéMON no para de mirar las\nestanterías."));
static const u8 sCondMsg10[] = ES(_("{STR_VAR_1} is staring intently at\nthe shelves."), _("{STR_VAR_1} mira las estanterías con\natención."));
static const u8* const sShopTexts[] = {sCondMsg09, sCondMsg10, NULL};
static const u8 sCondMsg11[] = ES(_("{STR_VAR_1} focused with a sharp\ngaze!"), _("¡{STR_VAR_1} clava la mirada!"));
static const u8 sCondMsg12[] = ES(_("{STR_VAR_1} seems very interested in\nthe bicycles."), _("A {STR_VAR_1} le interesan mucho las\nbicicletas."));
static const u8 sCondMsg13[] = ES(_("{STR_VAR_1} seems to want to touch\nthe machines!"), _("¡Parece que {STR_VAR_1} quiere tocar\nlas máquinas!"));
static const u8 sCondMsg14[] = ES(_("{STR_VAR_1} is swaying with the\nboat!"), _("¡{STR_VAR_1} se balancea con el barco!"));
static const u8 sCondMsg15[] = ES(_("{STR_VAR_1} is dancing along with\nthe rolling of the ship."), _("{STR_VAR_1} baila al ritmo del vaivén del\nbarco."));
static const u8 sCondMsg16[] = ES(_("{STR_VAR_1} doesn't want to get off\nthe boat yet!"), _("¡{STR_VAR_1} no quiere bajarse del\nbarco todavía!"));
static const u8* const sBoatTexts[] = {sCondMsg14, sCondMsg15, sCondMsg16, NULL};
static const u8 sCondMsg17[] = ES(_("{STR_VAR_1} is listening to the\nsound of the machines."), _("{STR_VAR_1} escucha el ruido de las\nmáquinas."));
static const u8* const sMachineTexts[] = {sCondMsg13, sCondMsg17, NULL};
static const u8 sCondMsg18[] = ES(_("Waah! Your POKéMON suddenly splashed\nwater!"), _("¡Uy! ¡Tu POKéMON te ha salpicado de\nagua!"));
static const u8 sCondMsg19[] = ES(_("Your POKéMON is blowing sand in the\nair!"), _("¡Tu POKéMON levanta arena por los\naires!"));
static const u8 sCondMsg20[] = ES(_("{STR_VAR_1} is playing around,\nplucking bits of grass."), _("{STR_VAR_1} juega arrancando briznas\nde hierba."));
static const u8 sCondMsg21[] = ES(_("Your POKéMON is happily looking at\nyour footprints!"), _("¡A tu POKéMON le hace gracia mirar tus\nhuellas!"));
static const u8 sCondMsg22[] = ES(_("{STR_VAR_1} is feeling nervous and a\ntouch claustrophobic."), _("{STR_VAR_1} está nervioso: aquí se\nsiente encerrado."));
static const u8 sCondMsg23[] = ES(_("{STR_VAR_1} is cautious about the\nconfined area!"), _("¡{STR_VAR_1} anda con cuidado en este\nsitio tan estrecho!"));
static const u8* const sElevatorTexts[] = {sCondMsg22, sCondMsg23, NULL};
static const u8 sCondMsg24[] = ES(_("A cold wind suddenly blew by!"), _("¡De pronto sopla un viento helado!"));
static const u8 sCondMsg25[] = ES(_("Your POKéMON almost slipped and fell\nover!"), _("¡Tu POKéMON casi resbala y se cae!"));
static const u8 sCondMsg26[] = ES(_("Your POKéMON seems surprised to\ntouch ice."), _("A tu POKéMON le sorprende tocar el\nhielo."));
static const u8* const sColdTexts[] = {sCondMsg24, sCondMsg25, sCondMsg26, NULL};
static const u8 sCondMsg27[] = ES(_("Your POKéMON has a flower petal on\nits face!"), _("¡Tu POKéMON tiene un pétalo en la cara!"));
static const u8 sCondMsg28[] = ES(_("{STR_VAR_1} is growling softly."), _("{STR_VAR_1} gruñe bajito."));
static const u8 sCondMsg29[] = ES(_("{STR_VAR_1} is trembling with fear."), _("{STR_VAR_1} tiembla de miedo."));
static const u8 sCondMsg30[] = ES(_("{STR_VAR_1} seems somehow sad…"), _("{STR_VAR_1} parece triste por algo…"));
static const u8* const sFearTexts[] = {sCondMsg29, sCondMsg30, NULL};
static const u8 sCondMsg31[] = ES(_("{STR_VAR_1} is taking shelter in the\ngrass from the rain."), _("{STR_VAR_1} se resguarda de la lluvia en\nla hierba."));
static const u8 sCondMsg32[] = ES(_("{STR_VAR_1} seems very cold."), _("{STR_VAR_1} parece que tiene mucho\nfrío."));
static const u8 sCondMsg33[] = ES(_("{STR_VAR_1} is staring at the sea."), _("{STR_VAR_1} mira el mar."));
static const u8 sCondMsg34[] = ES(_("Your POKéMON is staring intently at\nthe sea!"), _("¡Tu POKéMON mira el mar fijamente!"));
static const u8 sCondMsg35[] = ES(_("{STR_VAR_1} is looking at the\nsurging sea."), _("{STR_VAR_1} mira las olas del mar."));
static const u8* const sSeaTexts[] = {sCondMsg33, sCondMsg34, sCondMsg35, NULL};
static const u8 sCondMsg36[] = ES(_("{STR_VAR_1} is listening to the\nsound of the waterfall."), _("{STR_VAR_1} escucha el ruido de la\ncascada."));
static const u8 sCondMsg37[] = ES(_("{STR_VAR_1} seems to be happy about\nthe rain!"), _("¡A {STR_VAR_1} le encanta la lluvia!"));
static const u8 sCondMsg38[] = ES(_("{STR_VAR_1} is staring at its\nreflection in the water."), _("{STR_VAR_1} mira su reflejo en el agua."));
static const u8 sCondMsg39[] = ES(_("{STR_VAR_1} seems to relax as it\nhears the sound of rustling leaves…"), _("{STR_VAR_1} se relaja con el susurro de\nlas hojas…"));
static const u8 sCondMsg40[] = ES(_("{STR_VAR_1} is gnawing at the ice."), _("{STR_VAR_1} mordisquea el hielo."));
static const u8 sCondMsg41[] = ES(_("{STR_VAR_1} is touching the ice."), _("{STR_VAR_1} toca el hielo."));
static const u8* const sIceTexts[] = {sCondMsg26, sCondMsg40, sCondMsg41, NULL};
static const u8 sCondMsg42[] = ES(_("{STR_VAR_1}'s burn looks painful!"), _("¡Esa quemadura de {STR_VAR_1} tiene que\ndoler!"));
static const u8 sCondMsg43[] = ES(_("{STR_VAR_1} is happy to see what's\noutdoors!"), _("¡A {STR_VAR_1} le gusta ver lo que hay\nfuera!"));
static const u8 sCondMsg44[] = ES(_("{STR_VAR_1} is looking up at the\nsky."), _("{STR_VAR_1} mira al cielo."));
static const u8* const sDayTexts[] = {sCondMsg43, sCondMsg44, NULL};
static const u8 sCondMsg45[] = ES(_("Your POKéMON is staring spellbound\nat the night sky!"), _("¡Tu POKéMON mira embobado el cielo\nnocturno!"));
static const u8 sCondMsg46[] = ES(_("Your POKéMON is happily gazing at\nthe beautiful, starry sky!"), _("¡Tu POKéMON contempla feliz el cielo\nlleno de estrellas!"));
static const u8* const sNightTexts[] = {sCondMsg45, sCondMsg46, NULL};
static const u8 sCondMsg50[] = ES(_("{STR_VAR_1} is disturbed by the\nabnormal weather!"), _("¡A {STR_VAR_1} le inquieta este tiempo\ntan raro!"));

// See the struct definition in follower_helper.h for more info
const struct FollowerMsgInfoExtended gFollowerConditionalMessages[COND_MSG_COUNT] =
{
    [COND_MSG_CELEBI] =
    {
        .text = (u8*)sCelebiTexts,
        .textSpread = 1,
        .script = EventScript_FollowerDance,
        .emotion = FOLLOWER_EMOTION_NEUTRAL,
        .conditions =
        {
            MATCH_SPECIES(SPECIES_CELEBI),
        },
    },
    [COND_MSG_FIRE] =
    {
        .text = (u8*)sFireTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_NEUTRAL,
        .conditions =
        {
            MATCH_TYPES(TYPE_FIRE, TYPE_FIRE),
        },
    },
    [COND_MSG_EVER_GRANDE] =
    {
        .text = sCondMsg06,
        .script = EventScript_FollowerFaceUp,
        .emotion = FOLLOWER_EMOTION_HAPPY,
        .conditions =
        {
            MATCH_MAP(MAP_EVER_GRANDE_CITY),
        },
    },
    [COND_MSG_ROUTE_112] =
    {
        .text = sCondMsg07,
        .emotion = FOLLOWER_EMOTION_HAPPY,
        .conditions =
        {
            MATCH_MAP(MAP_ROUTE112),
        },
    },
    [COND_MSG_DAY_CARE] =
    {
        .text = sCondMsg08,
        .script = EventScript_FollowerNostalgia,
        .emotion = FOLLOWER_EMOTION_NEUTRAL,
        .conditions =
        {
            MATCH_MAP(MAP_ROUTE117_POKEMON_DAY_CARE)
        },
    },
    [COND_MSG_MART] =
    {
        .text = (u8*)sShopTexts,
        .textSpread = 1,
        .script = EventScript_FollowerLookAround,
        .emotion = FOLLOWER_EMOTION_NEUTRAL,
        .conditions =
        {
            MATCH_MUSIC(MUS_POKE_MART)
        },
    },
    [COND_MSG_VICTORY_ROAD] =
    {
        .text = sCondMsg11,
        .emotion = FOLLOWER_EMOTION_PENSIVE,
        .conditions =
        {
            MATCH_MUSIC(MUS_VICTORY_ROAD)
        },
    },
    [COND_MSG_BIKE_SHOP] =
    {
        .text = sCondMsg12,
        .emotion = FOLLOWER_EMOTION_PENSIVE,
        .conditions =
        {
            MATCH_MAP(MAP_MAUVILLE_CITY_BIKE_SHOP)
        },
    },
    [COND_MSG_MACHINES] =
    {
        .text = (u8*)sMachineTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .orFlag = 1, // match any of these maps
        .conditions =
        {
            MATCH_MAP(MAP_NEW_MAUVILLE_INSIDE),
            MATCH_MAP(MAP_SLATEPORT_CITY_STERNS_SHIPYARD_1F),
            MATCH_MAP(MAP_SLATEPORT_CITY_STERNS_SHIPYARD_2F),
        },
    },
    [COND_MSG_SAILING] =
    {
        .text = (u8*)sBoatTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .script = EventScript_FollowerLookAround,
        .conditions =
        {
            MATCH_MUSIC(MUS_SAILING),
        },
    },
    [COND_MSG_PUDDLE] =
    {
        .text = sCondMsg18,
        .script = EventScript_FollowerHopping,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_ON_MB(MB_SHALLOW_WATER, MB_PUDDLE),
        },
    },
    [COND_MSG_SAND] =
    {
        .text = sCondMsg19,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_ON_MB(MB_SAND, MB_DEEP_SAND),
        },
    },
    [COND_MSG_GRASS] =
    {
        .text = sCondMsg20,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_ON_MB(MB_TALL_GRASS, MB_LONG_GRASS),
        },
    },
    [COND_MSG_FOOTPRINTS] =
    {
        .text = sCondMsg21,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_ON_MB(MB_SAND, MB_FOOTPRINTS),
        },
    },
    [COND_MSG_ELEVATOR] =
    {
        .text = (u8*)sElevatorTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_SURPRISE,
        .conditions =
        {
            MATCH_MAP(MAP_LILYCOVE_CITY_DEPARTMENT_STORE_ELEVATOR),
        },
    },
    [COND_MSG_ICE_ROOM] =
    {
        .text = (u8*)sColdTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_SURPRISE,
        .conditions =
        {
            MATCH_MAP(MAP_SHOAL_CAVE_LOW_TIDE_ICE_ROOM),
        },
    },
    [COND_MSG_ROUTE_117] =
    {
        .text = sCondMsg27,
        .emotion = FOLLOWER_EMOTION_SURPRISE,
        .conditions =
        {
            MATCH_MAP(MAP_ROUTE117),
        },
    },
    [COND_MSG_DRAGON_GROWL] =
    {
        .text = sCondMsg28,
        .emotion = FOLLOWER_EMOTION_UPSET,
        .conditions =
        {
            MATCH_TYPES(TYPE_DRAGON, TYPE_DRAGON),
            MATCH_MAPSEC(MAPSEC_SKY_PILLAR),
        },
    },
    [COND_MSG_FEAR] =
    {
        .text = (u8*)sFearTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_UPSET,
        .conditions =
        {
            MATCH_NOT_TYPES(TYPE_GHOST, TYPE_GHOST),
            MATCH_MAPSEC(MAPSEC_MT_PYRE),
            MATCH_MUSIC(MUS_MT_PYRE),
        },
    },
    [COND_MSG_FIRE_RAIN] =
    {
        .text = sCondMsg31,
        .emotion = FOLLOWER_EMOTION_UPSET,
        .conditions =
        {
            MATCH_TYPES(TYPE_FIRE, TYPE_FIRE),
            MATCH_WEATHER(WEATHER_RAIN, WEATHER_RAIN_THUNDERSTORM),
        },
    },
    [COND_MSG_FROZEN] =
    {
        .text = sCondMsg32,
        .emotion = FOLLOWER_EMOTION_UPSET,
        .conditions =
        {
           MATCH_STATUS(STATUS1_FREEZE),
        },
    },
    [COND_MSG_SEASIDE] =
    {
        .text = (u8*)sSeaTexts,
        .textSpread = 1,
        .script = EventScript_FollowerFaceResult,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_NEAR_MB(MB_OCEAN_WATER, 5),
        },
    },
    [COND_MSG_WATERFALL] =
    {
        .text = sCondMsg36,
        .script = EventScript_FollowerFaceResult,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_NEAR_MB(MB_WATERFALL, 5),
        },
    },
    [COND_MSG_RAIN] =
    {
        .text = sCondMsg37,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
        MATCH_NOT_TYPES(TYPE_FIRE, TYPE_FIRE),
        MATCH_WEATHER(WEATHER_RAIN, WEATHER_RAIN_THUNDERSTORM)
    }
    },
    [COND_MSG_REFLECTION] =
    {
        .text = sCondMsg38,
        .script = EventScript_FollowerFaceResult,
        .emotion = FOLLOWER_EMOTION_PENSIVE,
        .conditions =
        {
            MATCH_NEAR_MB(MB_POND_WATER, 1),
        },
    },
    [COND_MSG_LEAVES] =
    {
        .text = sCondMsg39,
        .emotion = FOLLOWER_EMOTION_PENSIVE,
        .conditions =
        {
            MATCH_MAPSEC(MAPSEC_PETALBURG_WOODS),
        },
    },
    [COND_MSG_ICE] =
    {
        .text = (u8*)sIceTexts,
        .textSpread = 1,
        .script = EventScript_FollowerFaceResult,
        .emotion = FOLLOWER_EMOTION_PENSIVE,
        .conditions =
        {
            MATCH_NEAR_MB(MB_ICE, 1),
        },
    },
    [COND_MSG_BURN] =
    {
        .text = sCondMsg42,
        .emotion = FOLLOWER_EMOTION_SAD,
        .conditions =
        {
            MATCH_STATUS(STATUS1_BURN),
        },
    },
    [COND_MSG_DAY] =
    {
        .text = (u8*)sDayTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_TIME_OF_DAY(TIME_DAY),
        },
    },
    [COND_MSG_NIGHT] =
    {
        .text = (u8*)sNightTexts,
        .textSpread = 1,
        .emotion = FOLLOWER_EMOTION_MUSIC,
        .conditions =
        {
            MATCH_TIME_OF_DAY(TIME_NIGHT),
        },
    },
    [COND_MSG_ABNORMAL_WEATHER] =
    {
        .text = sCondMsg50,
        .emotion = FOLLOWER_EMOTION_SURPRISE,
        .conditions =
        {
            MATCH_MUSIC(MUS_ABNORMAL_WEATHER),
            MATCH_NOT_SPECIES(SPECIES_KYOGRE),
            MATCH_NOT_SPECIES(SPECIES_GROUDON),
            MATCH_NOT_SPECIES(SPECIES_RAYQUAZA),
        }
    },
};

// Pool of "unconditional" follower messages
const struct FollowerMessagePool gFollowerBasicMessages[FOLLOWER_EMOTION_LENGTH] =
{
    [FOLLOWER_EMOTION_HAPPY]    = {gFollowerHappyMessages,    EventScript_FollowerGeneric, FOLLOWER_HAPPY_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_NEUTRAL]  = {gFollowerNeutralMessages,  EventScript_FollowerGeneric, FOLLOWER_NEUTRAL_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_SAD]      = {gFollowerSadMessages,      EventScript_FollowerGeneric, FOLLOWER_SAD_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_UPSET]    = {gFollowerUpsetMessages,    EventScript_FollowerGeneric, FOLLOWER_UPSET_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_ANGRY]    = {gFollowerAngryMessages,    EventScript_FollowerGeneric, FOLLOWER_ANGRY_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_PENSIVE]  = {gFollowerPensiveMessages,  EventScript_FollowerGeneric, FOLLOWER_PENSIVE_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_LOVE]     = {gFollowerLoveMessages,     EventScript_FollowerGeneric, FOLLOWER_LOVE_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_SURPRISE] = {gFollowerSurpriseMessages, EventScript_FollowerGeneric, FOLLOWER_SURPRISE_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_CURIOUS]  = {gFollowerCuriousMessages,  EventScript_FollowerGeneric, FOLLOWER_CURIOUS_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_MUSIC]    = {gFollowerMusicMessages,    EventScript_FollowerGeneric, FOLLOWER_MUSIC_MESSAGE_COUNT},
    [FOLLOWER_EMOTION_POISONED] = {gFollowerPoisonedMessages, EventScript_FollowerGeneric, FOLLOWER_POISONED_MESSAGE_COUNT},
};
