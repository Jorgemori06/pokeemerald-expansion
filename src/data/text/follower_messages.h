#include "dualocke_es.h"
extern const u8 EventScript_FollowerIsShivering[];
extern const u8 EventScript_FollowerNostalgia[];
extern const u8 EventScript_FollowerHopping[];
extern const u8 EventScript_FollowerJumpOnPlayer[];
extern const u8 EventScript_FollowerCuddling[];
extern const u8 EventScript_FollowerShiverCuddling[];
extern const u8 EventScript_FollowerGetCloser[];
extern const u8 EventScript_FollowerPokingPlayer[];
extern const u8 EventScript_FollowerLookAround[];
extern const u8 EventScript_FollowerLookAway[];
extern const u8 EventScript_FollowerLookAwayBark[];
extern const u8 EventScript_FollowerLookAwayPoke[];
extern const u8 EventScript_FollowerPokeGround[];
extern const u8 EventScript_FollowerStartled[];
extern const u8 EventScript_FollowerFastHopping[];
extern const u8 EventScript_FollowerDizzy[];
extern const u8 EventScript_FollowerLookAroundScared[];
extern const u8 EventScript_FollowerDance[];
extern const u8 EventScript_FollowerLookUp[];

// 'Generic', unconditional happy messages
static const u8 sHappyMsg00[] = ES(_("{STR_VAR_1} began poking you in the\nstomach."), _("{STR_VAR_1} te da golpecitos en la\nbarriga."));
static const u8 sHappyMsg01[] = ES(_("{STR_VAR_1} is happy but shy."), _("{STR_VAR_1} se alegra, pero le da\nvergüenza."));
static const u8 sHappyMsg02[] = ES(_("{STR_VAR_1} is coming along happily."), _("{STR_VAR_1} te sigue con alegría."));
static const u8 sHappyMsg03[] = ES(_("{STR_VAR_1} is composed."), _("{STR_VAR_1} anda con mucha calma."));
static const u8 sHappyMsg04[] = ES(_("{STR_VAR_1} seems to be feeling\ngreat about walking with you!"), _("¡A {STR_VAR_1} le encanta pasear\ncontigo!"));
static const u8 sHappyMsg05[] = ES(_("{STR_VAR_1} is glowing with health."), _("{STR_VAR_1} rebosa salud."));
static const u8 sHappyMsg06[] = ES(_("{STR_VAR_1} looks very happy."), _("{STR_VAR_1} parece muy feliz."));
static const u8 sHappyMsg07[] = ES(_("{STR_VAR_1} put in extra effort."), _("{STR_VAR_1} se esfuerza más que nunca."));
static const u8 sHappyMsg08[] = ES(_("{STR_VAR_1} is smelling the scents\nof the surrounding air."), _("{STR_VAR_1} olfatea el aire de\nalrededor."));
static const u8 sHappyMsg09[] = ES(_("{STR_VAR_1} is jumping for joy!"), _("¡{STR_VAR_1} da saltos de alegría!"));
static const u8 sHappyMsg10[] = ES(_("{STR_VAR_1} is still feeling great!"), _("¡{STR_VAR_1} sigue con muchas ganas!"));
static const u8 sHappyMsg11[] = ES(_("Your POKéMON has caught the scent of\nsmoke."), _("Tu POKéMON ha notado olor a humo."));
static const u8 sHappyMsg12[] = ES(_("{STR_VAR_1} is poking at your belly."), _("{STR_VAR_1} te pincha en la barriga."));
static const u8 sHappyMsg13[] = ES(_("Your POKéMON stretched out its body\nand is relaxing."), _("Tu POKéMON se estira y se relaja."));
static const u8 sHappyMsg14[] = ES(_("{STR_VAR_1} looks like it wants to\nlead!"), _("¡Parece que {STR_VAR_1} quiere ir\ndelante!"));
static const u8 sHappyMsg15[] = ES(_("{STR_VAR_1} is doing its best to\nkeep up with you."), _("{STR_VAR_1} hace lo posible por\nseguirte el ritmo."));
static const u8 sHappyMsg16[] = ES(_("{STR_VAR_1} is happily cuddling up\nto you!"), _("¡{STR_VAR_1} se acurruca contra ti!"));
static const u8 sHappyMsg17[] = ES(_("{STR_VAR_1} is full of life!"), _("¡{STR_VAR_1} está llenito de energía!"));
static const u8 sHappyMsg18[] = ES(_("{STR_VAR_1} seems to be very happy!"), _("¡{STR_VAR_1} parece feliz de verdad!"));
static const u8 sHappyMsg19[] = ES(_("{STR_VAR_1} is so happy that it\ncan't stand still!"), _("¡{STR_VAR_1} es tan feliz que no puede\nestarse quieto!"));
static const u8 sHappyMsg20[] = ES(_("{STR_VAR_1} nodded slowly."), _("{STR_VAR_1} asiente despacio."));
static const u8 sHappyMsg21[] = ES(_("{STR_VAR_1} is very eager!"), _("¡{STR_VAR_1} tiene muchas ganas de\nseguir!"));
static const u8 sHappyMsg22[] = ES(_("{STR_VAR_1} is wandering around and\nlistening to the different sounds."), _("{STR_VAR_1} da vueltas escuchando los\nsonidos de alrededor."));
static const u8 sHappyMsg23[] = ES(_("{STR_VAR_1} looks very interested."), _("{STR_VAR_1} mira todo con mucho\ninterés."));
static const u8 sHappyMsg24[] = ES(_("{STR_VAR_1} is somehow forcing\nitself to keep going."), _("{STR_VAR_1} saca fuerzas de donde no\nlas tiene para seguir."));
static const u8 sHappyMsg25[] = ES(_("{STR_VAR_1} gave you a sunny look!"), _("¡{STR_VAR_1} te mira con una cara\nradiante!"));
static const u8 sHappyMsg26[] = ES(_("{STR_VAR_1} gives you a happy look\nand a smile."), _("{STR_VAR_1} te mira y te sonríe."));
static const u8 sHappyMsg27[] = ES(_("Your POKéMON is smelling the scent\nof flowers."), _("Tu POKéMON huele las flores."));
static const u8 sHappyMsg28[] = ES(_("{STR_VAR_1} seems very happy to see\nyou!"), _("¡A {STR_VAR_1} le alegra mucho verte!"));
static const u8 sHappyMsg29[] = ES(_("{STR_VAR_1} faced this way and\ngrinned."), _("{STR_VAR_1} se vuelve hacia ti y sonríe\nde oreja a oreja."));
static const u8 sHappyMsg30[] = ES(_("{STR_VAR_1} happily cuddled up to\nyou!"), _("¡{STR_VAR_1} se acurruca contra ti con\nalegría!"));
// Conditional messages begin here, index 31
static const u8 sHappyMsg31[] = ES(_("Your POKéMON seems happy about the\ngreat weather."), _("A tu POKéMON le gusta el buen tiempo\nque hace."));
static const u8 sHappyMsg32[] = ES(_("{STR_VAR_1} is very composed and\nsure of itself!"), _("¡{STR_VAR_1} anda con mucha calma y\nconfianza!"));

