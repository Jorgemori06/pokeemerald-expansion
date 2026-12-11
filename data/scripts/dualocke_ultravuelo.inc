@ Dualocke: el Ultravuelo (Miguel, 11/12/2026; tools/dualocke/crear_ultravuelo.py y src/dualocke_ultravuelo.c).
@ - La Flauta Eón la da PLUBIO en ARRECÍPOLIS, justo después de CASCADA (y a quien ya tenía CASCADA, la próxima
@   vez que le habla). Abre los lugares espejismo en el mapa de VUELO.
@ - Los dominantes: un Pokémon fuerte con aura (como los Pokémon dominantes de Alola), que se puede capturar.

@ Lo llama PLUBIO en ARRECÍPOLIS. No hace nada si ya tienes la flauta.
Dualocke_EventScript_FlautaEon::
	checkitem ITEM_EON_FLUTE
	goto_if_eq VAR_RESULT, TRUE, Common_EventScript_NopReturn
	msgbox Dualocke_Text_FlautaEon, MSGBOX_DEFAULT
	giveitem ITEM_EON_FLUTE
	setflag FLAG_DUALOCKE_UV_ISLA
	setflag FLAG_DUALOCKE_UV_BOSQUE
	setflag FLAG_DUALOCKE_UV_CUEVA
	setflag FLAG_DUALOCKE_UV_MONTE
	msgbox Dualocke_Text_FlautaEonExplica, MSGBOX_DEFAULT
	return

@ Antes del combate con un dominante (VAR_TEMP_8: la especie original; con semilla, la que toque)
Dualocke_EventScript_AvisoDominante::
	copyvar VAR_0x8004, VAR_TEMP_8
	special Dualocke_GraficoPokemonIsla
	msgbox Dualocke_Text_Dominante, MSGBOX_DEFAULT
	closemessage
	return

@ Su aura: +1 en Ataque, Defensa, Velocidad, Ataque Especial y Defensa Especial al empezar el combate
Dualocke_EventScript_AuraDominante::
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 1, 1, 1
	return

@ El objeto clave que deja un dominante (VAR_TEMP_9), después del premio. Lo llama el script del dominante.
Dualocke_EventScript_LlaveDominante::
	msgbox Dualocke_Text_LlaveDominante, MSGBOX_DEFAULT
	giveitem VAR_TEMP_9
	return

@ CIELO TORMENTOSO: el científico del INSTITUTO METEOROLÓGICO que da Castform. Con la Flauta Eón y sin el Talismán
@ Clima, reta con el Castform dominante del INSTITUTO (no se captura: FLAG_DUALOCKE_SIN_CAPTURA, que es
@ WE_FLAG_NO_CATCHING). Si se le vence, da el Talismán Clima. Si no toca, vuelve y el científico habla como siempre.
Dualocke_EventScript_RetoCastform::
	checkitem ITEM_EON_FLUTE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_NopReturn
	checkitem ITEM_WEATHER_CHARM
	goto_if_eq VAR_RESULT, TRUE, Common_EventScript_NopReturn
	msgbox Dualocke_Text_RetoCastform, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Dualocke_EventScript_RetoCastformNo
	setvar VAR_TEMP_8, SPECIES_CASTFORM_NORMAL
	call Dualocke_EventScript_AvisoDominante
	setflag FLAG_DUALOCKE_SIN_CAPTURA
	setwildbattle SPECIES_CASTFORM_NORMAL, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	clearflag FLAG_DUALOCKE_SIN_CAPTURA
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, Dualocke_EventScript_RetoCastformOtraVez
	msgbox Dualocke_Text_RetoCastformGanado, MSGBOX_DEFAULT
	giveitem ITEM_WEATHER_CHARM
	msgbox Dualocke_Text_TalismanClima, MSGBOX_DEFAULT
	release
	end

Dualocke_EventScript_RetoCastformNo::
	msgbox Dualocke_Text_RetoCastformNo, MSGBOX_DEFAULT
	release
	end

Dualocke_EventScript_RetoCastformOtraVez::
	msgbox Dualocke_Text_RetoCastformOtraVez, MSGBOX_DEFAULT
	release
	end

