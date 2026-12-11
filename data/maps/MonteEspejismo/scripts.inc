MonteEspejismo_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MonteEspejismo_OnTransition
	.byte 0

@ Dualocke: MONTE ESPEJISMO, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
MonteEspejismo_OnTransition:
	setvar VAR_0x8004, SPECIES_AERODACTYL
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

MonteEspejismo_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_AERODACTYL
	setvar VAR_TEMP_9, ITEM_SHARP_BEAK
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_AERODACTYL, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, MonteEspejismo_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_MONTE
	call Dualocke_EventScript_PremioIsla
	release
	end

MonteEspejismo_EventScript_DominanteSigue::
	release
	end