const struct FollowerMsgInfo gFollowerHappyMessages[] = {
    {sHappyMsg00, EventScript_FollowerPokingPlayer},
    {sHappyMsg01}, {sHappyMsg02}, {sHappyMsg03}, {sHappyMsg04}, {sHappyMsg05}, {sHappyMsg06}, {sHappyMsg07},
    {sHappyMsg08, EventScript_FollowerLookAround},
    {sHappyMsg09, EventScript_FollowerHopping},
    {sHappyMsg10}, {sHappyMsg11},
    {sHappyMsg12, EventScript_FollowerPokingPlayer},
    {sHappyMsg13, EventScript_FollowerLookAround},
    {sHappyMsg14}, {sHappyMsg15},
    {sHappyMsg16, EventScript_FollowerCuddling},
    {sHappyMsg17}, {sHappyMsg18},
    {sHappyMsg19, EventScript_FollowerFastHopping},
    {sHappyMsg20}, {sHappyMsg21}, {sHappyMsg22}, {sHappyMsg23}, {sHappyMsg24}, {sHappyMsg25}, {sHappyMsg26}, {sHappyMsg27}, {sHappyMsg28}, {sHappyMsg29},
    {sHappyMsg30, EventScript_FollowerCuddling},
    {sHappyMsg31}, {sHappyMsg32},
};

