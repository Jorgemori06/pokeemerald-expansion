IslaDojo_Dojo_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IslaDojo_Dojo_OnTransition
	.byte 0

@ Dualocke: el dojo de la ISLA DOJO (tools/dualocke/crear_biomas_rojo_fuego.py).

@ El guardián: un Pokémon fuerte que se puede capturar, como en las islas del ferry
@ (data/scripts/dualocke_islas.inc). Con semilla sale otro de su tipo (estaticos.py, islas()).
IslaDojo_Dojo_OnTransition:
	setvar VAR_0x8004, SPECIES_HARIYAMA
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

IslaDojo_Dojo_EventScript_Pokemon::
	lock
	setvar VAR_TEMP_8, SPECIES_HARIYAMA
	setvar VAR_TEMP_9, ITEM_BLACK_BELT
	call Dualocke_EventScript_AvisoIsla
	setwildbattle SPECIES_HARIYAMA, 20
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, IslaDojo_Dojo_EventScript_PokemonSigue
	setflag FLAG_DUALOCKE_GUARDIAN_ISLA_DOJO
	call Dualocke_EventScript_PremioIsla
	release
	end

IslaDojo_Dojo_EventScript_PokemonSigue::
	release
	end

IslaDojo_Dojo_EventScript_Cinturon::
	msgbox IslaDojo_Dojo_Text_Cinturon, MSGBOX_NPC
	end

IslaDojo_Dojo_Text_Cinturon:
	.string "Este dojo lo levantó gente de\n"
	.string "otra región, hace muchos años.\p"
	.string "Se fueron, pero su POKéMON se\n"
	.string "quedó a cuidar el tatami.\p"
	.string "Solo acepta combates de verdad.\n"
	.string "Ni se te ocurra huir.$"
