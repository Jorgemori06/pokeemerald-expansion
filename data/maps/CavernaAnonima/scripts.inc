CavernaAnonima_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CavernaAnonima_OnTransition
	.byte 0

@ Dualocke: CAVERNA ANÓNIMA, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
CavernaAnonima_OnTransition:
	setvar VAR_0x8004, SPECIES_SLOWBRO
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

CavernaAnonima_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_SLOWBRO
	setvar VAR_TEMP_9, ITEM_KINGS_ROCK
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_SLOWBRO, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, CavernaAnonima_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_ANONIMA
	call Dualocke_EventScript_PremioIsla
	release
	end

CavernaAnonima_EventScript_DominanteSigue::
	release
	end