// Unconditional neutral messages
static const u8 sNeutralMsg00[] = ES(_("{STR_VAR_1} is steadily poking at\nthe ground."), _("{STR_VAR_1} da golpecitos en el suelo\nsin parar."));
static const u8 sNeutralMsg01[] = ES(_("{STR_VAR_1} is standing guard."), _("{STR_VAR_1} vigila los alrededores."));
static const u8 sNeutralMsg02[] = ES(_("{STR_VAR_1} is staring patiently at\nnothing at all."), _("{STR_VAR_1} mira a la nada con\npaciencia."));
static const u8 sNeutralMsg03[] = ES(_("{STR_VAR_1} is wandering around."), _("{STR_VAR_1} da vueltas por ahí."));
static const u8 sNeutralMsg04[] = ES(_("Your POKéMON yawned loudly!"), _("¡Tu POKéMON da un bostezo enorme!"));
static const u8 sNeutralMsg05[] = ES(_("Your POKéMON is looking around\nrestlessly."), _("Tu POKéMON mira a todos lados, inquieto."));
static const u8 sNeutralMsg06[] = ES(_("{STR_VAR_1} is looking this way and\nsmiling."), _("{STR_VAR_1} te mira y sonríe."));
static const u8 sNeutralMsg07[] = ES(_("{STR_VAR_1} is gazing around\nrestlessly."), _("{STR_VAR_1} no deja de mirar a su\nalrededor."));
static const u8 sNeutralMsg08[] = ES(_("{STR_VAR_1} let out a battle cry."), _("{STR_VAR_1} lanza un grito de guerra."));
static const u8 sNeutralMsg09[] = ES(_("{STR_VAR_1} danced a wonderful\ndance!"), _("¡{STR_VAR_1} se marca un baile precioso!"));
static const u8 sNeutralMsg10[] = ES(_("{STR_VAR_1} is very eager."), _("{STR_VAR_1} tiene muchas ganas de\nseguir."));
static const u8 sNeutralMsg11[] = ES(_("{STR_VAR_1} is staring intently into\nthe distance."), _("{STR_VAR_1} mira fijamente a lo lejos."));
static const u8 sNeutralMsg12[] = ES(_("{STR_VAR_1} is on the lookout!"), _("¡{STR_VAR_1} está en guardia!"));
static const u8 sNeutralMsg13[] = ES(_("{STR_VAR_1} looked off into the\ndistance and barked!"), _("¡{STR_VAR_1} mira a lo lejos y ladra!"));

const struct FollowerMsgInfo gFollowerNeutralMessages[] = {
    {sNeutralMsg00, EventScript_FollowerPokeGround},
    {sNeutralMsg01},
    {sNeutralMsg02, EventScript_FollowerLookAway},
    {sNeutralMsg03, EventScript_FollowerLookAround},
    {sNeutralMsg04},
    {sNeutralMsg05, EventScript_FollowerLookAround},
    {sNeutralMsg06}, {sNeutralMsg07}, {sNeutralMsg08},
    {sNeutralMsg09, EventScript_FollowerDance},
    {sNeutralMsg10},
    {sNeutralMsg11, EventScript_FollowerLookAway},
    {sNeutralMsg12},
    {sNeutralMsg13, EventScript_FollowerLookAwayBark},
};