@ LLANURA IGNOTA: el observador de la ISLA ESPEJISMO de PACIFIDLOG (casa 5). Con la Flauta Eón y sin el Emblema
@ Llanura: si se ha vencido o capturado a los dominantes del BOSQUE SIN SENDA, la CUEVA FABULOSA y la GUARIDA
@ TORCIDA, da el emblema; si no, dice dónde están. Si no toca, vuelve y habla como siempre.
Dualocke_EventScript_AncianoLlanura::
	checkitem ITEM_EON_FLUTE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_NopReturn
	checkitem ITEM_PLAIN_EMBLEM
	goto_if_eq VAR_RESULT, TRUE, Common_EventScript_NopReturn
	goto_if_unset FLAG_DUALOCKE_DOMINANTE_SENDA, Dualocke_EventScript_AncianoPista
	goto_if_unset FLAG_DUALOCKE_DOMINANTE_FABULOSA, Dualocke_EventScript_AncianoPista
	goto_if_unset FLAG_DUALOCKE_DOMINANTE_TORCIDA, Dualocke_EventScript_AncianoPista
	msgbox Dualocke_Text_AncianoEmblema, MSGBOX_DEFAULT
	giveitem ITEM_PLAIN_EMBLEM
	msgbox Dualocke_Text_EmblemaLlanura, MSGBOX_DEFAULT
	release
	end

Dualocke_EventScript_AncianoPista::
	msgbox Dualocke_Text_AncianoPista, MSGBOX_DEFAULT
	release
	end

Dualocke_Text_FlautaEon:
	.string "PLUBIO: Una cosa más.\p"
	.string "MÁXIMO me dejó esto para ti. Es la\n"
	.string "FLAUTA EÓN.$"

Dualocke_Text_FlautaEonExplica:
	.string "Con ella, al usar VUELO verás en el\n"
	.string "mapa lugares que antes no estaban:\l"
	.string "islas, bosques, cuevas y montes\l"
	.string "espejismo.\p"
	.string "Dicen que hay más, pero que no se\n"
	.string "dejan ver así como así…$"

Dualocke_Text_Dominante:
	.string "¡Un POKéMON dominante! Su aura\n"
	.string "lo hace más fuerte.$"

Dualocke_Text_LlaveDominante:
	.string "Donde estaba el POKéMON hay algo\n"
	.string "más. Parece muy antiguo…$"

Dualocke_Text_RetoCastform:
	.string "¿Llevas la FLAUTA EÓN? Entonces\n"
	.string "ya has visto lugares espejismo.\p"
	.string "Sobre ARBORADA se forman unas\n"
	.string "nubes de tormenta muy raras.\l"
	.string "Para verlas hace falta esto…\p"
	.string "…el TALISMÁN CLIMA. Pero antes\n"
	.string "quiero ver de qué eres capaz.\p"
	.string "Nuestro CASTFORM más fuerte tiene\n"
	.string "un aura especial. Es del INSTITUTO,\l"
	.string "así que no se puede capturar.\p"
	.string "¿Te enfrentas a él?$"

Dualocke_Text_RetoCastformNo:
	.string "Cuando quieras, aquí estaré.$"

Dualocke_Text_RetoCastformOtraVez:
	.string "Vaya… Vuelve cuando quieras\n"
	.string "intentarlo otra vez.$"

Dualocke_Text_RetoCastformGanado:
	.string "¡Increíble! Te lo has ganado.$"

Dualocke_Text_TalismanClima:
	.string "Con el TALISMÁN CLIMA, el CIELO\n"
	.string "TORMENTOSO saldrá en el mapa de\l"
	.string "VUELO, sobre ARBORADA.$"

Dualocke_Text_AncianoPista:
	.string "¿Esa es la FLAUTA EÓN? Entonces\n"
	.string "has visto lo que yo llevo años\l"
	.string "buscando desde esta ventana.\p"
	.string "Dicen que hay tres sitios donde\n"
	.string "viven POKéMON dominantes: un\l"
	.string "bosque sin senda, una cueva\l"
	.string "fabulosa y una guarida torcida.\p"
	.string "Si vences a los tres, te daré algo\n"
	.string "que guardo desde hace mucho.$"

Dualocke_Text_AncianoEmblema:
	.string "¡Has vencido a los tres POKéMON\n"
	.string "dominantes! Esto es para ti.$"

Dualocke_Text_EmblemaLlanura:
	.string "Es el EMBLEMA LLANURA. Con él\n"
	.string "verás la LLANURA IGNOTA en el mapa\l"
	.string "de VUELO, al sur de la RUTA 131.$"
