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