// Unconditional sad messages
static const u8 sSadMsg00[] = ES(_("{STR_VAR_1} is dizzy."), _("{STR_VAR_1} tiene la cabeza dando\nvueltas."));
static const u8 sSadMsg01[] = ES(_("{STR_VAR_1} is stepping on your\nfeet!"), _("¡{STR_VAR_1} te está pisando los pies!"));
static const u8 sSadMsg02[] = ES(_("{STR_VAR_1} seems a little tired."), _("{STR_VAR_1} parece un poco cansado."));
// Conditional messages begin, index 3
static const u8 sSadMsg03[] = ES(_("{STR_VAR_1} is not happy."), _("{STR_VAR_1} no está nada contento."));
static const u8 sSadMsg04[] = ES(_("{STR_VAR_1} is going to fall down!\n"), _("¡{STR_VAR_1} se va a caer!"));
static const u8 sSadMsg05[] = ES(_("{STR_VAR_1} seems to be about to\nfall over!"), _("¡Parece que {STR_VAR_1} está a punto de\ncaerse!"));
static const u8 sSadMsg06[] = ES(_("{STR_VAR_1} is trying very hard to\nkeep up with you…"), _("{STR_VAR_1} se esfuerza mucho para\nseguirte…"));
static const u8 sSadMsg07[] = ES(_("{STR_VAR_1} is nervous."), _("{STR_VAR_1} está nervioso."));

const struct FollowerMsgInfo gFollowerSadMessages[] = {
    {sSadMsg00, EventScript_FollowerDizzy},
    {sSadMsg01}, {sSadMsg02},
    {sSadMsg03}, {sSadMsg04}, {sSadMsg05}, {sSadMsg06}, {sSadMsg07},
};

// Unconditional upset messages
static const u8 sUpsetMsg00[] = ES(_("{STR_VAR_1} seems unhappy somehow…"), _("{STR_VAR_1} parece triste por algo…"));
static const u8 sUpsetMsg01[] = ES(_("{STR_VAR_1} is making an unhappy\nface."), _("{STR_VAR_1} pone cara de pena."));
static const u8 sUpsetMsg02[] = ES(_("…Your POKéMON seems a little\ncold."), _("…Tu POKéMON parece que tiene un poco\nde frío."));
// Conditional messages, index 3
static const u8 sUpsetMsg03[] = ES(_("{STR_VAR_1} is taking shelter in the\ngrass from the rain."), _("{STR_VAR_1} se resguarda de la lluvia en\nla hierba."));

const struct FollowerMsgInfo gFollowerUpsetMessages[] = {
    {sUpsetMsg00}, {sUpsetMsg01},
    {sUpsetMsg02, EventScript_FollowerIsShivering},
    {sUpsetMsg03},
};

// Unconditional angry messages
static const u8 sAngryMsg00[] = ES(_("{STR_VAR_1} let out a roar!"), _("¡{STR_VAR_1} suelta un rugido!"));
static const u8 sAngryMsg01[] = ES(_("{STR_VAR_1} is making a face like\nit's angry!"), _("¡{STR_VAR_1} pone cara de enfado!"));
static const u8 sAngryMsg02[] = ES(_("{STR_VAR_1} seems to be angry for\nsome reason."), _("Parece que {STR_VAR_1} se ha enfadado\npor algo."));
static const u8 sAngryMsg03[] = ES(_("Your POKéMON turned to face the\nother way, showing a defiant face."), _("Tu POKéMON se da la vuelta y pone cara\nde desafío."));
static const u8 sAngryMsg04[] = ES(_("{STR_VAR_1} cried out."), _("{STR_VAR_1} lanza un grito."));

const struct FollowerMsgInfo gFollowerAngryMessages[] = {
    {sAngryMsg00}, {sAngryMsg01}, {sAngryMsg02},
    {sAngryMsg03, EventScript_FollowerLookAway},
    {sAngryMsg04},
};

