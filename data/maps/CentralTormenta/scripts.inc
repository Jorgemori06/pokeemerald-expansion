CentralTormenta_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CentralTormenta_OnTransition
	.byte 0

@ Dualocke: CENTRAL TORMENTA (tools/dualocke/crear_biomas_rojo_fuego.py).

@ El guardián: un Pokémon fuerte que se puede capturar, como en las islas del ferry
@ (data/scripts/dualocke_islas.inc). Con semilla sale otro de su tipo (estaticos.py, islas()).
CentralTormenta_OnTransition:
	setvar VAR_0x8004, SPECIES_ROTOM
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

CentralTormenta_EventScript_Pokemon::
	lock
	setvar VAR_TEMP_8, SPECIES_ROTOM
	setvar VAR_TEMP_9, ITEM_MAGNET
	call Dualocke_EventScript_AvisoIsla
	setwildbattle SPECIES_ROTOM, 59
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, CentralTormenta_EventScript_PokemonSigue
	setflag FLAG_DUALOCKE_GUARDIAN_CENTRAL
	call Dualocke_EventScript_PremioIsla
	release
	end

CentralTormenta_EventScript_PokemonSigue::
	release
	end

CentralTormenta_EventScript_Cientifica::
	msgbox CentralTormenta_Text_Cientifica, MSGBOX_NPC
	end

CentralTormenta_Text_Cientifica:
	.string "Esta central daba luz a toda la\n"
	.string "región antes de NUEVA MALVALONA.\p"
	.string "La cerraron, pero las máquinas\n"
	.string "siguen zumbando solas…\p"
	.string "Algo vive dentro del generador.\n"
	.string "Algo que se mete en los aparatos.$"
