SantuarioAstral_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SantuarioAstral_OnTransition
	.byte 0

@ Dualocke: SANTUARIO ASTRAL (tools/dualocke/crear_biomas_rojo_fuego.py).

@ El guardián: un Pokémon fuerte que se puede capturar, como en las islas del ferry
@ (data/scripts/dualocke_islas.inc). Con semilla sale otro de su tipo (estaticos.py, islas()).
SantuarioAstral_OnTransition:
	setvar VAR_0x8004, SPECIES_HATTERENE
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

SantuarioAstral_EventScript_Pokemon::
	lock
	setvar VAR_TEMP_8, SPECIES_HATTERENE
	setvar VAR_TEMP_9, ITEM_TWISTED_SPOON
	call Dualocke_EventScript_AvisoIsla
	setwildbattle SPECIES_HATTERENE, 70
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, SantuarioAstral_EventScript_PokemonSigue
	setflag FLAG_DUALOCKE_GUARDIAN_SANTUARIO
	call Dualocke_EventScript_PremioIsla
	release
	end

SantuarioAstral_EventScript_PokemonSigue::
	release
	end

SantuarioAstral_EventScript_Vidente::
	msgbox SantuarioAstral_Text_Vidente, MSGBOX_NPC
	end

SantuarioAstral_EventScript_Estela1::
	msgbox SantuarioAstral_Text_Estela1, MSGBOX_SIGN
	end

SantuarioAstral_EventScript_Estela2::
	msgbox SantuarioAstral_Text_Estela2, MSGBOX_SIGN
	end

SantuarioAstral_EventScript_Estela3::
	msgbox SantuarioAstral_Text_Estela3, MSGBOX_SIGN
	end

SantuarioAstral_Text_Vidente:
	.string "Este santuario se hizo para\n"
	.string "mirar las estrellas.\p"
	.string "Las siete estelas son una\n"
	.string "constelación. Lee lo que dicen.\p"
	.string "Quien guarda el altar no habla,\n"
	.string "pero lo oye todo.$"

SantuarioAstral_Text_Estela1:
	.string "“Cuando la luna se esconde,\n"
	.string "las estrellas cuentan el camino.”$"

SantuarioAstral_Text_Estela2:
	.string "“Siete luces en el cielo,\n"
	.string "siete piedras en el suelo.”$"

SantuarioAstral_Text_Estela3:
	.string "“Al que llega con calma,\n"
	.string "el silencio le responde.”$"
