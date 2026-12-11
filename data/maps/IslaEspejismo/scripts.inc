IslaEspejismo_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IslaEspejismo_OnTransition
	.byte 0

@ Dualocke: ISLA ESPEJISMO, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
IslaEspejismo_OnTransition:
	setvar VAR_0x8004, SPECIES_GYARADOS
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

IslaEspejismo_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_GYARADOS
	setvar VAR_TEMP_9, ITEM_MYSTIC_WATER
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_GYARADOS, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, IslaEspejismo_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_ISLA
	call Dualocke_EventScript_PremioIsla
	release
	end

IslaEspejismo_EventScript_DominanteSigue::
	release
	end