// Unconditional pensive messages
static const u8 sPensiveMsg00[] = ES(_("{STR_VAR_1} is looking down\nsteadily."), _("{STR_VAR_1} mira al suelo sin moverse."));
static const u8 sPensiveMsg01[] = ES(_("{STR_VAR_1} is surveying the area."), _("{STR_VAR_1} examina la zona."));
static const u8 sPensiveMsg02[] = ES(_("{STR_VAR_1} is peering down."), _("{STR_VAR_1} mira hacia abajo."));
static const u8 sPensiveMsg03[] = ES(_("{STR_VAR_1} is somehow fighting off\nsleep…"), _("{STR_VAR_1} lucha contra el sueño…"));
static const u8 sPensiveMsg04[] = ES(_("{STR_VAR_1} seems to be wandering\naround."), _("Parece que {STR_VAR_1} anda sin rumbo."));
static const u8 sPensiveMsg05[] = ES(_("{STR_VAR_1} is looking around\nabsentmindedly."), _("{STR_VAR_1} mira a su alrededor, en las\nnubes."));
static const u8 sPensiveMsg06[] = ES(_("{STR_VAR_1} yawned very loudly!"), _("¡{STR_VAR_1} da un bostezo enorme!"));
static const u8 sPensiveMsg07[] = ES(_("{STR_VAR_1} is relaxing comfortably."), _("{STR_VAR_1} descansa a gusto."));
static const u8 sPensiveMsg08[] = ES(_("{STR_VAR_1} is staring steadfastly\nat your face."), _("{STR_VAR_1} no te quita los ojos de\nencima."));
static const u8 sPensiveMsg09[] = ES(_("{STR_VAR_1} is staring intently at\nyour face."), _("{STR_VAR_1} te mira a la cara fijamente."));
static const u8 sPensiveMsg10[] = ES(_("{STR_VAR_1} is focusing its\nattention on you."), _("{STR_VAR_1} está pendiente de ti."));
static const u8 sPensiveMsg11[] = ES(_("{STR_VAR_1} is staring into the\ndepths."), _("{STR_VAR_1} mira hacia el fondo."));
static const u8 sPensiveMsg12[] = ES(_("{STR_VAR_1} is sniffing at the\nground."), _("{STR_VAR_1} olisquea el suelo."));
static const u8 sPensiveMsg13[] = ES(_("Your POKéMON is staring intently at\nnothing."), _("Tu POKéMON mira fijamente a la nada."));
static const u8 sPensiveMsg14[] = ES(_("{STR_VAR_1} focused with a sharp\ngaze!"), _("¡{STR_VAR_1} clava la mirada!"));
static const u8 sPensiveMsg15[] = ES(_("{STR_VAR_1} is concentrating."), _("{STR_VAR_1} se concentra."));
static const u8 sPensiveMsg16[] = ES(_("{STR_VAR_1} faced this way and\nnodded."), _("{STR_VAR_1} se vuelve hacia ti y\nasiente."));
static const u8 sPensiveMsg17[] = ES(_("{STR_VAR_1} seems a bit nervous…"), _("{STR_VAR_1} parece algo nervioso…"));
static const u8 sPensiveMsg18[] = ES(_("{STR_VAR_1} is looking at your\nfootprints."), _("{STR_VAR_1} mira tus huellas."));
static const u8 sPensiveMsg19[] = ES(_("{STR_VAR_1} is staring straight into\nyour eyes."), _("{STR_VAR_1} te mira directamente a los\nojos."));

const struct FollowerMsgInfo gFollowerPensiveMessages[] = {
    {sPensiveMsg00},
    {sPensiveMsg01, EventScript_FollowerLookAround},
    {sPensiveMsg02}, {sPensiveMsg03}, {sPensiveMsg04},
    {sPensiveMsg05, EventScript_FollowerLookAround},
    {sPensiveMsg06}, {sPensiveMsg07}, {sPensiveMsg08}, {sPensiveMsg09}, {sPensiveMsg10},
    {sPensiveMsg11, EventScript_FollowerLookAway},
    {sPensiveMsg12, EventScript_FollowerPokeGround},
    {sPensiveMsg13, EventScript_FollowerLookAway},
    {sPensiveMsg14}, {sPensiveMsg15}, {sPensiveMsg16}, {sPensiveMsg17}, {sPensiveMsg18}, {sPensiveMsg19},
};

