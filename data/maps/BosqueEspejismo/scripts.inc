BosqueEspejismo_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, BosqueEspejismo_OnTransition
	.byte 0

@ Dualocke: BOSQUE ESPEJISMO, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
BosqueEspejismo_OnTransition:
	setvar VAR_0x8004, SPECIES_HERACROSS
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

BosqueEspejismo_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_HERACROSS
	setvar VAR_TEMP_9, ITEM_SILVER_POWDER
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_HERACROSS, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, BosqueEspejismo_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_BOSQUE
	call Dualocke_EventScript_PremioIsla
	setvar VAR_TEMP_9, ITEM_ANCIENT_LEAF
	call Dualocke_EventScript_LlaveDominante
	release
	end

BosqueEspejismo_EventScript_DominanteSigue::
	release
	end
