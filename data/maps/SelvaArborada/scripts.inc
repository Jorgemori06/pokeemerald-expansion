SelvaArborada_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SelvaArborada_OnTransition
	.byte 0

@ Dualocke: SELVA ARBORADA (tools/dualocke/crear_biomas_rojo_fuego.py).

@ El guardián: un Pokémon fuerte que se puede capturar, como en las islas del ferry
@ (data/scripts/dualocke_islas.inc). Con semilla sale otro de su tipo (estaticos.py, islas()).
SelvaArborada_OnTransition:
	setvar VAR_0x8004, SPECIES_RILLABOOM
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

SelvaArborada_EventScript_Pokemon::
	lock
	setvar VAR_TEMP_8, SPECIES_RILLABOOM
	setvar VAR_TEMP_9, ITEM_MIRACLE_SEED
	call Dualocke_EventScript_AvisoIsla
	setwildbattle SPECIES_RILLABOOM, 59
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, SelvaArborada_EventScript_PokemonSigue
	setflag FLAG_DUALOCKE_GUARDIAN_SELVA
	call Dualocke_EventScript_PremioIsla
	release
	end

SelvaArborada_EventScript_PokemonSigue::
	release
	end

SelvaArborada_EventScript_Bichos::
	msgbox SelvaArborada_Text_Bichos, MSGBOX_NPC
	end

SelvaArborada_Text_Bichos:
	.string "Bajo ARBORADA crece una selva\n"
	.string "en la que no entra el sol.\p"
	.string "Al fondo, junto a las flores,\n"
	.string "se oye un tambor.\p"
	.string "Sigue el ritmo y lo encontrarás.$"