// All 'love' messages are unconditional
static const u8 sLoveMsg00[] = ES(_("{STR_VAR_1} suddenly started walking\ncloser!"), _("¡{STR_VAR_1} se te acerca de repente!"));
static const u8 sLoveMsg01[] = ES(_("{STR_VAR_1} cheeks are becoming\nrosy!"), _("¡A {STR_VAR_1} se le ponen las mejillas\nrojas!"));
static const u8 sLoveMsg02[] = ES(_("Woah! {STR_VAR_1} suddenly hugged\nyou!"), _("¡Anda! ¡{STR_VAR_1} te ha dado un\nabrazo!"));
static const u8 sLoveMsg03[] = ES(_("Woah! {STR_VAR_1} is suddenly\nplayful!"), _("¡Anda! ¡A {STR_VAR_1} le han entrado\nganas de jugar!"));
static const u8 sLoveMsg04[] = ES(_("{STR_VAR_1} is rubbing against your\nlegs!"), _("¡{STR_VAR_1} se frota contra tus\npiernas!"));
static const u8 sLoveMsg05[] = ES(_("{STR_VAR_1} blushes."), _("{STR_VAR_1} se pone colorado."));
static const u8 sLoveMsg06[] = ES(_("Ah! {STR_VAR_1} cuddles you!"), _("¡Oh! ¡{STR_VAR_1} se acurruca contigo!"));
static const u8 sLoveMsg07[] = ES(_("{STR_VAR_1} is regarding you with\nadoration!"), _("¡{STR_VAR_1} te mira con adoración!"));
static const u8 sLoveMsg08[] = ES(_("{STR_VAR_1} got closer to you."), _("{STR_VAR_1} se pone a tu lado."));
static const u8 sLoveMsg09[] = ES(_("{STR_VAR_1} is keeping close to your\nfeet."), _("{STR_VAR_1} no se separa de tus pies."));

const struct FollowerMsgInfo gFollowerLoveMessages[] = {
    {sLoveMsg00, EventScript_FollowerGetCloser},
    {sLoveMsg01},
    {sLoveMsg02, EventScript_FollowerCuddling},
    {sLoveMsg03},
    {sLoveMsg04, EventScript_FollowerCuddling},
    {sLoveMsg05},
    {sLoveMsg06, EventScript_FollowerCuddling},
    {sLoveMsg07},
    {sLoveMsg08, EventScript_FollowerGetCloser},
    {sLoveMsg09},
};

// Unconditional surprised messages
static const u8 sSurpriseMsg00[] = ES(_("{STR_VAR_1} is in danger of falling\nover!"), _("¡{STR_VAR_1} está a punto de caerse!"));
static const u8 sSurpriseMsg01[] = ES(_("{STR_VAR_1} bumped into you!"), _("¡{STR_VAR_1} se ha chocado contigo!"));
static const u8 sSurpriseMsg02[] = ES(_("{STR_VAR_1} doesn't seem to be used\nto its own name yet."), _("Parece que {STR_VAR_1} aún no se ha\nacostumbrado a su nombre."));
static const u8 sSurpriseMsg03[] = ES(_("{STR_VAR_1} is peering down."), _("{STR_VAR_1} mira hacia abajo."));
static const u8 sSurpriseMsg04[] = ES(_("Your POKéMON stumbled and nearly\nfell!"), _("¡Tu POKéMON ha tropezado y casi se cae!"));
static const u8 sSurpriseMsg05[] = ES(_("{STR_VAR_1} feels something and is\nhowling!"), _("¡{STR_VAR_1} nota algo y se pone a\naullar!"));
static const u8 sSurpriseMsg06[] = ES(_("{STR_VAR_1} seems refreshed!"), _("¡{STR_VAR_1} parece como nuevo!"));
static const u8 sSurpriseMsg07[] = ES(_("{STR_VAR_1} suddenly turned around\nand started barking!"), _("¡{STR_VAR_1} se da la vuelta de golpe y\nladra!"));
static const u8 sSurpriseMsg08[] = ES(_("{STR_VAR_1} suddenly turned around!"), _("¡{STR_VAR_1} se da la vuelta de golpe!"));
static const u8 sSurpriseMsg09[] = ES(_("Your POKéMON was surprised that you\nsuddenly spoke to it!"), _("¡Tu POKéMON se ha llevado un susto al\noírte hablar!"));
static const u8 sSurpriseMsg10[] = ES(_("Sniff sniff, something smells really\ngood!"), _("Snif, snif… ¡Aquí huele muy bien!"));
static const u8 sSurpriseMsg11[] = ES(_("{STR_VAR_1} feels refreshed."), _("{STR_VAR_1} se siente como nuevo."));
static const u8 sSurpriseMsg12[] = ES(_("{STR_VAR_1} is wobbling and seems\nabout to fall over."), _("{STR_VAR_1} se tambalea y parece que se\nva a caer."));
static const u8 sSurpriseMsg13[] = ES(_("{STR_VAR_1} is in danger of falling\nover."), _("{STR_VAR_1} está a punto de caerse."));
static const u8 sSurpriseMsg14[] = ES(_("{STR_VAR_1} is walking along\ncautiously."), _("{STR_VAR_1} anda con cuidado."));
static const u8 sSurpriseMsg15[] = ES(_("{STR_VAR_1} is getting tense with\nnervous energy."), _("{STR_VAR_1} está tenso y no para\nquieto."));
static const u8 sSurpriseMsg16[] = ES(_("{STR_VAR_1} sensed something strange\nand was surprised!"), _("¡{STR_VAR_1} ha notado algo raro y se ha\nasustado!"));
static const u8 sSurpriseMsg17[] = ES(_("{STR_VAR_1} is scared and snuggled\nup to you!"), _("¡{STR_VAR_1} tiene miedo y se acurruca\ncontra ti!"));
static const u8 sSurpriseMsg18[] = ES(_("{STR_VAR_1} is feeling an unusual\npresence…"), _("{STR_VAR_1} nota una presencia\nextraña…"));
static const u8 sSurpriseMsg19[] = ES(_("{STR_VAR_1} is getting tense with\nnervous energy."), _("{STR_VAR_1} está tenso y no para\nquieto."));
// Conditional messages, index 20
static const u8 sSurpriseMsg20[] = ES(_("{STR_VAR_1} seems to be very\nsurprised that it is raining!"), _("¡A {STR_VAR_1} le sorprende mucho que\nllueva!"));

const struct FollowerMsgInfo gFollowerSurpriseMessages[] = {
    {sSurpriseMsg00},
    {sSurpriseMsg01, EventScript_FollowerPokingPlayer},
    {sSurpriseMsg02}, {sSurpriseMsg03}, {sSurpriseMsg04}, {sSurpriseMsg05}, {sSurpriseMsg06},
    {sSurpriseMsg07, EventScript_FollowerLookAwayBark},
    {sSurpriseMsg08, EventScript_FollowerLookAway},
    {sSurpriseMsg09},
    {sSurpriseMsg10, EventScript_FollowerLookAround},
    {sSurpriseMsg11}, {sSurpriseMsg12}, {sSurpriseMsg13}, {sSurpriseMsg14}, {sSurpriseMsg15}, {sSurpriseMsg16},
    {sSurpriseMsg17, EventScript_FollowerCuddling},
    {sSurpriseMsg18},
    {sSurpriseMsg19, EventScript_FollowerLookAround},
    {sSurpriseMsg20},
};

// Unconditional curious messages
static const u8 sCuriousMsg00[] = ES(_("Your POKéMON is looking around\nrestlessly for something."), _("Tu POKéMON busca algo mirando a todos\nlados."));
static const u8 sCuriousMsg01[] = ES(_("Your POKéMON wasn't watching where\nit was going and ran into you!"), _("¡Tu POKéMON no miraba por dónde iba y se\nha chocado contigo!"));
static const u8 sCuriousMsg02[] = ES(_("Sniff, sniff! Is there something\nnearby?"), _("¡Snif, snif! ¿Habrá algo por aquí?"));
static const u8 sCuriousMsg03[] = ES(_("{STR_VAR_1} is rolling a pebble\naround playfully."), _("{STR_VAR_1} juega a hacer rodar una\npiedrecita."));
static const u8 sCuriousMsg04[] = ES(_("{STR_VAR_1} is wandering around and\nsearching for something."), _("{STR_VAR_1} da vueltas buscando algo."));
static const u8 sCuriousMsg05[] = ES(_("{STR_VAR_1} is sniffing at you."), _("{STR_VAR_1} te olisquea."));
static const u8 sCuriousMsg06[] = ES(_("{STR_VAR_1} seems to be a little\nhesitant…"), _("{STR_VAR_1} parece que no se decide…"));

const struct FollowerMsgInfo gFollowerCuriousMessages[] = {
    {sCuriousMsg00, EventScript_FollowerLookAround},
    {sCuriousMsg01, EventScript_FollowerPokingPlayer},
    {sCuriousMsg02}, {sCuriousMsg03},
    {sCuriousMsg04, EventScript_FollowerLookAround},
    {sCuriousMsg05}, {sCuriousMsg06},
};

// Unconditional music messages
static const u8 sMusicMsg00[] = ES(_("{STR_VAR_1} is showing off its\nagility!"), _("¡{STR_VAR_1} presume de lo ágil que es!"));
static const u8 sMusicMsg01[] = ES(_("{STR_VAR_1} is moving around\nhappily!"), _("¡{STR_VAR_1} se mueve con alegría!"));
static const u8 sMusicMsg02[] = ES(_("Woah! {STR_VAR_1} suddenly started\ndancing in happiness!"), _("¡Anda! ¡{STR_VAR_1} se ha puesto a\nbailar de alegría!"));
static const u8 sMusicMsg03[] = ES(_("{STR_VAR_1} is steadily keeping up\nwith you!"), _("¡{STR_VAR_1} te sigue el paso sin\nproblemas!"));
static const u8 sMusicMsg04[] = ES(_("{STR_VAR_1} seems to want to play\nwith you."), _("Parece que {STR_VAR_1} quiere jugar\ncontigo."));
static const u8 sMusicMsg05[] = ES(_("{STR_VAR_1} is happy skipping about."), _("{STR_VAR_1} va dando saltitos de\nalegría."));
static const u8 sMusicMsg06[] = ES(_("{STR_VAR_1} is singing and humming."), _("{STR_VAR_1} canturrea una canción."));
static const u8 sMusicMsg07[] = ES(_("{STR_VAR_1} is nipping at your feet!"), _("¡{STR_VAR_1} te mordisquea los pies!"));
static const u8 sMusicMsg08[] = ES(_("{STR_VAR_1} turns around and looks\nat you."), _("{STR_VAR_1} se da la vuelta y te mira."));
static const u8 sMusicMsg09[] = ES(_("{STR_VAR_1} is working hard to show\noff its mighty power!"), _("¡{STR_VAR_1} quiere demostrar toda su\nfuerza!"));
static const u8 sMusicMsg10[] = ES(_("Whoa! {STR_VAR_1} suddenly danced in\nhappiness!"), _("¡Hala! ¡{STR_VAR_1} se pone a bailar de\nalegría!"));
static const u8 sMusicMsg11[] = ES(_("{STR_VAR_1} is cheerful!"), _("¡{STR_VAR_1} está de muy buen humor!"));
static const u8 sMusicMsg12[] = ES(_("{STR_VAR_1} is jumping around in a\ncarefree way!"), _("¡{STR_VAR_1} salta por ahí sin\npreocupaciones!"));
static const u8 sMusicMsg13[] = ES(_("Your POKéMON seems to be smelling a\nnostalgically familiar scent…"), _("Parece que tu POKéMON reconoce un olor\nde otros tiempos…"));
// Conditional music messages, index 14
static const u8 sMusicMsg14[] = ES(_("{STR_VAR_1} is very happy about the\nrain."), _("A {STR_VAR_1} le encanta la lluvia."));

const struct FollowerMsgInfo gFollowerMusicMessages[] = {
    {sMusicMsg00, EventScript_FollowerLookAround},
    {sMusicMsg01},
    {sMusicMsg02, EventScript_FollowerDance},
    {sMusicMsg03},
    {sMusicMsg04, EventScript_FollowerHopping},
    {sMusicMsg05, EventScript_FollowerHopping},
    {sMusicMsg06}, {sMusicMsg07}, {sMusicMsg08}, {sMusicMsg09},
    {sMusicMsg10, EventScript_FollowerDance},
    {sMusicMsg11},
    {sMusicMsg12, EventScript_FollowerHopping},
    {sMusicMsg13, EventScript_FollowerNostalgia},
    {sMusicMsg14}
};


static const u8 sPoisonedMsg00[] = ES(_("{STR_VAR_1} is shivering with the\neffects of being poisoned."), _("{STR_VAR_1} tiembla por culpa del\nveneno."));

const struct FollowerMsgInfo gFollowerPoisonedMessages[] = {
    {sPoisonedMsg00, EventScript_FollowerIsShivering},
};
